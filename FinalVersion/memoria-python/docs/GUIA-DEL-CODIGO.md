# Guía del código de Memoria (versión Python)

Esta guía explica **cómo está pensado** el proyecto y **qué hace cada archivo**. Léela con el código abierto al lado.

> **Actualización del 12 de noviembre de 2026:** la base de datos ya no es Firebase. Ahora es el servidor en
> Python de la carpeta `servidor/` (Flask + SQLite): `memoria/firebase.py` se reemplazó por
> `memoria/servidor_remoto.py` y las reglas de seguridad están en `servidor/reglas.py`. También hay módulos nuevos:
> `avisos.py` (zona segura, batería, celular sin señal), `privacidad.py` y `reporte.py`. Donde esta guía dice
> "Firebase", piensa en el servidor; la idea de la clase `Memoria` sigue igual.

---

## 1. La idea en una frase

Un **núcleo** en Python puro (`memoria/`) sabe hacer todo con los datos, y **cuatro interfaces** lo usan:

```mermaid
flowchart TB
  subgraph Interfaces
    EP["escritorio/paciente.py<br/>tkinter"]
    EC["escritorio/cuidador.py<br/>tkinter"]
    MP["movil/paciente/main.py<br/>Flet"]
    MC["movil/cuidador/main.py<br/>Flet"]
  end
  EP & EC & MP & MC --> API["memoria/api.py<br/>clase Memoria"]
  API -->|config.json con claves| FB["memoria/firebase.py<br/>Firebase por internet"]
  API -->|sin claves| DEMO["memoria/almacen_demo.py<br/>archivo JSON local"]
```

> **Regla de oro del proyecto:** las pantallas nunca hablan con Firebase directamente. Siempre llaman a un método
> de `Memoria` (por ejemplo `memoria.registrar_toma(...)`). Así, si mañana cambias de base de datos, solo cambias el núcleo.

---

## 2. Orden recomendado para leer

1. `memoria/modelos.py`: **qué datos existen** (Paciente, Familiar, Medicamento…). Es el mapa del proyecto.
2. `memoria/config.py`: ajustes (911, tolerancia de 30 min, cada cuánto se revisa).
3. `memoria/fechas.py`: fechas en español y **`dosis_del_dia`**, el cálculo más importante.
4. `memoria/api.py`: la clase `Memoria`, con todo lo que se puede hacer.
5. `memoria/firebase.py` y `memoria/almacen_demo.py`: cómo se guarda de verdad.
6. `escritorio/paciente.py` (la app más sencilla) y luego `escritorio/cuidador.py`.
7. `movil/paciente/main.py` y `movil/cuidador/main.py`: lo mismo, pero con Flet.

---

## 3. El núcleo (`memoria/`)

### `modelos.py`: la forma de los datos
Los datos viajan como **diccionarios** normales de Python (`{"nombre": "Ana", "edad": 45}`). Las clases `TypedDict`
solo documentan qué campos tiene cada uno, para que el editor te ayude. Todo documento leído trae su `"id"`.

| Dato | Campos clave |
|---|---|
| Paciente | `nombre`, `cuidadores` (lista de cuentas), `roles`, `dispositivoUid`, `ubicacion`, `bateria`, `contactoPrincipal` |
| Familiar | `nombre`, `parentesco`, `edad`, `telefono`, `notas`, `foto` |
| Medicamento | `nombre`, `dosis`, `horarios` (`["08:00", "20:00"]`), `activo` |
| Toma | `medicamentoId`, `fecha`, `hora`, `tomadaEn` |
| Evento (agenda) | `titulo`, `hora`, `repetir` (`diario` / `unaVez`), `fecha`, `icono` |
| Alerta | `ts`, `ubicacion`, `atendida` |

Las **horas** se guardan como texto `"HH:MM"`, los **días** como `"AAAA-MM-DD"` y los **momentos** como milisegundos
desde 1970 (igual que `Date.now()` en JavaScript, para ser compatibles con las apps de Expo).

### `fechas.py`: el tiempo en español
- `fecha_larga()` → *"Lunes 9 de noviembre"* (con listas propias de días y meses, sin depender del idioma de la PC).
- `hora_amigable("14:30")` → *"2:30 de la tarde"*; `hora_hablada()` → *"Son las 2 y 30 de la tarde"* (para la voz).
- **`dosis_del_dia(medicamentos, tomas)`**: recorre cada medicamento y cada horario y decide su estado:

  | Estado | Cuándo |
  |---|---|
  | `pendiente` | Todavía no es la hora |
  | `toca` | Ya es la hora (hasta 30 min después) |
  | `olvidada` | Pasaron más de 30 min sin confirmar |
  | `tomada` | Existe la toma de hoy |

  El ID de una toma es predecible (`2026-11-09_donepezilo_0800`): si alguien confirma dos veces, se escribe el mismo
  documento y no se duplica.

### `api.py`: la clase `Memoria`
Cada app crea **una** al arrancar: `Memoria("paciente")` o `Memoria("cuidador")`. Agrupa todo por temas:

| Tema | Métodos |
|---|---|
| Cuentas | `registrar_cuidador`, `iniciar_sesion`, `recuperar_contrasena`, `cerrar_sesion`, `asegurar_sesion_dispositivo` |
| Pacientes | `mis_pacientes`, `paciente_actual`, `crear_paciente`, `actualizar_paciente`, `puede_editar` |
| Códigos | `crear_codigo`, `unirse_como_cuidador`, `vincular_dispositivo` |
| Ubicación | `reportar_ubicacion`, `recorrido_de_hoy` |
| Pastillas | `medicamentos`, `tomas_de_hoy`, `registrar_toma` |
| Emergencias | `pedir_ayuda`, `alertas`, `alertas_nuevas`, `marcar_alerta_atendida` |
| Familia, agenda, bitácora | `familiares`, `guardar_familiar`, `agenda`, `guardar_evento`, `bitacora`, `agregar_nota`, `borrar` |

Detalles para entender:
- **`paciente_id`** cambia según la app: en la del paciente es el paciente **vinculado** a ese aparato; en la del
  cuidador, el que eligió (puede cuidar a varios).
- **`reportar_ubicacion`** actualiza la última posición, pero **solo agrega un punto al recorrido** si la persona se
  movió más de 25 m o pasaron 10 minutos, para no llenar la base de datos.
- **`alertas_nuevas`** y **`recorrido_de_hoy(despues_de=…)`** traen solo lo nuevo. Así la app del cuidador gasta pocas
  lecturas de Firebase cada vez que revisa.

### `firebase.py`: Firebase sin librerías especiales
Habla con Firebase por su **API web (REST)** usando solo `requests`, por eso funciona igual en PC y celular.

- **`Cuenta`**: crear cuenta, entrar, cuenta **anónima** (para el aparato del paciente, que no escribe contraseña),
  recuperar contraseña. El "token" dura 1 hora y `token()` lo renueva solo.
- **`Firestore`**: `leer_doc`, `leer_coleccion` (con filtros `desde` y `contiene`), `guardar`, `agregar`, `borrar`,
  `agregar_a_lista`.
- Firestore no guarda valores sueltos sino con su tipo: `{"stringValue": "Ana"}`, `{"integerValue": "45"}`.
  `a_valor()` y `de_valor()` traducen entre eso y Python.
- Cada petición lleva el token de la cuenta, así **las reglas de seguridad** (`firestore.rules` del proyecto de Expo)
  deciden qué puede ver o cambiar cada quien.

### `almacen_demo.py`: la misma interfaz, pero en un archivo
Tiene **los mismos métodos** que `Firestore`, pero guarda todo en `~/.memoria/demo.json`. `api.py` elige uno u otro
según `MODO_DEMO`. Esto es un ejemplo de una idea muy útil en programación: **dos clases con la misma interfaz se pueden
intercambiar** sin cambiar el resto del código.

### Otros
- `sesion.py`: lo que la app recuerda entre una vez y otra (la cuenta y el paciente), en `sesion_paciente.json` y
  `sesion_cuidador.json`.
- `qr.py`: el QR de un familiar **solo contiene su ID** (`memoria://paciente/familia/abc123`), no sus datos.
- `fotos.py`: recorta la foto en cuadrado, la reduce a 480 px y la guarda como texto JPEG (base64) dentro del documento.
  Así no hace falta Firebase Storage, que es de pago.
- `semilla_demo.py`: los datos de ejemplo (María en el centro de León, su familia, medicinas y agenda).

---

## 4. Apps de computadora (`escritorio/`, tkinter)

### Cómo están organizadas
Cada app es **una clase** que hereda de `tk.Tk` (la ventana). Las pantallas son **métodos**:

```python
self.mostrar(self.pantalla_pastillas)   # borra lo que había y dibuja esa pantalla
self.volver()                            # regresa a la anterior (hay un historial)
```

### Las consultas no congelan la ventana: `Tareas`
Hablar con Firebase tarda. Si se hace directo, la ventana se "congela". `utilidades.Tareas` lo resuelve:

```python
self.tareas.lanzar(
    lambda: self.memoria.familiares(pid),   # 1. esto corre en otro hilo
    dibujar,                                 # 2. con el resultado, se dibuja la pantalla
)
```

tkinter solo permite tocar la ventana desde el hilo principal, así que el resultado se deja en una **cola** y la
ventana la revisa cada 100 ms. Es un patrón muy usado en programas con interfaz.

### App del paciente (`escritorio/paciente.py`)
- `pantalla_inicio`: reloj que se actualiza cada 15 s (`after`), 4 botones grandes y el **botón de emergencia**.
- `boton_sos`: un `Canvas` que se va llenando mientras mantienes presionado; si sueltas antes de 2.5 s, se cancela.
- `revisar_recordatorios`: cada 30 s revisa si toca una pastilla o actividad y abre `aviso_grande` (ventana encima de
  todo, con sonido y voz). Medicinas y agenda se leen cada 5 min y las tomas cada vez, para gastar pocas lecturas.
- `Voz` (en `utilidades.py`): usa las voces de Windows con `pyttsx3`, en un hilo aparte para no trabar la ventana.

### App del cuidador (`escritorio/cuidador.py`)
- `arrancar` decide: sin sesión → `pantalla_login`; sin paciente → `pantalla_bienvenida`; si no → `pantalla_principal`.
- La principal es un `ttk.Notebook` con 7 pestañas. Cada una tiene `crear_…` (arma los controles una vez) y
  `mostrar_…` (llena los datos).
- **Dos ritmos de lectura:**
  - `recargar_todo()` lee todo al inicio, después de cada cambio y cada 5 minutos.
  - `ciclo()` corre cada 10 s y lee solo el paciente, las alertas nuevas y los puntos nuevos del recorrido.
- `mostrar_alertas` + `aviso_emergencia`: franja roja arriba y ventana roja con sonido y voz cuando llega una alerta nueva.
- El **mapa** es `tkintermapview` (OpenStreetMap): un marcador y una línea (`set_path`) con el recorrido.
- Los formularios usan `StringVar`; al elegir una fila de la tabla se llenan, y `guardar_…` valida y llama a `Memoria`.
- Si tu rol es *vecino*, `guardar()` no deja cambiar nada (y las reglas de Firebase tampoco lo permitirían).

---

## 5. Apps de celular (`movil/`, Flet)

Flet dibuja interfaces de Flutter desde Python. Diferencias con tkinter:

| tkinter | Flet |
|---|---|
| Métodos que dibujan en un `Frame` | Funciones que devuelven un `ft.View` (una pantalla) |
| `self.mostrar(pantalla)` | **Rutas**: `page.navigate("/familia/ana")` |
| `Tareas` con hilos y cola | `async`/`await` y `en_hilo(...)` (`asyncio.to_thread`) |
| `after(30000, …)` | Bucles `async` con `await asyncio.sleep(30)` lanzados con `page.run_task` |

### Navegación por rutas
`mostrar_ruta()` mira `page.route` y arma la **pila de pantallas**: por ejemplo, para `/familia/ana` apila
*inicio → mi familia → ficha de Ana*. Así el botón "atrás" del celular funciona solo.

### App del paciente (`movil/paciente/main.py`)
- `rastrear()`: pide permiso de GPS con `flet_geolocator` y cada 2 minutos manda posición y batería.
- `recordatorios()`: igual que en la computadora, pero el aviso es un `AlertDialog` con vibración.
- El SOS usa `on_long_press` (mantener presionado); un toque solo muestra un aviso.

### App del cuidador (`movil/cuidador/main.py`)
- `vista_principal()` tiene una `NavigationBar` con 6 pestañas; cada pestaña es una función `pestana_…`.
- Formularios en rutas propias: `/familiar/<id>`, `/medicamento/<id>`, `/evento/<id>` (con `id = nuevo` para crear).
- El mapa es `flet_map` con OpenStreetMap: no necesita clave de Google.
- `vigilar()`: cada 10 s revisa alertas nuevas; si hay una, vibra y abre un aviso.

`movil/comun.py` tiene lo compartido: `en_hilo`, `avatar` (foto o iniciales) y `aviso` (mensaje abajo).

---

## 6. Flujos principales

### Vincular el aparato del paciente
1. El cuidador genera un código (`crear_codigo(..., "dispositivo")`): se guarda en `vinculos/ABC234` y vence en 24 h.
2. En la app del paciente se escribe el código: `vincular_dispositivo` crea una **cuenta anónima**, lee el código y escribe
   `dispositivoUid` en el paciente. Las reglas de Firebase revisan que el código exista, sea de ese paciente y no haya vencido.
3. El ID del paciente queda guardado en `sesion_paciente.json`.

### Emergencia
1. El paciente mantiene presionado el SOS → `pantalla_ayuda` / `vista_ayuda` → `pedir_ayuda`.
2. Se guarda la alerta (con la ubicación) y se manda **push** a los cuidadores que tengan la app de Expo.
3. Los cuidadores con la app de Python la ven en su siguiente revisión (máximo 10 s) con ventana/vibración.
4. Alguien toca "Ya está atendida" → `marcar_alerta_atendida`.

### Pastillas
Cuidador crea el medicamento → el paciente lo ve en **Mis pastillas** → a la hora aparece el recordatorio → "Ya me la
tomé" (`registrar_toma`) → el cuidador ve el estado en **Inicio** y **Medicinas**.

---

## 7. Ejercicios para seguir aprendiendo

1. **Fácil:** cambia los colores de la app del paciente (diccionario `C` al inicio de cada archivo).
2. **Fácil:** agrega un ícono a la agenda (`ICONOS_EVENTO` en `memoria/modelos.py`).
3. **Medio:** pide un PIN antes de abrir los ajustes del paciente.
4. **Medio:** zonas seguras. Guarda `zonaSegura = {lat, lng, radio}` en el paciente y, en `reportar_ubicacion`, usa
   `distancia_metros()` (`memoria/geo.py`) para crear una alerta si sale de la zona. Dibuja un círculo en el mapa.
5. **Reto:** escanear QR en la computadora con la cámara web (librerías `opencv-python` y `pyzbar`), usando
   `qr.leer_qr()` para abrir la ficha del familiar.

Antes de cada cambio grande, guarda una versión con git (`git add -A` y `git commit -m "..."`).
