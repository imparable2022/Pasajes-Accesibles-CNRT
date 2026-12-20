from __future__ import annotations

import json
import threading
import time
from dataclasses import replace
from datetime import date, datetime, timedelta
from http.client import HTTPException
from typing import Callable, Optional
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener
from urllib.error import HTTPError

from .errors import AvailabilityChangedError, CnrtError, LoginError, SessionExpiredError, StructureChangedError
from .models import Companion, ConfirmationSummary, Locality, Profile, RequestRecord, ScanResult, SearchConstraints, Service
from .parsers import parse_available_services
from .portal import services as parse_rows, history, person

BASE_URL = "https://reservapasajes.cnrt.gob.ar"
API = "/api/beneficiario/"
DOCS = {"1": "DNI", "2": "PASAPORTE", "3": "LC", "4": "LE", "5": "DNI_X"}
PREF = {"0": None, "1": 1, "2": 0}
LABEL = {"0": "Sin preferencia", "1": "Planta baja", "2": "Planta alta"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class CnrtClient:
    def __init__(self, headless=True, slow_mo=0):
        self.http = build_opener(NoRedirect())
        self.close()

    def start(self):
        pass  # La primera conexión se realiza al ingresar.

    def close(self):
        self.token = ""
        self.pending = None
        self.directory = None
        self.records = {}
        self._last_constraints = SearchConstraints()
        self.minutes = 10

    def _ensure_session(self):
        if not self.token:
            raise SessionExpiredError("Vuelva a iniciar sesión en CNRT.")

    def _api(self, method, path, data=None, login=False):
        headers = {"Accept": "application/json", "Content-Type": "application/json"}
        if not login:
            self._ensure_session()
            headers["Authorization"] = "Bearer " + self.token
        body = None if data is None else json.dumps(data).encode()
        req = Request(BASE_URL + path, body, headers, method=method)
        try:
            with self.http.open(req, timeout=20) as response:
                raw = response.read()
        except HTTPError as exc:
            exc.close()
            if exc.code == 401 and not login:
                self.close()
                raise SessionExpiredError("La sesión venció. Vuelva a ingresar.") from exc
            if login and exc.code in (400, 401, 403):
                raise LoginError("CNRT rechazó el ingreso. Revise sus datos.") from exc
            raise CnrtError(f"CNRT respondió con el error HTTP {exc.code}.") from exc
        except (OSError, HTTPException) as exc:
            raise CnrtError("No se pudo completar la comunicación con CNRT.") from exc
        try:
            return json.loads(raw) if raw.strip() else None
        except ValueError as exc:
            raise StructureChangedError("Respuesta inesperada de CNRT.") from exc

    def login(self, document_type, document_number, credential_type, credential_number="", sex="1"):
        self.close()
        data = dict(tipoDocumento=DOCS.get(document_type, document_type),
                    documento=document_number.strip(), tipo=credential_type)
        if credential_type == "MUNICIPAL":
            data["sexo"] = {"1": "M", "2": "F"}.get(sex, sex)
        else:
            data["credencial"] = credential_number.strip()
        access = self._api("POST", "/api/acceso/beneficiario", data, login=True)
        if not isinstance(access, dict) or not isinstance(access.get("token"), str) or not access["token"].strip():
            raise LoginError("CNRT no devolvió una sesión válida.")
        limits = access.get("anticipacion") or {}
        self._last_constraints = SearchConstraints(int(limits.get("horas", 48)), int(limits.get("dias", 30)))
        self.minutes = int(access.get("solicitudMinutos") or 10)
        self.token = access["token"]
        return "Sesión iniciada correctamente."

    def logout(self):
        try:
            self._api("DELETE", "/api/acceso/sesion")
        finally:
            self.close()

    def search_localities(self, query, max_pages=4):
        self._ensure_session()
        key = query.strip().casefold()
        if not key:
            return []
        if self.directory is None:
            rows = self._api("GET", API + "localidades")
            if not isinstance(rows, list) or not all(isinstance(x, str) for x in rows):
                raise StructureChangedError("No se pudo leer el directorio de localidades.")
            self.directory = sorted(rows, key=str.casefold)
        return [Locality(x, x) for x in self.directory if key in x.casefold()][:100]

    def get_constraints(self) -> SearchConstraints:
        self._ensure_session()
        return self._last_constraints

    def allowed_date_range(self, now: Optional[datetime] = None) -> tuple[date, date]:
        constraints = self.get_constraints()
        now = now or datetime.now()
        start = (now + timedelta(hours=constraints.min_hours)).date()
        end = (now + timedelta(days=constraints.max_days)).date()
        if end < start:
            end = start
        return start, end

    def scan_availability(
        self,
        origin: Locality,
        destination: Locality,
        quantity: int = 1,
        include_unavailable: bool = False,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        delay_seconds: float = 0.9,
        progress: Optional[Callable[[int, int, date, int], None]] = None,
        cancel_event: Optional[threading.Event] = None,
    ) -> ScanResult:
        self._ensure_session()
        min_date, max_date = self.allowed_date_range()
        start_date = max(start_date or min_date, min_date)
        end_date = min(end_date or max_date, max_date)
        if end_date < start_date:
            raise ValueError("El rango de fechas no se encuentra dentro del período permitido por CNRT.")
        total = (end_date - start_date).days + 1
        result = ScanResult()
        current = start_date
        for idx in range(total):
            if cancel_event and cancel_event.is_set():
                result.cancelled = True
                break
            try:
                html = self._post_search(origin, destination, current, quantity)
                services = (parse_rows(html, current, quantity, include_unavailable)
                            if isinstance(html, list) else
                            parse_available_services(html, current, include_unavailable=include_unavailable))
                result.services.extend(services)
            except SessionExpiredError:
                raise
            except Exception as exc:
                result.errors.append(f"{current.strftime('%d/%m/%Y')}: {exc}")
                services = []
            result.scanned_dates += 1
            if progress:
                progress(idx + 1, total, current, sum(1 for s in services if s.available))
            current += timedelta(days=1)
            if idx + 1 < total and delay_seconds > 0:
                time.sleep(max(0.0, delay_seconds))
        result.services.sort(key=lambda s: (s.date, s.departure, s.company.casefold()))
        return result


    def _post_search(self, origin, destination, day, quantity):
        rows = self._api("POST", API + "servicios", dict(
            origen=origin.text, destino=destination.text, fecha=day.isoformat(), plazas=quantity))
        if not isinstance(rows, list):
            raise StructureChangedError("No se pudo leer la disponibilidad.")
        return rows

    def prepare_reservation(self, origin, destination, service, quantity, preference="0",
                            preference_reason="", companion=None, authorized=None):
        self.pending = None
        rows = self._post_search(origin, destination, service.date, quantity)
        matches = [(row, item) for row, item in zip(rows, parse_rows(rows, service.date, quantity, True))
                   if item.available and item.service_id == service.service_id
                   and item.company == service.company and item.category == service.category
                   and item.departure == service.departure and item.arrival == service.arrival]
        if len(matches) != 1:
            raise AvailabilityChangedError("Cambió el servicio o el cupo. Repita la búsqueda.")
        row, live = matches[0]
        data = dict(origen=origin.text, destino=destination.text, fecha=live.date.isoformat(),
                    plazas=quantity, servicio=row["id"])
        if PREF[preference] is not None:
            data["preferencia"] = PREF[preference]
        if preference_reason.strip():
            data["motivo"] = preference_reason.strip()[:30]
        if quantity == 2:
            data["datosAcompanante"] = person(companion, DOCS)
        if authorized:
            data["autorizada"] = person(authorized, DOCS)
        summary = ConfirmationSummary(
            origin=f"Origen: {origin.text}", destination=f"Destino: {destination.text}",
            date_text=f"Salida: {live.date:%d/%m/%Y}", departure=live.departure,
            company=f"{live.company}, {live.category}", quantity=f"Pasajes: {quantity}",
            preference=f"{LABEL[preference]}. Llegada: {live.arrival}. Retiro: " +
                       (f"{authorized.surname}, {authorized.given_name}" if authorized else "titular"))
        self.pending = data, summary, time.monotonic() + self.minutes * 60
        return summary

    def confirm_reservation(self, email):
        self._ensure_session()
        if not self.pending:
            raise CnrtError("No hay solicitud pendiente. Revise Mis solicitudes antes de volver a reservar.")
        data, summary, deadline = self.pending
        self.pending = None
        if time.monotonic() >= deadline:
            raise CnrtError("Venció el plazo. Repita la búsqueda.")
        try:
            result = self._api("POST", API + "reservas", dict(data, correo=email, repetir=email))
            code = result.get("codigo") if isinstance(result, dict) else None
            if type(code) not in (int, str) or not str(code).strip():
                raise StructureChangedError("Falta el código.")
        except CnrtError as exc:
            raise CnrtError(f"{exc} Revise Mis solicitudes antes de repetir el envío.") from exc
        return replace(summary, request_code=str(code))

    def get_profile(self):
        data = self._api("GET", API + "perfil")
        if not isinstance(data, dict) or not {"correo", "telefono"}.intersection(data):
            raise StructureChangedError("No se pudo leer el perfil.")
        return Profile(str(data.get("telefono") or ""), data.get("correo") or "")

    def update_profile(self, phone, email):
        self._api("PATCH", API + "perfil", dict(telefono=phone.strip(), correo=email.strip(), repetir=email.strip()))
        return self.get_profile()

    def list_requests(self):
        self.records = {}
        rows = self._api("GET", API + "reservas")
        records = history(rows)
        self.records = {str(row["codigo"]): row for row in rows}
        return records

    def _change(self, record, action, **changes):
        code = record.reservation_id
        row = self.records.get(code)
        if not row or row.get("anulada"):
            raise CnrtError("Actualice Mis solicitudes.")
        path = API + "reservas/" + quote(code, safe="")
        if action == "DELETE":
            if not record.cancellable:
                raise CnrtError("No se permite anular esta solicitud.")
            data = None
        else:
            if not record.can_modify_email or not record.can_modify_preference:
                raise CnrtError("No se permite editar esta solicitud.")
            data = {k: row[k] for k in ("correo", "motivo", "preferencia", "datosAcompanante", "autorizada")
                    if row.get(k) is not None}
            data.update(changes)
            data = {k: v for k, v in data.items() if v is not None}
            data["repetir"] = data.get("correo", "")
        self._api(action, path, data)
        try:
            self.list_requests()
        except CnrtError:
            return False
        updated = self.records.get(code)
        if not updated:
            return False
        if action == "DELETE":
            return updated.get("anulada") is True
        return all(updated.get(k) == v for k, v in changes.items())

    def modify_request_email(self, record, new_email):
        if self._change(record, "PATCH", correo=new_email.strip()):
            return "Correo actualizado y verificado."
        return "No se pudo verificar el correo en Mis solicitudes."

    def modify_request_preference(self, record, preference, reason=""):
        if self._change(record, "PATCH", preferencia=PREF[preference], motivo=reason.strip()[:30] or None):
            return "Preferencia actualizada y verificada."
        return "No se pudo verificar el cambio en Mis solicitudes."

    def cancel_request(self, record):
        return self._change(record, "DELETE")
