"""Sesión aislada del portal. No se escribe un perfil de usuario ni registros de red."""
from contextlib import suppress
from urllib.parse import urlsplit

from playwright.sync_api import Error, sync_playwright

from .errors import CnrtError, LoginError, StructureChangedError

ORIGIN = "https://reservapasajes.cnrt.gob.ar"
HOME = ORIGIN + "/reservapasajes/"
ACCESS = "/api/acceso/beneficiario"


class Portal:
    def __init__(self):
        self.engine = self.browser = self.page = None

    def open(self):
        self.engine = sync_playwright().start()
        for channel in ("msedge", "chrome"):
            try:
                self.browser = self.engine.chromium.launch(channel=channel, headless=True)
                break
            except Error:
                continue
        if self.browser is None:
            raise LoginError("Para ingresar necesita Microsoft Edge o Google Chrome instalado.")
        self.page = self.browser.new_page(locale="es-AR", service_workers="block")
        self.page.set_default_timeout(25000)
        self.page.context.route("**/*", self._route)

    @staticmethod
    def _route(route):
        url = urlsplit(route.request.url)
        if url.scheme == "https" and url.netloc == urlsplit(ORIGIN).netloc:
            route.continue_()
        else:
            route.abort()

    def close(self):
        if self.browser:
            with suppress(Exception):
                self.browser.close()
        if self.engine:
            with suppress(Exception):
                self.engine.stop()
        self.engine = self.browser = self.page = None

    def login(self, data):
        try:
            self.open()
            page = self.page
            response = page.goto(HOME, wait_until="domcontentloaded")
            if not response or not response.ok or not page.url.startswith(ORIGIN + "/"):
                raise LoginError("No se pudo abrir el portal de CNRT.")
            form = page.locator("app-ingreso form")
            for name in ("tipo", "tipoDocumento", "sexo"):
                if name in data:
                    form.locator(f"select[name={name}]").select_option(data[name])
            for name in ("documento", "credencial"):
                if name in data:
                    form.locator(f"input[name={name}]").fill(data[name])
            if not form.evaluate("form => form.checkValidity()"):
                raise LoginError("Revise los datos. Ingrese el documento sin espacios ni puntos.")
            def is_login(response):
                return response.url == ORIGIN + ACCESS and response.request.method == "POST"
            with page.expect_response(is_login) as result:
                form.locator("button[type=submit]").click()
            reply = result.value
            if not reply.ok:
                return reply.status, None
            payload = reply.json()
            page.locator("app-viajes").wait_for(state="attached")
            return reply.status, payload
        except (Error, ValueError, OSError):
            raise LoginError("No se pudo completar el ingreso desde el formulario oficial de CNRT.") from None

    def request(self, method, path, data, token):
        if not self.page or not self.page.url.startswith(ORIGIN + "/") or not path.startswith("/api/"):
            raise CnrtError("Vuelva a iniciar sesión en CNRT.")
        try:
            status, body = self.page.evaluate("""async ([method, path, data, token]) => {
                const headers = {Accept: 'application/json', Authorization: 'Bearer ' + token};
                if (data !== null) headers['Content-Type'] = 'application/json';
                const response = await fetch(path, {method, headers, redirect: 'error',
                    mode: 'same-origin', signal: AbortSignal.timeout(20000),
                    body: data === null ? undefined : JSON.stringify(data)});
                return [response.status, await response.text()];
            }""", [method, path, data, token])
        except Error:
            raise CnrtError("Se interrumpió la comunicación con CNRT.") from None
        if status >= 400 or not body.strip():
            return status, None
        import json
        try:
            return status, json.loads(body)
        except ValueError:
            raise StructureChangedError("Respuesta inesperada de CNRT.") from None
