import json
import sys
import unittest
from unittest.mock import patch

from pasajes_accesibles_cnrt.browser import ACCESS, HOME, ORIGIN, Portal
from pasajes_accesibles_cnrt.client import CnrtClient
from pasajes_accesibles_cnrt.errors import CnrtError

FORM = """
<app-ingreso><form>
<select name="tipo"><option value="CUD">CUD</option></select>
<select name="tipoDocumento"><option value="DNI">DNI</option></select>
<input name="documento" required><input name="credencial" required>
<button type="submit">Ingresar</button></form></app-ingreso>
<script>
document.querySelector('form').onsubmit = async event => {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.target));
    const response = await fetch('/api/acceso/beneficiario', {
        method:'POST', body:JSON.stringify(data), headers:{'Content-Type':'application/json'}
    });
    if (response.ok) document.body.innerHTML = '<app-viajes>Viajes</app-viajes>';
};
</script>
"""


class BrowserSessionTests(unittest.TestCase):
    def test_404_does_not_repost_credentials(self):
        client = CnrtClient()
        with patch.object(client.portal, "login", return_value=(404, None)) as login:
            with self.assertRaisesRegex(CnrtError, "404"):
                client.login("1", "123", "CUD", "prueba")
            login.assert_called_once()
            self.assertFalse(client.token)

    @unittest.skipUnless(sys.platform == "win32", "Prueba de navegador de Windows")
    def test_form_to_profile(self):
        sent = []
        def local(route):
            req = route.request
            if req.url == HOME:
                route.fulfill(content_type="text/html", body=FORM)
            elif req.url == ORIGIN + ACCESS:
                sent.append(json.loads(req.post_data))
                route.fulfill(json={"token": "demo"})
            elif req.url == ORIGIN + "/api/beneficiario/perfil" and req.headers.get("authorization") == "Bearer demo":
                route.fulfill(json={"correo": "demo@example.org"})
            else:
                route.abort()
        client = CnrtClient()
        self.addCleanup(client.close)
        with patch.object(Portal, "_route", staticmethod(local)):
            client.login("1", "123", "CUD", "prueba")
            self.assertEqual(client.get_profile().email, "demo@example.org")
        self.assertEqual(sent, [dict(tipo="CUD", tipoDocumento="DNI", documento="123", credencial="prueba")])
