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
        self.signed_in = False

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
        self.signed_in = False
        if self.browser:
            with suppress(Exception):
                self.browser.close()
        if self.engine:
            with suppress(Exception):
                self.engine.stop()
        self.engine = self.browser = self.page = None

    def login(self, data):
        stage = "abrir el navegador"
        self.signed_in = False
        try:
            self.open()
            stage = "cargar el portal"
            page = self.page
            response = page.goto(HOME, wait_until="domcontentloaded")
            if not response or not response.ok or not page.url.startswith(ORIGIN + "/"):
                raise LoginError("No se pudo abrir el portal de CNRT.")
            stage = "localizar el formulario"
            form = page.locator("form").filter(has=page.locator("input[name=documento]"))
            form.wait_for(state="visible")
            stage = "completar los datos"
            for name in ("tipo", "tipoDocumento", "sexo"):
                if name in data:
                    field = form.locator(f"select[name={name}]")
                    if name == "sexo" and field.count() == 0:
                        continue  # El portal actual ya no muestra este campo.
                    field.select_option(data[name])
            for name in ("documento", "credencial"):
                if name in data:
                    form.locator(f"input[name={name}]").fill(data[name])
            if not form.evaluate("form => form.checkValidity()"):
                raise LoginError("Revise los datos. Ingrese el documento sin espacios ni puntos.")
            stage = "enviar el formulario"
            def is_login(response):
                req = response.request
                return (response.url.startswith(ORIGIN + "/") and req.method == "POST"
                        and req.resource_type in ("xhr", "fetch") and req.frame == page.main_frame)

            with page.expect_response(is_login) as result:
                form.get_by_role("button", name="Ingresar", exact=True).click()
            reply = result.value
            if not reply.ok:
                return reply.status, None
            stage = "verificar el menú del beneficiario"
            page.get_by_role("button", name="Solicitar pasaje", exact=True).wait_for()
            if not page.url.startswith(ORIGIN + "/"):
                raise LoginError("No se pudo verificar el sitio de CNRT.")
            self.signed_in = True
            try:
                payload = reply.json()
            except (ValueError, Error):
                payload = {}
            return reply.status, payload if isinstance(payload, dict) else {}
        except (Error, ValueError, OSError):
            raise LoginError(f"No se pudo {stage} en CNRT.") from None

    def request(self, method, path, data, token):
        if not self.page or not self.page.url.startswith(ORIGIN + "/") or not path.startswith("/api/"):
            raise CnrtError("Vuelva a iniciar sesión en CNRT.")
        try:
            status, body = self.page.evaluate("""async ([method, path, data, token]) => {
                const headers = {Accept: 'application/json'};
                if (token) headers.Authorization = 'Bearer ' + token;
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
