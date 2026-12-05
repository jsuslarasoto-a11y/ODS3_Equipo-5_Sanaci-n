# Memoria en Python

Las dos apps para el cuidado de personas con Alzheimer, hechas completamente en **Python**, con su propia base de
datos también en Python:

| App | Para quién | Computadora (tkinter) | Celular (Flet) |
|---|---|---|---|
| **Memoria** | La persona con Alzheimer | `escritorio/paciente.py` | `movil/paciente/main.py` |
| **Memoria Cuidador** | Familiares, médicos y vecinos | `escritorio/cuidador.py` | `movil/cuidador/main.py` |

Las cuatro usan el mismo núcleo (`memoria/`) y guardan todo en el **servidor de Memoria** (`servidor/`: Flask +
SQLite). Así se ven entre sí: por ejemplo, el cuidador en la computadora y el paciente en el celular.

Para entender cómo está hecho, lee [docs/GUIA-DEL-CODIGO.md](docs/GUIA-DEL-CODIGO.md). Para publicar el servidor en
internet, [docs/PUBLICAR-SERVIDOR.md](docs/PUBLICAR-SERVIDOR.md).

---

## 1. Instalar (una sola vez)

Abre una terminal **dentro de la carpeta `memoria-python`**:

```bash
python -m venv .venv
```

```bash
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

> El entorno `.venv` guarda las librerías solo para este proyecto. Si tu PowerShell no deja activar entornos, usa
> siempre `.venv\Scripts\python.exe` como en los comandos de abajo.

## 2. Encender el servidor (la base de datos)

```bash
.venv\Scripts\python.exe -m servidor
```

Deja esa terminal abierta. `config.json` apunta a `http://127.0.0.1:8000`, el servidor de tu computadora. Para que los
celulares lo usen desde cualquier red, publícalo en internet: [docs/PUBLICAR-SERVIDOR.md](docs/PUBLICAR-SERVIDOR.md).

## 3. Abrir las apps de computadora

```bash
.venv\Scripts\python.exe -m escritorio.paciente
```

```bash
.venv\Scripts\python.exe -m escritorio.cuidador
```

## 4. Abrir las apps de celular

**En la computadora** (para probarlas):

```bash
.venv\Scripts\flet.exe run movil/paciente/main.py
```

```bash
.venv\Scripts\flet.exe run movil/cuidador/main.py
```

**Compilar el APK** (se instala en Android sin nada más):

```bash
.venv\Scripts\python.exe movil\construir.py paciente apk
```

La primera vez Flet descarga Flutter, el Android SDK y Java (varios GB) y Windows necesita el **Modo de desarrollador**
activado. El APK lleva dentro la dirección del servidor de `config.json`: vuelve a compilarlo si la cambias.

## 5. Modo demostración

Sin dirección de servidor en `config.json` (o con la variable `MEMORIA_DEMO=1`) las apps funcionan en **modo
demostración**: datos de ejemplo (María, Ana, sus medicinas…) guardados en la carpeta `~/.memoria`, sin internet. Las dos
apps de computadora leen el mismo archivo, así que lo que haces en una aparece en la otra: ideal para presentar. Para
empezar de cero, borra `~/.memoria/demo.json`.

```bash
$env:MEMORIA_DEMO = "1"; .venv\Scripts\python.exe -m escritorio.cuidador
```

## 6. Pruebas

```bash
.venv\Scripts\python.exe -m pruebas.prueba_nucleo
```

```bash
.venv\Scripts\python.exe -m pruebas.prueba_servidor
```

La primera prueba el núcleo en modo demostración; la segunda arranca un servidor temporal, crea cuentas de prueba y
revisa las reglas de seguridad (qué puede y qué no puede hacer cada quien).

## 7. Qué tiene cada app

**Paciente** (letra y botones enormes):
- Fecha y hora siempre visibles. En la computadora se leen en voz alta al tocarlas.
- **Mi familia**: fotos; al tocar una, su ficha (“Se llama Ana. Es tu hija…”).
- **Mis pastillas**: dosis de hoy con la **foto de cada pastilla** y el botón “Ya me la tomé”.
- **Mi día**: la agenda de hoy; cuando llega la hora de algo (comer, cenar…) aparece **“Ya lo hice”** para marcarlo.
  Desmarcar solo lo puede hacer la familia, para evitar errores como una doble dosis.
- **¿Dónde estoy?**: la dirección y la foto de su casa; en el celular, qué tan lejos está de ella y cómo llegar.
- **Necesito ayuda**: se mantiene presionado. Manda la alerta con su ubicación y, en el celular, **abre la llamada** a su
  contacto principal; también puede mandarle su ubicación por **WhatsApp**.
- **Recordatorios** en grande a la hora de cada pastilla y actividad, con el botón para marcarlas.
- **Ubicación** (celular): cada 2 minutos. Si la batería baja a **15%** o a **5% (por apagarse)**, la manda en ese
  momento y se avisa a la familia.
- **Aviso de privacidad** en palabras sencillas (Ajustes). Los ajustes se abren manteniendo presionada la fecha.

**Cuidador**:
- **Inicio** con alertas (emergencia, salió de su zona segura, batería baja), aviso si su celular lleva más de 30 minutos
  **sin mandar ubicación**, medicinas y agenda de hoy con su estado.
- **Mapa** con su posición, el recorrido del día y su **zona segura**; “Cómo llegar” con Google Maps.
- **Zona segura y domicilio**: marcas su casa en el mapa y un radio; si sale, te avisa.
- **Agenda** y **Medicinas**: agregar, editar y borrar, y **marcar o desmarcar** lo que ya se hizo hoy (se ve quién lo
  marcó y a qué hora).
- **Familia** con foto y QR; **tarjeta de identificación** con QR para su cartera o pulsera (“Si me encuentras, llama
  a…”, se lee con cualquier celular).
- **Equipo**: invitar con un rol (familiar, médico, vecino), **quitar a alguien del equipo**, **dejar de cuidar** a una
  persona y vincular o **desvincular** su celular. El paciente nunca se queda sin al menos un familiar.
- **Bitácora** compartida y **reporte semanal en PDF para el médico** (computadora).
- **Aviso de privacidad**: hay que aceptarlo al crear la cuenta; quien registra a una persona confirma su consentimiento.
- **Recuperar contraseña**: llega un código de 6 números al correo (Gmail del servidor).

## 8. Límites honestos

| Función | Estado |
|---|---|
| Ubicación con la app del celular cerrada | ✘ Solo con la app abierta (por eso conviene “Fijar pantalla”) |
| Avisos con la app del cuidador cerrada | ✘ El cuidador ve las alertas con su app abierta (las revisa cada 10 s) |
| Escanear QR con la cámara | ✘ Los QR se generan e imprimen, pero la app no los escanea |
| Leer en voz alta | ✔ En computadora · ✘ En celular |
| Reporte semanal en PDF | ✔ En computadora · ✘ En celular |

## 9. Estructura

```
memoria-python/
├─ servidor/         La base de datos en Python: Flask + SQLite, cuentas, reglas de seguridad y correos
├─ memoria/          Núcleo sin interfaz: datos, fechas, avisos, QR, fotos, privacidad, reporte y conexión al servidor
├─ escritorio/       Apps de computadora (tkinter)
├─ movil/            Apps de celular (Flet) y construir.py para compilarlas
├─ pruebas/          Pruebas del núcleo y del servidor
├─ docs/             Guías, el PDF que explica el código y la bitácora
├─ config.json       Dirección del servidor y datos del aviso de privacidad (no se sube a git)
└─ requirements.txt  Librerías
```

El aviso de privacidad (`memoria/privacidad.py`) es una base para un proyecto escolar: antes de usar la app con
personas reales, que lo revise un profesor o un abogado.
