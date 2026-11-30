# Auditoría estática de accesibilidad de Tandem (Android)

Esta investigación es independiente del proyecto Pasajes Accesibles CNRT. Se mantiene únicamente en la rama `audit/tandem-accessibility`.

## Objetivo

Descompilar **una copia obtenida legalmente** de la aplicación Android **Tandem** (`net.tandem`) en un runner temporal de GitHub Actions y detectar indicadores preliminares de problemas de accesibilidad (controles de imagen sin etiqueta explícita, campos sin sugerencia/etiqueta explícita, controles ocultos al árbol de accesibilidad y tamaños declarados pequeños).

## Ejecución

El workflow está en `.github/workflows/tandem-static-a11y.yml`. Se dispara con cambios en esta rama. Intenta obtener una APK por enlace HTTPS y, si recibe un bloqueo, prueba la utilidad de investigación `apkeep` de la EFF con APKPure. Ambas fuentes son de terceros; se verifican el identificador de paquete y la huella SHA-256 del certificado de firma contra la publicada en APKMirror (`ad85fbf1ac42f2f5f1d31a56c048371e60281747e433297dacec047241e753bf`). Esto no certifica que el proveedor sea confiable. Para analizar otro archivo, establecer la variable del repositorio `TANDEM_APK_URL` con una URL HTTPS directa de un APK autorizado. Esta variable prevalece sobre la URL de respaldo. Cuando el workflow exista en la rama principal, también se podrá usar el botón "Run workflow" con un enlace de APK.

**Importante:** GitHub requiere que un workflow `workflow_dispatch` exista en la rama por defecto para que su botón de ejecución manual aparezca en la interfaz. No se mezcla esta rama con `main` sin aprobación. Mientras siga aislado, se ejecuta mediante eventos `push`.

## Seguridad y privacidad

- El APK y los directorios de Apktool y JADX se guardan únicamente en el directorio temporal del runner de GitHub, no se agregan al repositorio.
- El artifact de Actions incluye únicamente `report.md` y `report.json`, no el APK ni código fuente descompilado.
- Se valida el ID `net.tandem`, se calcula el SHA-256 del APK y se verifica que el certificado de firma coincide con la referencia pública de APKMirror. El cotejo no garantiza que el archivo sea benigno.
- El análisis no ejecuta ni autentica Tandem; por lo tanto, no se maneja ningún usuario ni contraseña.
- En repositorios públicos, los informes de Actions pueden resultar accesibles a terceros. Por eso deben revisarse antes de compartirlos como resultados confirmados.

## Limitaciones

Esta es una **auditoría estática heurística**, no una prueba de axe-core web, de Axe DevTools Mobile ni de TalkBack real. Las etiquetas creadas dinámicamente, Jetpack Compose, controles personalizados y pantallas tras el inicio de sesión pueden no detectarse. Todos los candidatos requieren validación manual con un dispositivo Android y TalkBack.

Si la descarga falla por bloqueos de un proveedor o porque distribuye APKS/XAPK en lugar de un APK único, el workflow debe marcar error sin afirmar que se examinó la aplicación. En ese caso usar una URL HTTPS directa y autorizada de un APK de Tandem, o adaptar el flujo para descargar e instalar un conjunto completo de APKs.
