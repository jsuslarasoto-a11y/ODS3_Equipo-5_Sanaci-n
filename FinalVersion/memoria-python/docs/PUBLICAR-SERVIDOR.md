# Publicar el servidor de Memoria (la base de datos en Python)

Las cuatro apps guardan todo en el **servidor de Memoria** (carpeta `servidor/`): un programa en Python (Flask) con una
base de datos SQLite. Para que el celular del paciente y el del cuidador se encuentren desde cualquier red, el servidor
tiene que estar **en internet**. Esta guía lo publica gratis en **PythonAnywhere** y conecta Gmail para recuperar
contraseñas.

> Los pasos con cuentas (Gmail y PythonAnywhere) los haces tú: son tus cuentas y tus contraseñas.

---

## 1. Probarlo primero en tu computadora

1. Abre una terminal en la carpeta `memoria-python` y enciende el servidor (deja esa terminal abierta):

   ```bash
   .venv\Scripts\python.exe -m servidor
   ```

2. `config.json` ya apunta a `http://127.0.0.1:8000`, así que las apps de computadora se conectan solas:

   ```bash
   .venv\Scripts\python.exe -m escritorio.cuidador
   ```

3. Crea tu cuenta, registra al paciente y vincula la app del paciente con el código.

Mientras Gmail no esté configurado, el código para recuperar una contraseña **aparece en la terminal del servidor**
(`[Correo sin configurar] Código para …`). La base de datos queda en `servidor/memoria.db`.

---

## 2. Gmail para recuperar contraseñas

Conviene usar una cuenta de Gmail **solo para el proyecto**, no la personal.

1. Entra a <https://myaccount.google.com> con esa cuenta → **Seguridad** → activa la **Verificación en dos pasos**.
2. Entra a <https://myaccount.google.com/apppasswords>, escribe `Memoria` como nombre y toca **Crear**.
   Google muestra una **contraseña de aplicación de 16 letras**: cópiala (solo se muestra una vez).
3. En la carpeta `servidor`, copia `config_servidor.ejemplo.json` con el nombre `config_servidor.json` y llena:

   ```json
   {
     "base_de_datos": "memoria.db",
     "gmail": {
       "usuario": "tuproyecto@gmail.com",
       "contrasena_app": "abcd efgh ijkl mnop"
     }
   }
   ```

`config_servidor.json` no se sube a git (está en `.gitignore`) porque tiene esa contraseña.

---

## 3. Publicarlo en PythonAnywhere (gratis)

1. Crea una cuenta **Beginner** (gratuita) en <https://www.pythonanywhere.com>. Tu servidor quedará en
   `https://TU_USUARIO.pythonanywhere.com`.
2. **Sube la carpeta del servidor.** Solo hace falta `servidor/` (con tu `config_servidor.json`), no las apps:
   - En tu computadora, haz clic derecho en la carpeta `servidor` → **Comprimir en archivo ZIP** → `servidor.zip`.
   - En PythonAnywhere, pestaña **Files**: crea la carpeta `memoria-python` y sube ahí `servidor.zip`.
   - Pestaña **Consoles** → **Bash**, y escribe:

     ```bash
     cd ~/memoria-python && unzip servidor.zip && ls servidor
     ```

3. **Instala Flask** en la misma consola (cambia `3.12` por la versión de Python que elijas en el paso 4; tiene que ser
   3.10 o más nueva):

   ```bash
   pip3.12 install --user flask
   ```

4. Pestaña **Web** → **Add a new web app** → **Manual configuration** → elige la misma versión de Python.
5. En esa misma página, abre el enlace del **WSGI configuration file**, borra todo lo que trae y deja solo esto
   (cambia `TU_USUARIO`):

   ```python
   import sys
   sys.path.insert(0, "/home/TU_USUARIO/memoria-python")
   from servidor.wsgi import application
   ```

   Guarda y toca el botón verde **Reload**.
6. Abre `https://TU_USUARIO.pythonanywhere.com/api/estado`. Si ves `{"ok": true, "servicio": "memoria"}`, ya está.
   Si algo falla, el detalle aparece en el **Error log** de la pestaña Web.

**Importante: renovar.** En las cuentas gratuitas, la web app se apaga si no se renueva: en la pestaña **Web** hay un
botón para extenderla (PythonAnywhere también avisa por correo antes de que venza). Revisa en tu cuenta cada cuánto
pide renovarla.

**Respaldos.** Todos los datos están en `memoria-python/servidor/memoria.db`. Descárgalo de vez en cuando desde la
pestaña **Files**.

---

## 4. Conectar las apps al servidor publicado

1. En `config.json` (raíz de `memoria-python`) cambia la dirección:

   ```json
   "servidor": { "url": "https://TU_USUARIO.pythonanywhere.com" }
   ```

2. Vuelve a compilar las apps de celular para que lleven la dirección nueva:

   ```bash
   .venv\Scripts\python.exe movil\construir.py paciente apk
   ```

   ```bash
   .venv\Scripts\python.exe movil\construir.py cuidador apk
   ```

3. Llena también el **responsable** y el **correo** del aviso de privacidad en `config.json` (`"privacidad"`).

---

## Preguntas frecuentes

- **¿Y los datos que tenía en Firebase?** La base de datos en Python empieza vacía: hay que crear las cuentas otra vez.
  Las apps de Expo siguen con Firebase, separadas.
- **¿Puedo seguir probando sin internet?** Sí: sin dirección en `config.json` (o con la variable `MEMORIA_DEMO=1`) las
  apps usan el modo demostración, con datos de ejemplo en tu computadora.
- **¿Cómo pruebo que las reglas de seguridad funcionan?** `.venv\Scripts\python.exe -m pruebas.prueba_servidor` arranca
  un servidor temporal y prueba lo que cada quien puede y no puede hacer.
