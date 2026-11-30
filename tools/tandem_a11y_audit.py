#!/usr/bin/env python3
"""Heuristic Android accessibility audit of an APK decompiled with Apktool/JADX.

This program does not execute the app or claim to reproduce TalkBack behavior.
Only metadata, aggregated counts, and candidate locations are written to output.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ANDROID = "{http://schemas.android.com/apk/res/android}"
IMAGE_TAGS = ("ImageButton", "ImageView")
EDIT_TAGS = ("EditText", "TextInputEditText", "AutoCompleteTextView")
BUTTON_TAGS = ("Button", "CheckBox", "RadioButton", "Switch", "Spinner", "ToggleButton")
DP_RE = re.compile(r"^(\d+(?:\.\d+)?)dp$")
JAVA_PATTERNS = {
    "content_description_cleared": re.compile(r"\.setContentDescription\s*\(\s*(?:null|\"\")\s*\)"),
    "accessibility_disabled": re.compile(r"\.setImportantForAccessibility\s*\(\s*(?:2|View\.IMPORTANT_FOR_ACCESSIBILITY_NO)\s*\)"),
}
MAX_FINDINGS_PER_CATEGORY = 100
MAX_CODE_FILES = 12000


def aattr(node: ET.Element, name: str) -> str:
    return node.attrib.get(ANDROID + name, "")


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1].rsplit(".", 1)[-1]


def display_path(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def add(findings: list[dict], counts: Counter, kind: str, path: str, detail: str) -> None:
    counts[kind] += 1
    if sum(item["kind"] == kind for item in findings) < MAX_FINDINGS_PER_CATEGORY:
        findings.append({"kind": kind, "path": path, "detail": detail})


def scan_layouts(decoded: Path, findings: list[dict], counts: Counter) -> int:
    files = sorted(decoded.glob("res/layout*/*.xml")) + sorted(decoded.glob("res/menu*/*.xml"))
    total = 0
    for file in files:
        total += 1
        path = display_path(file, decoded)
        try:
            root = ET.parse(file).getroot()
        except (ET.ParseError, OSError):
            counts["unreadable_layout"] += 1
            continue
        parents = {child: parent for parent in root.iter() for child in parent}
        for node in root.iter():
            tag = local_name(node.tag)
            name = f"{path} [{tag}]"
            cd = aattr(node, "contentDescription").strip()
            text = aattr(node, "text").strip()
            hint = aattr(node, "hint").strip()
            labelled = bool(cd or text or hint or aattr(node, "labelFor"))
            clickable = aattr(node, "clickable") == "true"
            enabled = aattr(node, "enabled") != "false"
            interactive = clickable or tag.endswith(BUTTON_TAGS) or tag.endswith("ImageButton") or tag.endswith(EDIT_TAGS)
            if not enabled:
                continue
            if (tag.endswith("ImageButton") or (tag.endswith("ImageView") and clickable)) and not labelled:
                add(findings, counts, "icon_without_explicit_label", name,
                    "Icon control without an XML contentDescription/text/hint; a runtime label or parent label may exist")
            if tag.endswith(EDIT_TAGS) and not labelled:
                parent = parents.get(node)
                # TextInputLayout often provides its child's label.
                parent_hint = aattr(parent, "hint").strip() if parent is not None else ""
                if not parent_hint:
                    add(findings, counts, "field_without_explicit_label", name,
                        "Editable control without an explicit XML hint/contentDescription; programmatic labels may exist")
            if interactive and aattr(node, "importantForAccessibility") in {"no", "noHideDescendants"}:
                add(findings, counts, "interactive_hidden_from_accessibility", name,
                    "Interactive XML control explicitly excluded from the accessibility tree")
            if interactive:
                width = DP_RE.fullmatch(aattr(node, "layout_width"))
                height = DP_RE.fullmatch(aattr(node, "layout_height"))
                if width and height and (float(width.group(1)) < 48 or float(height.group(1)) < 48):
                    add(findings, counts, "small_declared_control", name,
                        "Declared width or height below 48dp; effective touch target may differ")
    return total


def scan_code(source: Path, findings: list[dict], counts: Counter) -> int:
    files = sorted(source.rglob("*.java"))[:MAX_CODE_FILES]
    for file in files:
        try:
            if file.stat().st_size > 512_000:
                counts["large_code_files_skipped"] += 1
                continue
            lines = file.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            counts["unreadable_code_files"] += 1
            continue
        for line_number, line in enumerate(lines, 1):
            for kind, pattern in JAVA_PATTERNS.items():
                if pattern.search(line):
                    add(findings, counts, kind,
                        f"{display_path(file, source)}:{line_number}",
                        "Potential programmatic change to accessibility semantics; requires manual review")
    if len(files) == MAX_CODE_FILES:
        counts["code_scan_file_cap_reached"] += 1
    return len(files)


def markdown(report: dict) -> str:
    safe = lambda value: str(value).replace("`", "'").replace("\n", " ")
    lines = [
        "# Tandem — revisión estática de accesibilidad (no validada con TalkBack)",
        "",
        f"Fecha UTC: {safe(report['timestamp'])}",
        f"SHA-256 APK: `{safe(report['sha256'])}`",
        f"Layouts/menús procesados: {report['xml_files']}",
        f"Archivos Java revisados: {report['java_files']}",
        "",
        "## Posibles problemas (indicadores, no fallos confirmados)",
        "",
        "Los hallazgos son heurísticos: la descripción puede asignarse en ejecución, heredarse de un contenedor o ser provista por Compose/Flutter/React Native. Tampoco se comprueba el tamaño táctil real ni el orden de foco.",
        "",
    ]
    if report["counts"]:
        for kind, value in sorted(report["counts"].items()):
            lines.append(f"- `{safe(kind)}`: {value}")
    else:
        lines.append("No se encontraron patrones entre los que esta comprobación alcanza.")
    lines += ["", "## Ejemplos para inspección manual", ""]
    if not report["findings"]:
        lines.append("Sin candidatos.")
    for item in report["findings"][:150]:
        lines.append(f"- **{safe(item['kind'])}** — `{safe(item['path'])}`. {safe(item['detail'])}")
    lines += [
        "", "## Limitaciones y verificación",
        "",
        "- Esto NO ejecuta axe-core ni Axe DevTools Mobile sobre una aplicación nativa.",
        "- No se ha iniciado sesión ni se ha probado ninguna pantalla con TalkBack real.",
        "- Confirmar manualmente cada candidato, las etiquetas de Compose y los controles dinámicos.",
        "- No publicar el archivo APK ni los archivos de código descompilado.",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", type=Path, required=True)
    parser.add_argument("--decoded", type=Path, required=True)
    parser.add_argument("--jadx", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.apk.is_file() or not args.decoded.is_dir() or not args.jadx.is_dir():
        parser.error("Missing APK or decompilation directories")
    findings: list[dict] = []
    counts: Counter = Counter()
    xml_count = scan_layouts(args.decoded, findings, counts)
    java_count = scan_code(args.jadx / "sources", findings, counts) if (args.jadx / "sources").is_dir() else 0
    sha256 = hashlib.file_digest(args.apk.open("rb"), "sha256").hexdigest()
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "sha256": sha256,
        "xml_files": xml_count,
        "java_files": java_count,
        "counts": dict(counts),
        "findings": findings,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "report.md").write_text(markdown(report), encoding="utf-8")
    import json
    (args.output / "report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Analyzed {xml_count} XML files and {java_count} Java files.")
    print(f"Candidate counts: {dict(counts)}")


if __name__ == "__main__":
    main()
