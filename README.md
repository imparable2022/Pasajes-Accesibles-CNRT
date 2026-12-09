# Pasajes Accesibles CNRT

Aplicación gratuita para Windows que facilita la búsqueda y reserva de pasajes con cupo de discapacidad en Argentina, accesible por teclado y lectores de pantalla.

## Descargar

Tenés dos opciones para usar el programa, y ambas te avisarán si hay alguna actualización para que siempre estés al día con las últimas funciones que le vaya agregando:

1. [**Instalador (`.exe`)**](https://github.com/imparable2022/Pasajes-Accesibles-CNRT/releases/latest/download/Pasajes_Accesibles_CNRT_Setup.exe): Se instala en tu computadora como cualquier programa tradicional, abrilo desde el escritorio o menú Inicio.
2. [**Versión portátil (`.zip`)**](https://github.com/imparable2022/Pasajes-Accesibles-CNRT/releases/latest/download/Pasajes_Accesibles_CNRT_Portable.zip): Ideal si no tenés ganas de instalar nada. Solo descomprimí el archivo en una carpeta y abrí `Pasajes Accesibles CNRT.exe`.

*Nota técnica: Ya sea que uses la versión instalable o portátil, tus configuraciones y credenciales se guardan en un lugar seguro de tu usuario de Windows (`%APPDATA%`). Esto significa que podés actualizar el programa sin miedo a perder tus datos.*

## Requisitos

- Windows 8, 10 o 11 (versiones de 64 bits).
- Si sos alguien con discapacidad visual, un lector de pantalla como NVDA, JAWS, etc.
- Y si no, no te va a hacer falta porque funciona muy bien usándolo con el ratón.
- Conexión a Internet.

Desarrollé la aplicación con la idea de hacer que buscar y reservar los pasajes en el sistema web de la CNRT sea un proceso más rápido, sencillo y totalmente accesible por teclado, ratón y lector de pantalla.

Como este es un proyecto independiente, no es una aplicación oficial, por lo que no está patrocinada ni avalada por la Comisión Nacional de Regulación del Transporte (CNRT).

Si tenés alguna duda o consulta sobre el programa, comunicate conmigo:

- **Instagram:** [@conexion_inclusiva](https://www.instagram.com/conexion_inclusiva/)
- **Correo electrónico:** [martinortiz4362@gmail.com](mailto:martinortiz4362@gmail.com)

Si el programa te sirve y te gustaría colaborar conmigo para que pueda seguir haciendo más programas como este que ayuden a los demás, podés hacerlo por estos medios:

- 🇦🇷 **Desde Argentina — Mercado Pago:** `imparable.m.pago`
- 🌎 **Desde los demás países — PayPal:** [paypal.me/paypalmemartinamanecer](https://paypal.me/paypalmemartinamanecer)

## ¿Qué podés hacer con este programa?

- **Ingresar fácilmente:** Iniciás sesión con tu DNI y tu número de credencial (CUD, INCUCAI o pases municipales/provinciales).
- **Recordar credenciales (opcional):** Si querés, podés hacer que el programa recuerde tus datos de ingreso para no tener que escribirlos cada vez que uses el programa.
- **Buscar sin complicaciones:** Escribís tu origen y destino, y el programa te va a ir sugiriendo las localidades.
- **Búsquedas a tu medida:** Buscás pasajes para un día específico, revisás un rango de varios días o escaneás todas las fechas que la CNRT tenga habilitadas para el origen y destino que ingreses.
- **Resultados a tu medida:** Por defecto el programa muestra solamente los servicios con lugares disponibles, pero también podés elegir **Mostrar todos los servicios** para consultar los que ya tienen el cupo cubierto.
- **Reservas seguras:** Antes de confirmar, el programa vuelve a verificar en tiempo real que el lugar siga disponible. Los servicios sin cupo pueden mostrarse como información, pero no se pueden reservar.
- **Acompañante:** Si solicitás dos pasajes, el programa pide los datos del acompañante que exige CNRT y puede recordarlos de forma cifrada para futuras reservas.
- **Personalizá tu viaje:** Elegís si preferís viajar en planta baja o alta y especificás el motivo.
- **Gestioná tus pasajes:** En la sección **Mis solicitudes** vas a poder leer todos los detalles de tus pasajes y gestionarlos.

## Para programadores (instalación desde el código fuente)

Si preferís ejecutar el código directamente, necesitás Python (3.10, 3.11 o 3.12 de 64 bits).

1. Extraé los archivos.
2. Abrí el archivo `instalar.bat` (si no tenés Python, este archivo va a intentar instalarlo por vos usando Winget, además de preparar todo lo necesario).
3. Abrí `ejecutar.bat` para iniciar.

## Privacidad y seguridad

- **Tus datos están protegidos:** Si decidís activar **Recordar credenciales** o **Recordar datos del acompañante**, esos datos se cifran con la protección DPAPI de Windows y quedan vinculados a tu usuario de la computadora. Las credenciales y el acompañante se guardan por separado.
- **Estadísticas opcionales y anónimas:** Para ayudarme a mejorar el programa, podés elegir enviarme estadísticas de uso. Si lo activás desde el menú de Ayuda, solamente se van a enviar datos técnicos (versión de Windows, qué lector de pantalla o ajuste de accesibilidad usás), así puedo seguir mejorándolo para que las personas tengan o no una discapacidad puedan usarlo mejor.

## Cómo sacar un pasaje

Para buscar y reservar un pasaje, primero ingresá tus datos de sesión (DNI y credencial), elegí si el programa va a recordar esos datos para que no tengas que ponerlos de nuevo cada vez y presioná **Ingresar**.

Después seleccioná la localidad de **Origen** y **Destino** (podés escribir el nombre y usar las **flechas Arriba/Abajo** para seleccionar las opciones de la lista según lo que busques, confirmando con **Enter**).

Luego, elegí una de las **3 formas de búsqueda disponibles**:

1. **Buscar fecha específica (`Alt + S`):** Te permite consultar un día puntual. Podés escribir la fecha en formato `DD-MM-AAAA` (ej. `15-10-2026`) o usar los cuadros de día, mes y año. Dentro del cuadro de fecha, podés cambiar de día rápido con las flechas **Arriba/Abajo**.
2. **Buscar rango de fechas (`Alt + G`):** Podés elegir una fecha de inicio y una de fin para consultar varios días seguidos (ej. del `10-10-2026` al `15-10-2026`).
3. **Escanear todas las fechas disponibles (`Alt + E`):** Revisa de forma automática todas las fechas permitidas por la CNRT para el origen y destino que coloques.

En **Mostrar (`Alt + R`)** tenés dos botones de opción: **Mostrar solo servicios libres**, seleccionado por defecto, y **Mostrar todos los servicios**. En este segundo modo también aparecen los servicios que CNRT marca como no disponibles, identificados claramente y sin posibilidad de reservarlos.

Para iniciar la búsqueda presioná **Alt + F**. Al terminar, el foco del teclado salta automáticamente a la lista de resultados.

Elegí tu asiento (planta baja o alta). Si pediste dos pasajes, completá los datos del acompañante: tipo y número de documento, apellido y nombre. Podés marcar **Recordar datos del acompañante** para que se carguen automáticamente en próximas reservas. Luego prepará la reserva, revisá la confirmación y enviá la solicitud.

## Cómo gestionar "Mis solicitudes"

Desde la sección **Mis solicitudes** podés revisar y administrar todos los pasajes que tengas pedidos o reservados. En esta pantalla podés hacer 3 cosas principales:

1. **Consultar tus reservas:** Podés leer todos los datos de cada pasaje (origen, destino, empresa, fecha, horario, correo electrónico asociado, cantidad de pasajes y el estado actual del trámite).
2. **Modificar tus datos:** Si la CNRT lo permite para ese pasaje, podés cambiar tu dirección de correo electrónico de contacto o tu preferencia de ubicación (planta baja / alta).
3. **Anular pasajes:** Si ya no vas a viajar, podés cancelar la solicitud directamente desde la aplicación cuando el sistema de CNRT tenga la opción disponible.

## Tips de accesibilidad y uso.

- Podés moverte de un control a otro cómodamente usando las teclas **Tab** y **Shift + Tab** o usando el ratón, además de los atajos de teclado.
- Presioná **F6** en cualquier momento para saltar al cuadro de **Estado** y escuchar con tu lector de pantalla si lo usás los  últimos mensajes y novedades del programa.

## Detalles técnicos y límites

El programa funciona interactuando directamente con la página web de la CNRT. Si en el futuro la CNRT cambia el diseño de su página, las rutas o los nombres de los botones, la aplicación se va a detener y te va a mostrar un mensaje de error claro en lugar de intentar hacer una reserva a ciegas con datos incorrectos.

## Licencia

Este proyecto utiliza la Licencia no comercial PolyForm 1.0.0. Podés usar, modificar y compartir el código libremente, pero no está permitido su uso comercial o venta. Para más detalles, consultá el archivo `LICENSE.txt`.

## Historial de cambios

Consultá el [historial completo de versiones](CHANGELOG.md).
