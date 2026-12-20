from datetime import datetime, timedelta, timezone

from .errors import StructureChangedError
from .models import Service, RequestRecord


def person(value, docs):
    if not value or not all(x.strip() for x in (value.document_type, value.document_number,
                                                value.surname, value.given_name)):
        raise ValueError("Complete los datos personales.")
    return dict(tipoDocumento=docs.get(value.document_type, value.document_type),
                documento=value.document_number.strip(), apellido=value.surname.strip(),
                nombre=value.given_name.strip())


def local(value):
    stamp = datetime.fromisoformat(value)
    return stamp.astimezone(timezone(timedelta(hours=-3))) if stamp.tzinfo else stamp


def services(rows, day, quantity, show_all):
    result = []
    try:
        for row in rows:
            free = int(row["libres"])
            reason = row.get("motivo") or ("Cupo insuficiente" if free < quantity else "")
            if reason and not show_all:
                continue
            start, end = local(row["salida"]), local(row["llegada"])
            if start.date() != day or not row.get("id"):
                raise ValueError()
            code = str(row["id"])
            result.append(Service(day, row["empresa"], start.strftime("%H:%M"),
                                  end.strftime("%H:%M"), row["categoria"], 0, free, code,
                                  "" if reason else code, available=not reason, unavailable_reason=reason))
    except (KeyError, ValueError, TypeError, AttributeError) as exc:
        raise StructureChangedError("No se reconoció un servicio de CNRT.") from exc
    return result


def history(rows):
    if not isinstance(rows, list):
        raise StructureChangedError("No se pudo cargar Mis solicitudes.")
    result = []
    try:
        for row in rows:
            trip = row["viaje"]
            code = str(row["codigo"])
            if not row["codigo"] or not code.replace("-", "").isalnum():
                raise ValueError()
            start = local(trip["salida"])
            cancelled = row.get("anulada") is True
            cancel = not cancelled and not row.get("conciliar") and row.get("puedeAnular") is True
            edit = not cancelled and row.get("puedeEditar", cancel) is True
            status = ("Anulada" if cancelled else "Pendiente de conciliación" if row.get("conciliar")
                      else "Pasaje emitido" if row.get("pasaje") else "Activa")
            result.append(RequestRecord(
                reservation_id=code, origin=trip["origen"], destination=trip["destino"],
                company=trip["empresa"], date_text=start.strftime("%d/%m/%Y"),
                departure=start.strftime("%H:%M"), email=row.get("correo") or "",
                quantity="2" if row.get("acompanante") else "1", status=status,
                modify_email_url=code if edit else "", modify_preference_url=code if edit else "",
                cancel_url=code if cancel else ""))
    except (KeyError, ValueError, TypeError, AttributeError) as exc:
        raise StructureChangedError("No se pudo interpretar Mis solicitudes.") from exc
    return result
