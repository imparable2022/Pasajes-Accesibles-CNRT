import unittest
from datetime import date
from unittest.mock import Mock, patch

from pasajes_accesibles_cnrt.client import CnrtClient
from pasajes_accesibles_cnrt.errors import CnrtError
from pasajes_accesibles_cnrt.models import Companion, Locality
from pasajes_accesibles_cnrt.portal import services, history

DAY = date(2027, 1, 5)
ROW = dict(id="007", salida="2027-01-05T04:20:00-03:00", llegada="2027-01-05T05:30:00-03:00",
           empresa="Demo", categoria="Cama", libres=2, origen="A", destino="B")
RECORD = dict(codigo="X1", viaje=ROW, puedeAnular=True, anulada=False)


class PortalTests(unittest.TestCase):
    def setUp(self):
        self.c = CnrtClient()
        self.c.token = "demo"
        self.c._api = Mock(return_value=[ROW])

    def prepare(self, **opts):
        item = services([ROW], DAY, 1, False)[0]
        return self.c.prepare_reservation(Locality("1", "A"), Locality("2", "B"), item,
                                          opts.pop("quantity", 1), **opts)

    def test_viaje(self):
        self.prepare()
        self.c._api.assert_called_with("POST", "/api/beneficiario/servicios",
                                       dict(origen="A", destino="B", fecha="2027-01-05", plazas=1))
        self.assertNotIn("preferencia", self.c.pending[0])
        self.assertEqual(self.c.pending[0]["servicio"], "007")

    def test_companion(self):
        self.prepare(quantity=2, companion=Companion("2", "123", "Apellido", "Nombre"), preference="2")
        self.assertEqual(self.c.pending[0]["datosAcompanante"],
                         dict(tipoDocumento="PASAPORTE", documento="123", apellido="Apellido", nombre="Nombre"))
        self.assertEqual(self.c.pending[0]["preferencia"], 0)

    def test_authorized(self):
        self.prepare(authorized=Companion("1", "123", "Apellido", "Nombre"))
        self.assertEqual(self.c.pending[0]["autorizada"]["tipoDocumento"], "DNI")

    def test_quota(self):
        self.assertFalse(services([dict(ROW, libres=1)], DAY, 2, False))
        self.assertFalse(services([dict(ROW, motivo="Sin cupo")], DAY, 1, True)[0].available)

    def test_no_substitution(self):
        self.c._api.return_value = [dict(ROW, id="008")]
        with self.assertRaises(CnrtError):
            self.prepare()

    def test_repeat(self):
        self.prepare()
        self.c._api.return_value = {"codigo": "X01"}
        self.assertIn("X01", self.c.confirm_reservation("a@example.org").spoken_summary())
        with self.assertRaises(CnrtError):
            self.c.confirm_reservation("a@example.org")
        self.assertEqual(self.c._api.call_count, 2)

    def test_expired(self):
        self.prepare()
        with patch("pasajes_accesibles_cnrt.client.time.monotonic", return_value=float("inf")):
            with self.assertRaises(CnrtError):
                self.c.confirm_reservation("a@example.org")
        self.assertEqual(self.c._api.call_count, 1)

    def test_timeout(self):
        self.prepare()
        self.c._api.side_effect = CnrtError("timeout")
        for _ in range(2):
            with self.assertRaisesRegex(CnrtError, "Mis solicitudes"):
                self.c.confirm_reservation("a@example.org")
        self.assertEqual(self.c._api.call_count, 2)

    def test_cancel(self):
        for state, expected in [(CnrtError("error"), False), ([], False),
                                ([dict(RECORD, puedeAnular=False)], False),
                                ([dict(RECORD, anulada=True)], True)]:
            self.c._api.side_effect = [[RECORD], {}, state]
            self.assertIs(self.c.cancel_request(self.c.list_requests()[0]), expected)

    def test_history(self):
        with self.assertRaises(CnrtError):
            history({"error": "error"})
        self.assertFalse(history([dict(RECORD, anulada=True)])[0].cancellable)

    def test_sex(self):
        for choice, sex in (("1", "M"), ("2", "F")):
            self.c._api.return_value = {"token": "demo"}
            self.c.login("1", "123", "MUNICIPAL", "456", sex=choice)
            self.assertEqual(self.c._api.call_args.args[2]["sexo"], sex)

    def test_municipal_sends_credential(self):
        self.c._api.return_value = {"token": "demo"}
        self.c.login("1", "123", "MUNICIPAL", " 456 ")
        sent = self.c._api.call_args.args[2]
        self.assertEqual(sent["credencial"], "456")
        self.assertNotIn("sexo", sent)

    def test_cud_has_no_sex(self):
        self.c._api.return_value = {"token": "demo"}
        self.c.login("1", "123", "CUD", "456")
        self.assertNotIn("sexo", self.c._api.call_args.args[2])

    def test_http_profile(self):
        client = CnrtClient()
        client.token = "demo"
        profile = {"correo": "a@example.org", "telefono": "123"}
        with patch.object(client.portal, "request", return_value=(200, profile)) as send:
            self.assertEqual(client.update_profile("123", "a@example.org").email, profile["correo"])
            self.assertEqual(send.call_args_list[0].args,
                             ("PATCH", "/api/beneficiario/perfil", dict(profile, repetir=profile["correo"]), "demo"))
