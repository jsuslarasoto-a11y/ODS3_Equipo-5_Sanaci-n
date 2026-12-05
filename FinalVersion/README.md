# Versiones de Memoria hechas con IA

Esta carpeta contiene las versiones de la app **Memoria** (Proyecto Sanación) que Roel Pimentel
desarrolló con ayuda de IA (Claude, de Anthropic) del 3 al 11 de noviembre de 2026.
Se incluyen como el "extra" del uso de IA: muestran cómo podría crecer la aplicación del equipo
hasta un producto real para celular.

Son dos apps que comparten la misma base de datos en tiempo real (Firebase):

| App | Para quién | Qué hace |
|---|---|---|
| **Memoria** | La persona con Alzheimer | Fecha y hora habladas, Mi familia (fotos y QR), Mis pastillas, Mi día, llamar y botón de emergencia. Comparte ubicación y batería. |
| **Memoria Cuidador** | Familiares, médicos y vecinos | Mapa y recorrido del día, alertas de emergencia, agenda, medicinas, familia con QR para imprimir y equipo de cuidado con roles. |

## Contenido

| Carpeta / archivo | Qué es |
|---|---|
| `Bitacora-proyecto-Memoria.pdf` | Bitácora día por día del desarrollo (3 al 11 de noviembre). |
| `memoria-app-expo/` | Versión para celular con Expo + React Native (TypeScript) y Firebase. 78 archivos, 6,045 líneas. Guía en `docs/GUIA-DEL-CODIGO.md`. |
| `memoria-python/` | El mismo programa rehecho en Python 3.12: escritorio (tkinter), celular (Flet) y servidor. Guía en `docs/GUIA-DEL-CODIGO.md` y PDF explicativo en `docs/Explicacion-del-codigo-Memoria.pdf`. |

La documentación general de la aplicación de IA está en `docs/Documentación de aplicación de IA.pdf`.

## Cómo probarlas

**Expo** (necesita Node.js; en PowerShell usar `npm.cmd`):

```bash
cd memoria-app-expo
npm install
npm run paciente     # app del paciente (escanear el QR con Expo Go)
npm run cuidador     # app del cuidador
```

Sin el archivo `.env` con las claves de Firebase, las apps arrancan en modo demostración con datos de ejemplo.

**Python**: seguir el `README.md` de `memoria-python`.

## Cómo se usó la IA

Roel definía qué debía hacer cada app, probaba en computadora y celular, y reportaba los errores;
Claude escribía y corregía el código, diagnosticaba fallas (por ejemplo, la APK que se cerraba
por falta de `expo-font`), redactaba las reglas de seguridad de Firebase y generaba la documentación.

## Pendientes

- Probar las APK en un celular real.
- APK del cuidador en Expo: falta `google-services.json` de Firebase.
- iPhone: requiere cuenta de Apple Developer.
- Python en celular: la ubicación solo se envía con la app abierta, falta escanear QR y voz.

Las claves de Firebase (`.env`) no se incluyen en el repositorio por seguridad.
