# Memoria

Dos apps para el cuidado de personas con Alzheimer, hechas con un solo proyecto (Expo + React Native + Firebase):

| App | Para quién | Qué hace |
|---|---|---|
| **Memoria** (`APP_VARIANT=paciente`) | La persona con Alzheimer | Pantalla muy simple: fecha y hora habladas, **Mi familia** (fotos + QR), **Mis pastillas**, **Mi día**, llamar a su contacto y botón **Necesito ayuda**. Comparte su ubicación y batería. |
| **Memoria Cuidador** (`APP_VARIANT=cuidador`) | Familiares, médicos, vecinos | Ubicación en Google Maps y recorrido del día, alertas de emergencia, agenda, medicinas y su cumplimiento, familiares con su QR para imprimir, equipo de cuidado con roles, bitácora, llamadas y WhatsApp. |

Se instalan como dos apps separadas (nombre, ícono y paquete distintos), pero comparten el código.

---

## 1. Probar ya, sin configurar nada (modo demostración)

Sin claves de Firebase, ambas apps arrancan con **datos de ejemplo** (María, su hija Ana, sus medicinas y su día). Nada se guarda ni se comparte entre celulares; sirve para ver y probar las pantallas.

1. Instala **Expo Go** en tu celular (Play Store / App Store).
2. En esta carpeta, abre una terminal y ejecuta:

```bash
npm run paciente
```

3. Escanea el QR que aparece con Expo Go (Android) o con la cámara (iPhone).

Para la app del cuidador (en otra terminal):

```bash
npm run cuidador
```

También puedes verlas en el navegador con `npm run paciente:web` o `npm run cuidador:web` (el mapa, la cámara y las notificaciones funcionan mejor en el celular).

> **En Windows con PowerShell** escribe `npm.cmd` en lugar de `npm` (por ejemplo `npm.cmd run paciente`): PowerShell suele bloquear el script `npm.ps1`. Siempre ejecútalo dentro de la carpeta `memoria-app`.
>
> **Si el celular no abre la app** (se queda cargando o dice que no puede conectar), la red Wi-Fi probablemente aísla los dispositivos (pasa en escuelas y oficinas). Usa el modo túnel, que envía la app por internet:
>
> ```bash
> npm run paciente:tunel
> ```
>
> o `npm run cuidador:tunel`, y escanea el QR nuevo.

> 💡 En la app del paciente, **mantén presionada la fecha 3 segundos** para abrir los ajustes (pensados para el cuidador).

---

## 2. Configurar Firebase (gratis, sin tarjeta)

1. Entra a <https://console.firebase.google.com> → **Agregar proyecto** (puedes desactivar Google Analytics).
2. **Authentication** → *Comenzar* → en *Método de acceso* habilita:
   - **Correo electrónico/contraseña** (para los cuidadores)
   - **Anónimo** (para el celular del paciente, que no escribe contraseñas)
3. **Firestore Database** → *Crear base de datos* → modo **producción** → elige la región más cercana.
4. En Firestore → pestaña **Reglas**: borra lo que hay, pega el contenido de [`firestore.rules`](firestore.rules) y pulsa **Publicar**.
5. ⚙️ **Configuración del proyecto** → *Tus apps* → ícono **web `</>`** → registra la app (sin Hosting). Copia los valores de `firebaseConfig`.
6. Copia `.env.example` como `.env` y pega cada valor en su línea `EXPO_PUBLIC_FIREBASE_*`.
7. Reinicia `npm run paciente` / `npm run cuidador`. El aviso amarillo de “Modo demostración” desaparece.

Las fotos se guardan comprimidas dentro de Firestore, así que **no hace falta Firebase Storage** (que exige el plan de pago).

### Primer uso real

1. En **Memoria Cuidador**: *Crear cuenta* → *Registrar a la persona que cuido*.
2. **Más → Celular del paciente**: aparece un QR y un código de 6 letras.
3. En el celular del paciente, abre **Memoria**: escanea ese QR (o escribe el código) y acepta los permisos de **ubicación (“Todo el tiempo”)** y **notificaciones**.
4. En el cuidador, agrega **Familia** (con foto → se genera su QR para imprimir), **Medicinas** y **Agenda**: aparecen al instante en el celular del paciente.
5. Para sumar a más personas: **Más → Invitar a alguien** (familiar, médico o vecino) y comparte el código.

---

## 3. Compilar las apps (necesario para usarlas de verdad)

Expo Go sirve para probar, pero tiene límites: **no comparte la ubicación con la app cerrada** y en Android **no recibe notificaciones push** (las alertas de emergencia con la app del cuidador cerrada). Para eso hay que compilar las apps con EAS (en la nube, no necesitas Android Studio):

1. Crea una cuenta gratis en <https://expo.dev>.
2. En esta carpeta:

```bash
npx eas-cli@latest login
```

Cada app es un proyecto distinto en expo.dev (`memoria-paciente` y `memoria-cuidador`), así que se inicializa una vez por app:

```bash
npx cross-env APP_VARIANT=paciente npx eas-cli@latest init
```

```bash
npx cross-env APP_VARIANT=cuidador npx eas-cli@latest init
```

3. Copia el **Project ID** de cada una (o búscalo en expo.dev → el proyecto) en `PROYECTOS_EAS` dentro de `app.config.ts`, y tu usuario de Expo en `owner`. Ya están puestos los de la cuenta `lycks`.
4. **Google Maps** (solo Android; en iPhone se usa Apple Maps): en <https://console.cloud.google.com> → *APIs y servicios* → habilita **Maps SDK for Android** → *Credenciales* → *Crear clave de API*, y pégala en `GOOGLE_MAPS_API_KEY` del `.env`.
5. **Push en Android** (solo la app del cuidador recibe avisos):
   - En Firebase → *Project Overview* → *Add app* → **Android**, paquete `com.memoria.cuidador` → descarga `google-services.json` y guárdalo en esta carpeta (junto a `app.config.ts`).
   - Sube la llave de servicio de Firebase a EAS siguiendo <https://docs.expo.dev/push-notifications/fcm-credentials/>.

### Android (APK para instalar directo)

```bash
npx eas-cli@latest build -p android --profile paciente
```

```bash
npx eas-cli@latest build -p android --profile cuidador
```

Al terminar, EAS da un enlace y un QR: ábrelo en el celular Android y descarga el APK.

### iPhone

Para instalar en un iPhone de verdad, Apple exige la **cuenta de desarrollador de Apple** (Apple Developer Program, unos USD 99 al año): <https://developer.apple.com/programs/>.

1. Registra cada iPhone donde se va a instalar (abre en el iPhone el enlace que da este comando):

```bash
npx eas-cli@latest device:create
```

2. Compila (EAS te pedirá iniciar sesión con tu Apple ID y crea los certificados y las notificaciones push por ti):

```bash
npx eas-cli@latest build -p ios --profile paciente
```

```bash
npx eas-cli@latest build -p ios --profile cuidador
```

3. Abre en cada iPhone el enlace de instalación que da EAS. Para agregar un iPhone nuevo después, repite el paso 1 y vuelve a compilar.

En el iPhone del paciente conviene activar **Acceso guiado** (Ajustes → Accesibilidad → Acceso guiado) para que no salga de la app por accidente; en Android, **Fijar pantalla** (Ajustes → Seguridad).

> El archivo `.easignore` hace que `.env` sí se suba al compilar, para que la app tenga las claves.
> Para publicar en Google Play o la App Store, ambas tiendas revisan las apps con ubicación en segundo plano: hay que explicar el uso (seguridad de una persona con demencia) en la ficha de la app.

---

## 4. Cómo funciona cada parte

- **Ubicación**: el celular del paciente envía su posición cada ~5 min o cada 50 m, aunque la app esté cerrada (app compilada). El cuidador ve el punto, el recorrido del día, la batería, y un botón **Cómo llegar** que abre Google Maps con la ruta.
- **Botón de emergencia**: hay que mantenerlo presionado 2.5 s (evita toques accidentales). Guarda la alerta con la ubicación, avisa por push a todo el equipo y abre el marcador con el número del contacto principal listo para llamar.
- **Pastillas**: alarma exacta a cada hora con el nombre y la dosis. El paciente toca “Ya me la tomé”; el cuidador ve cada toma como *Tomada*, *Le toca ahora* o *No confirmada* (30 min de tolerancia), y puede marcarla si se la dio en persona.
- **Familia y QR**: cada familiar tiene foto, parentesco, edad, teléfono y notas. Su QR **solo contiene un identificador**, no datos personales: un extraño que lo escanee no ve nada. Al escanearlo con Memoria (o al tocar la foto), la ficha se muestra en grande y **se lee en voz alta**.
- **Roles**: *Familiar* y *Médico* pueden editar todo; *Vecino o amigo* solo ve la ubicación y recibe emergencias. Las reglas de Firestore hacen cumplir estos permisos en el servidor.

## 5. Ajustes regionales

En [`src/config.ts`](src/config.ts): número de emergencias (`911` por defecto), idioma de la voz (`es-MX`), minutos de tolerancia de las pastillas y vigencia de los códigos.

## 6. Pendientes sugeridos

- Zonas seguras (aviso si sale de casa o del barrio).
- Notas de voz grabadas por cada familiar (“Hola mamá, soy Ana…”).
- QR “Si me encuentras perdido” para pulsera o cartera, con una página pública de contacto.
- Aviso automático al cuidador cuando una pastilla no se confirma (requiere Cloud Functions, plan Blaze).
- PIN para los ajustes del paciente.

## 7. Estructura

```
src/
  app/                 Pantallas (Expo Router)
    paciente/          App Memoria: inicio, familia, pastillas, mi día, escanear, ayuda, ajustes, vincular
    cuidador/          App Memoria Cuidador: login, pestañas y formularios
  componentes/         Botones grandes, QR, mapa, escáner, UI del cuidador
  datos/               Firebase, modo demostración, API, sesiones de cada app
  servicios/           Ubicación en segundo plano, notificaciones, emergencia, voz, fotos, llamadas
  utilidades/          Fechas en español, distancias y enlaces de Google Maps, QR
firestore.rules        Reglas de seguridad de la base de datos
app.config.ts          Configuración de las dos variantes
```

Comandos útiles: `npm run typecheck` (tipos) y `npx eslint .` (estilo).
