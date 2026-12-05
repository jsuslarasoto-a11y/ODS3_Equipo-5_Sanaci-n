# Guía del código de Memoria

Esta guía explica **cómo está pensado el proyecto** y **qué hace cada archivo**, para que puedas
seguirlo por tu cuenta. Léela con el código abierto al lado.

---

## 1. La idea en una frase

Es **un solo proyecto** que produce **dos apps**:

| App | Para quién | Carpeta de pantallas |
|---|---|---|
| **Memoria** | La persona con Alzheimer | `src/app/paciente/` |
| **Memoria Cuidador** | Familiares, médicos y vecinos | `src/app/cuidador/` |

Las dos comparten la misma base de datos (Firebase) y el mismo código de datos y servicios.
Lo que cambia es **qué pantallas se muestran**.

### Tecnologías

| Pieza | Para qué |
|---|---|
| **Expo (SDK 58) + React Native** | Una sola base de código para Android e iPhone |
| **TypeScript** | JavaScript con tipos: el editor te avisa de errores antes de correr la app |
| **Expo Router** | La navegación: cada archivo dentro de `src/app/` es una pantalla |
| **Firebase Authentication** | Cuentas de los cuidadores (correo y contraseña) y cuenta anónima del paciente |
| **Cloud Firestore** | La base de datos en tiempo real: lo que guarda uno, lo ve el otro al instante |
| **Expo Push** | Avisos de emergencia de un celular a otro |
| **EAS Build** | Compila las apps en la nube (APK para Android, instalable para iPhone) |

---

## 2. Cómo se eligen las dos apps (variantes)

```mermaid
flowchart LR
  A["APP_VARIANT=paciente<br/>o cuidador"] --> B["app.config.ts<br/>nombre, slug, paquete,<br/>permisos, extra.variante"]
  B --> C["src/config.ts<br/>VARIANTE"]
  C --> D["src/app/_layout.tsx<br/>Stack.Protected"]
  D -->|paciente| E["src/app/paciente/*"]
  D -->|cuidador| F["src/app/cuidador/*"]
```

1. **`APP_VARIANT`** es una variable de entorno. La ponen los scripts de `package.json`
   (`npm run paciente`, `npm run cuidador`) y los perfiles de `eas.json` al compilar.
2. **`app.config.ts`** la lee y arma la configuración de esa app: nombre ("Memoria" o
   "Memoria Cuidador"), `slug`, paquete de Android/iOS (`com.memoria.paciente` o
   `com.memoria.cuidador`), permisos (solo el paciente pide ubicación en segundo plano) y guarda
   `extra.variante`.
3. **`src/config.ts`** lee `extra.variante` en tiempo de ejecución y exporta `VARIANTE`.
4. **`src/app/_layout.tsx`** (la raíz de la navegación) usa `Stack.Protected`: la app del paciente
   solo puede abrir `/paciente/...` y la del cuidador solo `/cuidador/...`.
5. **`src/app/index.tsx`** es la primera pantalla: solo redirige a `/paciente` o `/cuidador`.

> Por qué así: mantener una sola base de código evita copiar y pegar la lógica de datos entre dos
> proyectos. Al instalarse son dos apps distintas, cada una con su ícono y su nombre.

---

## 3. Orden recomendado para leer el código

1. `app.config.ts`: la configuración de las dos apps.
2. `src/config.ts`: los ajustes generales (Firebase, número de emergencia, idioma de la voz).
3. `src/tipos.ts`: **los datos que maneja la app** (Paciente, Familiar, Medicamento…). Es el mejor
   mapa del proyecto.
4. `src/datos/backend.ts` → `backend-firebase.ts` y `backend-demo.ts`: cómo se leen y guardan datos.
5. `src/datos/api.ts`: todas las operaciones (crear paciente, vincular, registrar toma…).
6. `src/datos/hooks.ts`: cómo las pantallas reciben datos en tiempo real.
7. `src/datos/sesion-paciente.tsx` y `sesion-cuidador.tsx`: quién está usando la app.
8. `src/app/_layout.tsx`, luego `src/app/paciente/_layout.tsx` y `src/app/cuidador/_layout.tsx`.
9. Las pantallas, empezando por `src/app/paciente/index.tsx`.
10. `src/servicios/`: ubicación, notificaciones, emergencia, voz, fotos.

---

## 4. Mapa de carpetas

```
memoria-app/
├─ app.config.ts          Configuración de las dos apps (según APP_VARIANT)
├─ index.ts               Punto de entrada: registra la tarea de ubicación y arranca Expo Router
├─ metro.config.js        Empaquetador: una caché distinta por variante
├─ eas.json               Perfiles de compilación en la nube (paciente / cuidador)
├─ firestore.rules        Reglas de seguridad de la base de datos
├─ .env                   Claves de Firebase (NO se sube a git)
├─ docs/GUIA-DEL-CODIGO.md  Esta guía
└─ src/
   ├─ config.ts           Ajustes generales y modo demostración
   ├─ tipos.ts            Tipos de datos (Paciente, Familiar, Medicamento…) y roles
   ├─ tema.ts             Colores de cada app e íconos de la agenda
   ├─ app/                PANTALLAS (cada archivo = una pantalla)
   │  ├─ _layout.tsx      Raíz: decide qué parte se puede abrir
   │  ├─ index.tsx        Redirige a /paciente o /cuidador
   │  ├─ paciente/        App "Memoria"
   │  └─ cuidador/        App "Memoria Cuidador"
   ├─ componentes/        Piezas visuales reutilizables
   │  ├─ paciente/        Botones grandes, botón SOS, encabezado con fecha, marco de pantalla
   │  └─ cuidador/        Botones, campos, tarjetas, vigilante de alertas, selector de foto
   ├─ datos/              Todo lo que lee o guarda información
   ├─ servicios/          Funciones del celular: ubicación, notificaciones, voz, llamadas, fotos
   └─ utilidades/         Funciones puras: fechas en español, distancias, códigos QR
```

---

## 5. El modelo de datos (Firestore)

Firestore guarda **documentos** dentro de **colecciones**, como carpetas con fichas. Esta es la
estructura completa:

```
cuidadores/{uid}                  Perfil de cada cuidador: nombre, teléfono
vinculos/{CODIGO}                 Códigos de 6 letras para vincular celular o invitar cuidadores
pacientes/{pacienteId}            La persona cuidada
   ├─ familiares/{id}             Fotos y datos de la familia (para "Mi familia" y los QR)
   ├─ medicamentos/{id}           Nombre, dosis, horarios ["08:00", "20:00"]
   ├─ tomas/{fecha_med_hora}      Cada pastilla confirmada como tomada
   ├─ agenda/{id}                 Actividades: diarias o de un día específico
   ├─ alertas/{id}                Emergencias (botón "Necesito ayuda")
   ├─ recorrido/{id}              Puntos de ubicación del día (para dibujar el recorrido)
   ├─ equipo/{uid}                Cada cuidador de este paciente: nombre, rol, token push
   └─ bitacora/{id}               Notas compartidas entre cuidadores
```

Campos importantes del documento `pacientes/{id}` (ver `Paciente` en `src/tipos.ts`):

| Campo | Qué es |
|---|---|
| `cuidadores` | Lista de `uid` de las cuentas que lo cuidan. Así se buscan "mis pacientes". |
| `roles` | `{ uid: 'familiar' \| 'medico' \| 'vecino' }`. El vecino solo puede ver. |
| `dispositivoUid` | La cuenta anónima del celular del paciente que está vinculado. |
| `ubicacion`, `bateria` | Lo último que mandó el celular del paciente. |
| `contactoPrincipal` | A quién llama el botón verde y el de emergencia. |

**Detalles de diseño que conviene entender:**

- **Las fechas y horas se guardan como números** (`Date.now()`, milisegundos) y los horarios como
  texto `"HH:MM"`. Es más simple de comparar y ordenar.
- **El ID de una toma es predecible**: `2026-11-05_donepezilo_0800`. Si la persona toca dos veces
  "Ya me la tomé", se escribe el mismo documento y no se duplica (ver `idToma` en
  `src/utilidades/fechas.ts`).
- **Las fotos se guardan dentro del documento**, comprimidas a 480 px en formato JPEG base64
  (`src/servicios/fotos.ts`). Así no hace falta Firebase Storage, que exige plan de pago.
  Firestore permite hasta 1 MB por documento; una foto así pesa unos 30-60 KB.
- **El QR de un familiar solo contiene su ID** (`memoria://paciente/familia/abc123`), no sus datos.
  Si un extraño lo escanea, no ve nada privado.

---

## 6. La capa de datos (`src/datos/`)

```mermaid
flowchart TB
  P["Pantallas<br/>src/app/*"] --> H["hooks.ts<br/>useDocumento / useColeccion"]
  P --> A["api.ts<br/>crearPaciente, registrarToma…"]
  H --> B["backend.ts<br/>interfaz común"]
  A --> B
  B -->|hay claves en .env| F["backend-firebase.ts<br/>Firestore"]
  B -->|sin claves| D["backend-demo.ts<br/>memoria + semilla-demo.ts"]
```

### `backend.ts`: una interfaz con 7 operaciones
Todo se hace con **rutas de texto** (`"pacientes/abc/familiares/xyz"`):
`escucharDoc`, `escucharColeccion`, `leerDoc`, `leerColeccion`, `guardar`, `agregar`, `borrar`.

Hay dos implementaciones:
- **`backend-firebase.ts`**: traduce cada operación a Firestore (`onSnapshot`, `setDoc`, `addDoc`…).
- **`backend-demo.ts`**: guarda todo en un `Map` en memoria y avisa a los "oyentes" cuando algo cambia.
  Lo llena `semilla-demo.ts` con María, Ana, sus medicinas y su día.

`backend.ts` elige una u otra con `MODO_DEMO` (de `src/config.ts`): si `.env` no tiene la clave de
Firebase, la app funciona en modo demostración. **Así pudiste ver las pantallas antes de configurar
Firebase.**

### `firebase.ts`
Inicia Firebase **solo la primera vez que se usa** (para no tocarlo en modo demo). En el celular
guarda la sesión con `AsyncStorage` (`getReactNativePersistence`), para que no tengas que volver a
iniciar sesión cada vez que abres la app.

### `api.ts`: todas las operaciones con nombre
Aquí está la lógica de negocio: `registrarCuidador`, `iniciarSesion`, `recuperarContrasena`,
`crearPaciente`, `crearCodigo`, `unirseComoCuidador`, `vincularDispositivo`, `reportarUbicacion`,
`registrarToma`, `crearAlerta`, `marcarAlertaAtendida`, `guardarFamiliar`, `guardarMedicamento`,
`guardarEvento`, `agregarNota`… También define `rutas`, para no escribir las rutas a mano en cada
pantalla.

### `hooks.ts`: datos en tiempo real para las pantallas
```ts
const { datos: familiares, cargando } = useColeccion<Familiar>(rutas.familiares(pacienteId));
```
- Se suscribe a Firestore y **vuelve a dibujar la pantalla cada vez que los datos cambian**. Por eso
  cuando el cuidador agrega una medicina, aparece al instante en el celular del paciente.
- Al salir de la pantalla cancela la suscripción (el `return` del `useEffect`).
- Si la ruta es `null` no escucha nada. Sirve cuando todavía no hay paciente.
- Guarda junto a los datos la "clave" de la consulta, para no mostrar por un instante datos de la
  consulta anterior.
- `useAhora()` devuelve la hora actual y se renueva cada 30 s. Sirve para relojes y para estados
  que dependen de la hora, como "le toca ahora".

### `almacen.ts`
Lo que se guarda **en el propio celular** (no en la nube): a qué paciente está vinculado este celular
y qué paciente tiene abierto el cuidador.

### Las dos "sesiones" (React Context)
Un **Context** es una forma de compartir datos con todas las pantallas sin pasarlos uno por uno.

**`sesion-paciente.tsx`** (`SesionPacienteProvider`, `useSesionPaciente()`):
1. Inicia una **cuenta anónima** de Firebase (la persona no escribe correo ni contraseña).
2. Lee de `almacen.ts` a qué paciente está vinculado este celular.
3. Escucha el documento del paciente.
4. Arranca el **rastreo de ubicación** (`servicios/ubicacion.ts`).
5. Escucha medicamentos y agenda, y **reprograma las alarmas** cuando cambian.
6. Expone `vincular(codigo)` y `desvincular()`.

**`sesion-cuidador.tsx`** (`SesionCuidadorProvider`, `useSesionCuidador()`):
1. Escucha si hay sesión iniciada (`onAuthStateChanged`).
2. Lee el perfil del cuidador y **busca sus pacientes** (`cuidadores array-contains uid`).
3. Elige el paciente activo (puede cuidar a varios).
4. Calcula su `rol` y `puedeEditar` (el vecino no puede editar).
5. Guarda el **token push** del celular en `equipo/{uid}`, para que el paciente le pueda avisar.

`conPaciente(Pantalla)` envuelve las pantallas del cuidador que necesitan un paciente elegido. Si no
hay paciente, no dibuja nada en lugar de fallar.

---

## 7. Navegación y pantallas

Expo Router convierte archivos en pantallas: `src/app/paciente/pastillas.tsx` es la ruta
`/paciente/pastillas`. Un archivo `[id].tsx` recibe un parámetro (`/paciente/familia/abc`), que se
lee con `useLocalSearchParams()`. Los `_layout.tsx` definen cómo se agrupan las pantallas.

### App del paciente (`src/app/paciente/`)

| Archivo | Qué hace |
|---|---|
| `_layout.tsx` | Pone la sesión del paciente. **Si el celular no está vinculado, solo deja ver `vincular`.** |
| `vincular.tsx` | Primera configuración: escanear el QR del cuidador o escribir el código. |
| `index.tsx` | Inicio: fecha y hora (se leen en voz alta), 4 botones grandes y botón "Necesito ayuda". |
| `familia/index.tsx` | Fotos de la familia y botón para escanear un QR. |
| `familia/[id].tsx` | Ficha de un familiar: foto grande y "Se llama Ana. Es tu hija…", **leído en voz alta**. |
| `escanear.tsx` | Cámara que lee el QR y abre la ficha correspondiente. |
| `pastillas.tsx` | Dosis de hoy con su estado y el botón "Ya me la tomé". |
| `mi-dia.tsx` | Agenda de hoy, con "lo que sigue" resaltado. |
| `ayuda.tsx` | Se abre al soltar el SOS: avisa a la familia y abre el marcador para llamar. |
| `ajustes.tsx` | Oculta (fecha presionada 3 s): estado de la ubicación, prueba de aviso, desvincular. |

Componentes propios en `src/componentes/paciente/`: `Pantalla` (marco con botón "Volver" grande),
`Botones` (`BotonGrande` cuadrado y `BotonAccion` ancho), `BotonSOS` (hay que mantenerlo presionado)
y `EncabezadoFecha`.

### App del cuidador (`src/app/cuidador/`)

`_layout.tsx` decide qué se puede ver según el estado:

```
¿Hay sesión?  no → login
              sí → ¿tiene paciente?  no → bienvenida (crear paciente o unirse con código)
                                     sí → pestañas + formularios
```

| Archivo | Qué hace |
|---|---|
| `login.tsx` | Entrar, crear cuenta y "¿Olvidaste tu contraseña?". |
| `bienvenida.tsx` | Registrar a la persona que cuidas o unirte a un equipo con un código. |
| `(tabs)/_layout.tsx` | Las 6 pestañas de abajo. |
| `(tabs)/index.tsx` | Inicio: emergencias activas, batería, última ubicación, medicinas de hoy, lo que sigue. |
| `(tabs)/mapa.tsx` | Mapa con la posición y el recorrido de hoy, y botones "Cómo llegar" y "Abrir en Google Maps". |
| `(tabs)/agenda.tsx` | Actividades diarias y de fechas específicas. |
| `(tabs)/medicinas.tsx` | Dosis de hoy, "Marcar como tomada" y la lista de medicamentos. |
| `(tabs)/familia.tsx` | Familiares y botón al QR de cada uno. |
| `(tabs)/mas.tsx` | Datos del paciente, celular vinculado, bitácora, equipo, cambiar de paciente, salir. |
| `familiar/[id].tsx`, `medicamento/[id].tsx`, `evento/[id].tsx` | Formularios para crear o editar (`id = "nuevo"` para crear). |
| `familiar-qr/[id].tsx` | Muestra el QR e imprime una hoja con 4 tarjetas para recortar. |
| `vincular-celular.tsx` | Genera el código o QR para vincular el celular del paciente. |
| `invitar.tsx` | Genera un código para sumar a otro cuidador con un rol. |
| `paciente-datos.tsx`, `bitacora.tsx` | Editar datos del paciente y notas compartidas. |

`src/componentes/cuidador/VigilanteAlertas.tsx` está siempre activo en la app del cuidador: escucha
las alertas y, si llega una nueva, vibra y muestra el aviso.

---

## 8. Los flujos principales paso a paso

### a) Primer uso: cuenta, paciente y vinculación

```mermaid
sequenceDiagram
  participant C as App cuidador
  participant F as Firestore
  participant P as App paciente
  C->>F: registrarCuidador → cuidadores/{uid}
  C->>F: crearPaciente → pacientes/{id} (cuidadores=[uid], roles={uid: familiar})
  C->>F: crearCodigo → vinculos/ABC234 (tipo dispositivo, vence en 24 h)
  Note over C: Muestra QR "MEMORIA-VINCULAR:ABC234"
  P->>F: cuenta anónima (asegurarSesionDispositivo)
  P->>F: lee vinculos/ABC234 → pacienteId
  P->>F: pacientes/{id}.dispositivoUid = uid anónimo
  Note over P: Las reglas comprueban que el código existe,<br/>es de ese paciente y no ha vencido
  P->>P: guarda pacienteId en el celular → muestra Inicio
```

Archivos: `api.ts` (`crearPaciente`, `crearCodigo`, `vincularDispositivo`),
`cuidador/vincular-celular.tsx`, `paciente/vincular.tsx`, `utilidades/qr.ts`.

### b) Ubicación

1. `index.ts` importa `servicios/tareas.ts` **antes que nada**, que registra la tarea
   `memoria-ubicacion`. Debe definirse al cargar la app porque Android puede despertarla en
   segundo plano sin abrir ninguna pantalla.
2. `iniciarRastreo()` (`servicios/ubicacion.ts`) pide permisos y, si se permite "Todo el tiempo",
   inicia la ubicación en segundo plano: cada ~5 min o 50 m, con una notificación fija
   "Memoria te acompaña", que Android exige. Si no se puede (por ejemplo en Expo Go), usa
   `seguirEnPrimerPlano()` mientras la app está abierta.
3. Cada posición pasa por `enviarUbicacion()` (máximo una cada 30 s), que lee la batería y llama a
   `reportarUbicacion()` (`api.ts`).
4. `reportarUbicacion()` actualiza `pacientes/{id}.ubicacion` y **solo agrega un punto al recorrido si
   se movió más de 25 m o pasaron 10 min**, para no llenar la base de datos.
5. El cuidador lo ve en `(tabs)/mapa.tsx` con `componentes/MapaPaciente.tsx`. En la web y en Android
   sin clave de Google Maps se muestra una tarjeta en lugar del mapa.

### c) Botón de emergencia

1. `BotonSOS` usa una animación de 2.5 s. Si sueltas antes, se cancela, lo que evita toques
   accidentales.
2. Al completarse abre `paciente/ayuda.tsx`, que llama a `pedirAyuda()` (`servicios/emergencia.ts`):
   - obtiene la ubicación más precisa que pueda en 6 s;
   - crea `alertas/{id}` con la ubicación;
   - lee `equipo/*` y manda un **push** a cada cuidador con token (`enviarPush`).
3. Luego abre el marcador del teléfono con el número del contacto principal (`servicios/llamadas.ts`).
4. En el celular del cuidador: si la app está abierta, `VigilanteAlertas` muestra el aviso al
   instante; si está cerrada, llega la notificación push (solo en la app compilada).
5. En `(tabs)/index.tsx` la alerta queda en rojo hasta que alguien toca "Ya está atendida".

### d) Pastillas

- El cuidador crea medicamentos con horarios (`medicamento/[id].tsx`).
- El celular del paciente programa una **alarma diaria por cada horario**
  (`programarRecordatorios` en `servicios/notificaciones.ts`). Usa `delivery: 'alarmClock'` para que
  Android no la retrase.
- `dosisDelDia()` (`utilidades/fechas.ts`) combina medicamentos y tomas de hoy y calcula el estado:

  | Estado | Cuándo |
  |---|---|
  | `pendiente` | Todavía no es la hora |
  | `toca` | Ya es la hora (hasta 30 min después) |
  | `olvidada` | Pasaron más de 30 min sin confirmar |
  | `tomada` | Existe la toma de hoy |

- "Ya me la tomé" llama a `registrarToma()`. El cuidador ve el estado al instante y puede marcarla
  él mismo.

### e) Familia y QR

1. El cuidador crea un familiar con foto (`familiar/[id].tsx`) y pasa directo a su QR
   (`familiar-qr/[id].tsx`).
2. El QR se dibuja con `trazoQR()` (`utilidades/qr.ts`): la librería `qrcode` calcula los cuadritos y
   se dibujan como un trazo SVG. Para imprimir se arma una página HTML con `svgQR()` y se manda a
   `expo-print`.
3. El paciente escanea (`escanear.tsx` + `componentes/EscanerQR.tsx`). `leerQR()` reconoce el
   contenido y abre `familia/[id].tsx`, que **lee la ficha en voz alta** (`servicios/voz.ts`, a 0.85 de
   velocidad).

### f) Equipo de cuidado y roles

- `invitar.tsx` crea un código `tipo: 'cuidador'` con un rol.
- La otra persona crea su cuenta y en `bienvenida.tsx` usa `unirseComoCuidador()`, que se agrega a
  `cuidadores` con `arrayUnion` y escribe su rol.
- `puedeEditar` (de la sesión) oculta los botones de editar a los vecinos. **Las reglas de
  Firestore lo hacen cumplir también en el servidor.**

---

## 9. Seguridad: `firestore.rules`

La app nunca confía en el celular: **las reglas de Firestore deciden quién puede leer o escribir
qué**, aunque alguien modifique la app.

| Función en las reglas | Significa |
|---|---|
| `esCuidador(pid)` | Tu `uid` está en `pacientes/{pid}.cuidadores` |
| `puedeEditar(pid)` | Eres cuidador con rol `familiar` o `medico` |
| `esDispositivo(pid)` | Eres la cuenta anónima vinculada a ese paciente |
| `vinculaDispositivo(pid)` | Te vinculas con un código vigente de ese paciente |
| `seUneCuidador(pid)` | Te agregas a ti mismo con el rol exacto de la invitación |

Ejemplos:
- El celular del paciente **solo puede cambiar** `ubicacion` y `bateria` de su documento, y crear
  alertas, tomas y puntos de recorrido.
- Un vecino puede leer todo, pero no editar familia, medicinas ni agenda.
- Los códigos de `vinculos` se pueden leer **si conoces el código**, pero no listar.

Si cambias qué datos se guardan, **actualiza también las reglas** y vuelve a publicarlas en la consola
de Firebase.

---

## 10. Decisiones y problemas que ya resolvimos

| Situación | Solución en el código |
|---|---|
| Ver la app sin configurar Firebase | Modo demostración (`backend-demo.ts`) |
| Expo Go no trae todo lo de notificaciones | `require` dentro de `try` en `servicios/notificaciones.ts` |
| La APK se cerraba al abrir | Faltaba `expo-font`, que usan los íconos. Corre `npx expo-doctor` antes de compilar |
| Las dos apps compartían sesión en Expo Go | Un `slug` distinto por variante en `app.config.ts` |
| La configuración de una variante se colaba en la otra | Caché de Metro separada por variante en `metro.config.js` |
| El Wi-Fi de la escuela aísla los celulares | Modo túnel: `npm run paciente:tunel` |
| PowerShell bloquea `npm` | Usar `npm.cmd` |
| `EXPO_PUBLIC_*` llegaba vacío | Hay que leer cada variable por nombre, sin desestructurar (`src/config.ts`) |
| Sin clave de Google Maps el mapa sale en blanco en Android | Tarjeta alternativa en `MapaPaciente.tsx` |

---

## 11. Cómo trabajar en el proyecto

```bash
npm.cmd install                 # instalar dependencias (la primera vez)
npm.cmd run paciente            # app del paciente en Expo Go (misma red Wi-Fi)
npm.cmd run cuidador            # app del cuidador
npm.cmd run paciente:tunel      # igual, pero por internet (redes que aíslan dispositivos)
npm.cmd run typecheck           # revisar tipos
npx expo-doctor                 # revisar dependencias antes de compilar
npx eas-cli build -p android --profile paciente   # compilar APK
```

**Regla de oro:** para agregar paquetes usa `npx expo install nombre-del-paquete` (no `npm install`).
Así se instala la versión compatible con el SDK de Expo.

El `README.md` tiene el paso a paso de Firebase, la compilación con EAS y la versión de iPhone.

---

## 12. Ejercicios para seguir aprendiendo

Ordenados de más fácil a más difícil, con pistas de dónde tocar:

1. **Cambiar colores o textos de la app del paciente.** → `src/tema.ts` y las pantallas de
   `src/app/paciente/`.
2. **Agregar un ícono nuevo a la agenda** (por ejemplo "iglesia"). → `IconoEvento` en `src/tipos.ts` y
   `ICONOS_EVENTO` en `src/tema.ts`.
3. **PIN para los ajustes del paciente.** → Guarda un campo `pin` en el paciente (`paciente-datos.tsx`)
   y pídelo en `paciente/ajustes.tsx` antes de mostrar las opciones.
4. **Zonas seguras.** → Agrega `zonaSegura: { lat, lng, radio }` al paciente. En `reportarUbicacion`
   (`api.ts`) usa `distanciaMetros()` (`utilidades/geo.ts`) y, si sale de la zona, crea una alerta de
   tipo `'fuera_de_zona'`. Dibuja un `Circle` en `MapaPaciente.tsx`. No olvides las reglas.
5. **Notas de voz de cada familiar.** → Graba con `expo-audio` en `familiar/[id].tsx` y reprodúcela en
   `paciente/familia/[id].tsx`. Cuidado con el límite de 1 MB por documento.
6. **Aviso al cuidador cuando una pastilla no se confirma.** → Necesita un servidor que revise a
   cierta hora: Cloud Functions de Firebase (plan Blaze).

Antes de cada cambio grande, guarda una versión con git (`git add -A` y `git commit -m "..."`) para
poder regresar si algo se rompe.
