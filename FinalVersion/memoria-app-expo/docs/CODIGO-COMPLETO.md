# Código completo de Memoria

Todo el código fuente de las dos apps en un solo documento: **78 archivos, 6045 líneas**.
Para entender la lógica, lee primero `docs/GUIA-DEL-CODIGO.md`.

> Este archivo se genera a partir del proyecto. Los archivos originales están en la carpeta `memoria-app`:
> modifica esos, no este documento.

## Índice

**1. Configuración del proyecto**

- [`package.json`](#package-json) (58 líneas)
- [`app.config.ts`](#app-config-ts) (99 líneas)
- [`index.ts`](#index-ts) (4 líneas)
- [`metro.config.js`](#metro-config-js) (14 líneas)
- [`eas.json`](#eas-json) (20 líneas)
- [`tsconfig.json`](#tsconfig-json) (15 líneas)
- [`.env.example`](#env-example) (14 líneas)
- [`firestore.rules`](#firestore-rules) (145 líneas)
- [`firebase.json`](#firebase-json) (5 líneas)

**2. Código compartido por las dos apps**

- [`src/config.ts`](#src-config-ts) (30 líneas)
- [`src/tipos.ts`](#src-tipos-ts) (130 líneas)
- [`src/tema.ts`](#src-tema-ts) (49 líneas)
- [`src/datos/almacen.ts`](#src-datos-almacen-ts) (26 líneas)
- [`src/datos/api.ts`](#src-datos-api-ts) (273 líneas)
- [`src/datos/backend-demo.ts`](#src-datos-backend-demo-ts) (79 líneas)
- [`src/datos/backend-firebase.ts`](#src-datos-backend-firebase-ts) (87 líneas)
- [`src/datos/backend.ts`](#src-datos-backend-ts) (36 líneas)
- [`src/datos/firebase.ts`](#src-datos-firebase-ts) (38 líneas)
- [`src/datos/hooks.ts`](#src-datos-hooks-ts) (50 líneas)
- [`src/datos/semilla-demo.ts`](#src-datos-semilla-demo-ts) (138 líneas)
- [`src/datos/sesion-cuidador.tsx`](#src-datos-sesion-cuidador-tsx) (131 líneas)
- [`src/datos/sesion-paciente.tsx`](#src-datos-sesion-paciente-tsx) (138 líneas)
- [`src/servicios/emergencia.ts`](#src-servicios-emergencia-ts) (24 líneas)
- [`src/servicios/fotos.ts`](#src-servicios-fotos-ts) (32 líneas)
- [`src/servicios/llamadas.ts`](#src-servicios-llamadas-ts) (20 líneas)
- [`src/servicios/notificaciones.ts`](#src-servicios-notificaciones-ts) (225 líneas)
- [`src/servicios/tareas.ts`](#src-servicios-tareas-ts) (21 líneas)
- [`src/servicios/ubicacion.ts`](#src-servicios-ubicacion-ts) (107 líneas)
- [`src/servicios/voz.ts`](#src-servicios-voz-ts) (13 líneas)
- [`src/utilidades/fechas.ts`](#src-utilidades-fechas-ts) (144 líneas)
- [`src/utilidades/geo.ts`](#src-utilidades-geo-ts) (23 líneas)
- [`src/utilidades/qr.ts`](#src-utilidades-qr-ts) (43 líneas)
- [`src/componentes/Avatar.tsx`](#src-componentes-avatar-tsx) (40 líneas)
- [`src/componentes/BannerDemo.tsx`](#src-componentes-bannerdemo-tsx) (33 líneas)
- [`src/componentes/Cargando.tsx`](#src-componentes-cargando-tsx) (13 líneas)
- [`src/componentes/CodigoQR.tsx`](#src-componentes-codigoqr-tsx) (22 líneas)
- [`src/componentes/EscanerQR.tsx`](#src-componentes-escanerqr-tsx) (77 líneas)
- [`src/componentes/MapaPaciente.tsx`](#src-componentes-mapapaciente-tsx) (87 líneas)
- [`src/componentes/MapaPaciente.web.tsx`](#src-componentes-mapapaciente-web-tsx) (22 líneas)
- [`src/app/_layout.tsx`](#src-app-layout-tsx) (24 líneas)
- [`src/app/index.tsx`](#src-app-index-tsx) (7 líneas)

**3. App del paciente: "Memoria"**

- [`src/app/paciente/ajustes.tsx`](#src-app-paciente-ajustes-tsx) (79 líneas)
- [`src/app/paciente/ayuda.tsx`](#src-app-paciente-ayuda-tsx) (94 líneas)
- [`src/app/paciente/escanear.tsx`](#src-app-paciente-escanear-tsx) (31 líneas)
- [`src/app/paciente/familia/index.tsx`](#src-app-paciente-familia-index-tsx) (71 líneas)
- [`src/app/paciente/familia/[id].tsx`](#src-app-paciente-familia-id-tsx) (100 líneas)
- [`src/app/paciente/index.tsx`](#src-app-paciente-index-tsx) (106 líneas)
- [`src/app/paciente/mi-dia.tsx`](#src-app-paciente-mi-dia-tsx) (85 líneas)
- [`src/app/paciente/pastillas.tsx`](#src-app-paciente-pastillas-tsx) (126 líneas)
- [`src/app/paciente/vincular.tsx`](#src-app-paciente-vincular-tsx) (89 líneas)
- [`src/app/paciente/_layout.tsx`](#src-app-paciente-layout-tsx) (45 líneas)
- [`src/componentes/paciente/Botones.tsx`](#src-componentes-paciente-botones-tsx) (127 líneas)
- [`src/componentes/paciente/BotonSOS.tsx`](#src-componentes-paciente-botonsos-tsx) (87 líneas)
- [`src/componentes/paciente/EncabezadoFecha.tsx`](#src-componentes-paciente-encabezadofecha-tsx) (64 líneas)
- [`src/componentes/paciente/Pantalla.tsx`](#src-componentes-paciente-pantalla-tsx) (93 líneas)

**4. App del cuidador: "Memoria Cuidador"**

- [`src/app/cuidador/(tabs)/agenda.tsx`](#src-app-cuidador-tabs-agenda-tsx) (67 líneas)
- [`src/app/cuidador/(tabs)/familia.tsx`](#src-app-cuidador-tabs-familia-tsx) (56 líneas)
- [`src/app/cuidador/(tabs)/index.tsx`](#src-app-cuidador-tabs-index-tsx) (208 líneas)
- [`src/app/cuidador/(tabs)/mapa.tsx`](#src-app-cuidador-tabs-mapa-tsx) (87 líneas)
- [`src/app/cuidador/(tabs)/mas.tsx`](#src-app-cuidador-tabs-mas-tsx) (115 líneas)
- [`src/app/cuidador/(tabs)/medicinas.tsx`](#src-app-cuidador-tabs-medicinas-tsx) (94 líneas)
- [`src/app/cuidador/(tabs)/_layout.tsx`](#src-app-cuidador-tabs-layout-tsx) (36 líneas)
- [`src/app/cuidador/bienvenida.tsx`](#src-app-cuidador-bienvenida-tsx) (106 líneas)
- [`src/app/cuidador/bitacora.tsx`](#src-app-cuidador-bitacora-tsx) (67 líneas)
- [`src/app/cuidador/evento/[id].tsx`](#src-app-cuidador-evento-id-tsx) (135 líneas)
- [`src/app/cuidador/familiar/[id].tsx`](#src-app-cuidador-familiar-id-tsx) (152 líneas)
- [`src/app/cuidador/familiar-qr/[id].tsx`](#src-app-cuidador-familiar-qr-id-tsx) (124 líneas)
- [`src/app/cuidador/invitar.tsx`](#src-app-cuidador-invitar-tsx) (81 líneas)
- [`src/app/cuidador/login.tsx`](#src-app-cuidador-login-tsx) (159 líneas)
- [`src/app/cuidador/medicamento/[id].tsx`](#src-app-cuidador-medicamento-id-tsx) (169 líneas)
- [`src/app/cuidador/paciente-datos.tsx`](#src-app-cuidador-paciente-datos-tsx) (85 líneas)
- [`src/app/cuidador/vincular-celular.tsx`](#src-app-cuidador-vincular-celular-tsx) (79 líneas)
- [`src/app/cuidador/_layout.tsx`](#src-app-cuidador-layout-tsx) (61 líneas)
- [`src/componentes/cuidador/confirmar.ts`](#src-componentes-cuidador-confirmar-ts) (12 líneas)
- [`src/componentes/cuidador/EstadoDosis.tsx`](#src-componentes-cuidador-estadodosis-tsx) (34 líneas)
- [`src/componentes/cuidador/SelectorFoto.tsx`](#src-componentes-cuidador-selectorfoto-tsx) (39 líneas)
- [`src/componentes/cuidador/ui.tsx`](#src-componentes-cuidador-ui-tsx) (271 líneas)
- [`src/componentes/cuidador/VigilanteAlertas.tsx`](#src-componentes-cuidador-vigilantealertas-tsx) (55 líneas)

---

## 1. Configuración del proyecto

Cómo se arma cada app (APP_VARIANT), dependencias, compilación y reglas de seguridad.

### package.json

````json
{
  "name": "memoria-app",
  "version": "1.0.0",
  "main": "index.ts",
  "dependencies": {
    "@expo/metro-runtime": "~58.0.16",
    "@expo/vector-icons": "^15.0.2",
    "@react-native-async-storage/async-storage": "2.2.0",
    "expo": "~58.0.23",
    "expo-battery": "~58.0.3",
    "expo-camera": "~58.0.14",
    "expo-constants": "~58.0.14",
    "expo-device": "~58.0.5",
    "expo-font": "~58.0.11",
    "expo-haptics": "~58.0.7",
    "expo-image-manipulator": "~58.0.16",
    "expo-image-picker": "~58.0.10",
    "expo-linking": "~58.0.16",
    "expo-location": "~58.0.20",
    "expo-notifications": "~58.1.8",
    "expo-print": "~58.0.8",
    "expo-router": "~58.0.30",
    "expo-sharing": "~58.0.22",
    "expo-speech": "~58.0.3",
    "expo-status-bar": "~58.0.4",
    "expo-task-manager": "~58.0.13",
    "firebase": "^13.2.0",
    "qrcode": "^1.5.4",
    "react": "19.3.0",
    "react-dom": "19.3.0",
    "react-native": "0.88.1",
    "react-native-maps": "1.29.11",
    "react-native-safe-area-context": "~5.11.1",
    "react-native-screens": "~4.30.1",
    "react-native-svg": "15.16.0",
    "react-native-web": "^0.21.4"
  },
  "devDependencies": {
    "@expo/ngrok": "^4.1.3",
    "@types/qrcode": "^1.5.6",
    "@types/react": "~19.3.0",
    "cross-env": "^10.1.0",
    "eslint": "^9.0.0",
    "eslint-config-expo": "~58.0.4",
    "typescript": "~6.0.3"
  },
  "scripts": {
    "paciente": "cross-env APP_VARIANT=paciente expo start",
    "cuidador": "cross-env APP_VARIANT=cuidador expo start --port 8082",
    "paciente:web": "cross-env APP_VARIANT=paciente expo start --web",
    "cuidador:web": "cross-env APP_VARIANT=cuidador expo start --web --port 8082",
    "typecheck": "tsc --noEmit",
    "lint": "expo lint",
    "paciente:tunel": "cross-env APP_VARIANT=paciente expo start --tunnel ngrok",
    "cuidador:tunel": "cross-env APP_VARIANT=cuidador expo start --tunnel ngrok --port 8082"
  },
  "private": true
}
````

### app.config.ts

````ts
import { existsSync } from 'fs';

import type { ConfigContext, ExpoConfig } from 'expo/config';

// Un mismo proyecto genera dos apps independientes. APP_VARIANT elige cuál:
//   paciente (por defecto) → "Memoria", para la persona con Alzheimer
//   cuidador               → "Memoria Cuidador", para familiares, médicos y vecinos
const variante = process.env.APP_VARIANT === 'cuidador' ? 'cuidador' : 'paciente';
const esPaciente = variante === 'paciente';

// Solo hace falta para compilar la app (EAS build); Expo Go trae su propia clave.
const googleMapsApiKey = process.env.GOOGLE_MAPS_API_KEY;

// Cada app es un proyecto distinto en expo.dev (cuenta lycks). Los IDs no son secretos y van
// aquí directo porque EAS no lee el .env al buscar el proyecto.
const PROYECTOS_EAS = {
  paciente: '564191df-69b5-477c-95d2-ea8f34e60133',
  cuidador: 'd8018e0a-0911-4cbf-ba30-7cbc0cd5e4df',
};

// Solo la app del cuidador recibe avisos push (las emergencias); en Android eso pasa por
// Firebase Cloud Messaging, que lee este archivo descargado de la consola de Firebase.
const archivoFirebaseAndroid = './google-services.json';
const usaPushAndroid = !esPaciente && existsSync(archivoFirebaseAndroid);

export default ({ config }: ConfigContext): ExpoConfig => ({
  ...config,
  name: esPaciente ? 'Memoria' : 'Memoria Cuidador',
  // Un slug por app: así en Expo Go cada una guarda su propia sesión y datos aunque
  // estén en el mismo celular, y en EAS cada una es un proyecto aparte.
  slug: esPaciente ? 'memoria-paciente' : 'memoria-cuidador',
  owner: 'lycks',
  version: '1.0.0',
  orientation: 'portrait',
  icon: './assets/icon.png',
  userInterfaceStyle: 'light',
  scheme: esPaciente ? 'memoria' : 'memoria-cuidador',
  ios: {
    supportsTablet: false,
    bundleIdentifier: `com.memoria.${variante}`,
    // La app solo usa el cifrado estándar del sistema (HTTPS): evita el trámite de exportación.
    config: { usesNonExemptEncryption: false },
  },
  android: {
    package: `com.memoria.${variante}`,
    ...(usaPushAndroid ? { googleServicesFile: archivoFirebaseAndroid } : {}),
    adaptiveIcon: {
      backgroundColor: esPaciente ? '#FFF1DC' : '#E6F0FE',
      foregroundImage: './assets/android-icon-foreground.png',
      backgroundImage: './assets/android-icon-background.png',
      monochromeImage: './assets/android-icon-monochrome.png',
    },
    // Las alarmas exactas hacen que el recordatorio de pastillas suene a la hora justa.
    permissions: esPaciente ? ['SCHEDULE_EXACT_ALARM'] : [],
    predictiveBackGestureEnabled: false,
  },
  web: {
    favicon: './assets/favicon.png',
    bundler: 'metro',
  },
  plugins: [
    'expo-router',
    'expo-sharing',
    [
      'expo-location',
      {
        locationWhenInUsePermission: 'Memoria usa tu ubicación para que tu familia sepa dónde estás.',
        locationAlwaysAndWhenInUsePermission:
          'Memoria comparte tu ubicación con tu familia, incluso con la app cerrada, para cuidarte si te pierdes.',
        isAndroidBackgroundLocationEnabled: esPaciente,
        isIosBackgroundLocationEnabled: esPaciente,
      },
    ],
    ['expo-notifications', { color: '#C62828' }],
    [
      'expo-camera',
      {
        cameraPermission: 'La cámara se usa para leer los códigos QR de tu familia.',
        recordAudioAndroid: false,
      },
    ],
    [
      'expo-image-picker',
      {
        photosPermission: 'Las fotos se usan para que la persona reconozca a su familia.',
        cameraPermission: 'La cámara se usa para tomar fotos de la familia y de los medicamentos.',
        microphonePermission: false,
      },
    ],
    ...(googleMapsApiKey
      ? [['react-native-maps', { androidGoogleMapsApiKey: googleMapsApiKey }] as [string, object]]
      : []),
  ],
  extra: {
    variante,
    mapaGoogleAndroid: !!googleMapsApiKey,
    eas: { projectId: PROYECTOS_EAS[variante] },
  },
});
````

### index.ts

````ts
// La tarea de ubicación en segundo plano debe registrarse antes que todo lo demás,
// porque Android puede despertar la app solo para ejecutarla.
import './src/servicios/tareas';
import 'expo-router/entry';
````

### metro.config.js

````js
const path = require('path');
const { getDefaultConfig } = require('expo/metro-config');
const { FileStore } = require('metro-cache');

const config = getDefaultConfig(__dirname);

// Las dos apps comparten código, pero no la caché de Metro: si no, al correr ambas a la vez
// la configuración de una variante (por ejemplo extra.variante) se cuela en la otra.
const variante = process.env.APP_VARIANT === 'cuidador' ? 'cuidador' : 'paciente';
config.cacheStores = [
  new FileStore({ root: path.join(__dirname, 'node_modules', '.cache', 'metro', variante) }),
];

module.exports = config;
````

### eas.json

````json
{
  "cli": {
    "version": ">= 16.0.0",
    "appVersionSource": "remote"
  },
  "build": {
    "paciente": {
      "distribution": "internal",
      "autoIncrement": true,
      "env": { "APP_VARIANT": "paciente" },
      "android": { "buildType": "apk" }
    },
    "cuidador": {
      "distribution": "internal",
      "autoIncrement": true,
      "env": { "APP_VARIANT": "cuidador" },
      "android": { "buildType": "apk" }
    }
  }
}
````

### tsconfig.json

````json
{
  "extends": "expo/tsconfig.base",
  "compilerOptions": {
    "strict": true,
    "paths": {
      "@/*": [
        "./src/*"
      ]
    }
  },
  "include": [
    "**/*.ts",
    "**/*.tsx"
  ]
}
````

### .env.example

````text
# Copia este archivo como ".env" y llena los valores. Sin las claves de Firebase,
# las apps arrancan en MODO DEMOSTRACIÓN con datos de ejemplo (no se guarda nada).

# Firebase → Configuración del proyecto → Tus apps → App web → firebaseConfig
EXPO_PUBLIC_FIREBASE_API_KEY=
EXPO_PUBLIC_FIREBASE_AUTH_DOMAIN=
EXPO_PUBLIC_FIREBASE_PROJECT_ID=
EXPO_PUBLIC_FIREBASE_STORAGE_BUCKET=
EXPO_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=
EXPO_PUBLIC_FIREBASE_APP_ID=

# Google Cloud → APIs y servicios → Credenciales (Maps SDK for Android).
# Solo se necesita al compilar la app con EAS; Expo Go funciona sin ella.
GOOGLE_MAPS_API_KEY=
````

### firestore.rules

````text
rules_version = '2';

// Reglas de seguridad de Memoria. Pégalas en Firebase → Firestore Database → Reglas → Publicar.
// Idea general: solo el equipo de cuidado de un paciente y su celular vinculado ven sus datos.
service cloud.firestore {
  match /databases/{database}/documents {

    function conSesion() {
      return request.auth != null;
    }

    // Cuenta con correo (cuidadores). El celular del paciente usa una cuenta anónima.
    function esCuenta() {
      return conSesion() && request.auth.token.firebase.sign_in_provider != 'anonymous';
    }

    function paciente(pid) {
      return get(/databases/$(database)/documents/pacientes/$(pid)).data;
    }

    function esCuidador(pid) {
      return conSesion() && request.auth.uid in paciente(pid).cuidadores;
    }

    // Familiares y médicos pueden editar; vecinos y amigos solo ven.
    function puedeEditar(pid) {
      return esCuidador(pid) && paciente(pid).roles[request.auth.uid] in ['familiar', 'medico'];
    }

    function esDispositivo(pid) {
      return conSesion() && paciente(pid).dispositivoUid == request.auth.uid;
    }

    function soloCambia(campos) {
      return request.resource.data.diff(resource.data).affectedKeys().hasOnly(campos);
    }

    function vinculoUsado() {
      return get(/databases/$(database)/documents/vinculos/$(request.resource.data.codigoUsado)).data;
    }

    // El celular del paciente se vincula con un código vigente creado por un cuidador.
    function vinculaDispositivo(pid) {
      let vinculo = vinculoUsado();
      return conSesion()
        && soloCambia(['dispositivoUid', 'codigoUsado'])
        && request.resource.data.dispositivoUid == request.auth.uid
        && vinculo.tipo == 'dispositivo'
        && vinculo.pacienteId == pid
        && vinculo.expira > request.time;
    }

    // Un cuidador invitado se suma a sí mismo, con el rol que dice la invitación.
    function seUneCuidador(pid) {
      let vinculo = vinculoUsado();
      let nuevos = request.resource.data;
      return esCuenta()
        && soloCambia(['cuidadores', 'roles', 'codigoUsado'])
        && !(request.auth.uid in resource.data.cuidadores)
        && nuevos.cuidadores.toSet() == resource.data.cuidadores.toSet().union([request.auth.uid].toSet())
        && nuevos.roles.diff(resource.data.roles).affectedKeys().hasOnly([request.auth.uid])
        && nuevos.roles[request.auth.uid] == vinculo.rol
        && vinculo.tipo == 'cuidador'
        && vinculo.pacienteId == pid
        && vinculo.expira > request.time;
    }

    match /cuidadores/{uid} {
      allow read, write: if esCuenta() && request.auth.uid == uid;
    }

    match /vinculos/{codigo} {
      // Se puede leer conociendo el código, pero no listar todos.
      allow get: if conSesion();
      allow create: if esCuenta()
        && puedeEditar(request.resource.data.pacienteId)
        && (request.resource.data.tipo == 'dispositivo'
            || (request.resource.data.tipo == 'cuidador'
                && request.resource.data.rol in ['familiar', 'medico', 'vecino']));
    }

    match /pacientes/{pid} {
      allow read: if conSesion()
        && (request.auth.uid in resource.data.cuidadores
            || resource.data.dispositivoUid == request.auth.uid);

      allow create: if esCuenta()
        && request.resource.data.cuidadores == [request.auth.uid]
        && request.resource.data.roles.keys().hasOnly([request.auth.uid])
        && request.resource.data.roles[request.auth.uid] == 'familiar'
        && request.resource.data.dispositivoUid == null;

      allow update: if
        (puedeEditar(pid)
          && soloCambia(['nombre', 'foto', 'telefono', 'contactoPrincipal', 'numeroEmergencia', 'dispositivoUid'])
          && (request.resource.data.dispositivoUid == null
              || request.resource.data.dispositivoUid == resource.data.dispositivoUid))
        || (esDispositivo(pid) && soloCambia(['ubicacion', 'bateria']))
        || vinculaDispositivo(pid)
        || seUneCuidador(pid);

      match /familiares/{id} {
        allow read: if esCuidador(pid) || esDispositivo(pid);
        allow write: if puedeEditar(pid);
      }

      match /medicamentos/{id} {
        allow read: if esCuidador(pid) || esDispositivo(pid);
        allow write: if puedeEditar(pid);
      }

      match /agenda/{id} {
        allow read: if esCuidador(pid) || esDispositivo(pid);
        allow write: if puedeEditar(pid);
      }

      // Cualquiera del equipo o el propio paciente puede confirmar una pastilla.
      match /tomas/{id} {
        allow read, write: if esCuidador(pid) || esDispositivo(pid);
      }

      match /alertas/{id} {
        allow read: if esCuidador(pid);
        allow create: if esDispositivo(pid);
        allow update: if esCuidador(pid) && soloCambia(['atendida', 'atendidaPor']);
      }

      match /recorrido/{id} {
        allow read: if esCuidador(pid);
        allow create: if esDispositivo(pid);
      }

      // Cada cuidador escribe solo su propia ficha (nombre, teléfono, token push).
      match /equipo/{uid} {
        allow read: if esCuidador(pid) || esDispositivo(pid);
        allow write: if esCuidador(pid) && request.auth.uid == uid;
      }

      match /bitacora/{id} {
        allow read: if esCuidador(pid);
        allow create: if esCuidador(pid) && request.resource.data.autorUid == request.auth.uid;
      }
    }
  }
}
````

### firebase.json

````json
{
  "firestore": {
    "rules": "firestore.rules"
  }
}
````

---

## 2. Código compartido por las dos apps

Ajustes, tipos de datos, capa de datos (Firebase y modo demo), servicios del celular y utilidades.

### src/config.ts

````ts
import Constants from 'expo-constants';

export type Variante = 'paciente' | 'cuidador';

export const VARIANTE: Variante =
  Constants.expoConfig?.extra?.variante === 'cuidador' ? 'cuidador' : 'paciente';

// Expo solo inserta las variables EXPO_PUBLIC_* si se leen una por una, sin desestructurar.
export const firebaseConfig = {
  apiKey: process.env.EXPO_PUBLIC_FIREBASE_API_KEY,
  authDomain: process.env.EXPO_PUBLIC_FIREBASE_AUTH_DOMAIN,
  projectId: process.env.EXPO_PUBLIC_FIREBASE_PROJECT_ID,
  storageBucket: process.env.EXPO_PUBLIC_FIREBASE_STORAGE_BUCKET,
  messagingSenderId: process.env.EXPO_PUBLIC_FIREBASE_MESSAGING_SENDER_ID,
  appId: process.env.EXPO_PUBLIC_FIREBASE_APP_ID,
};

// Sin claves de Firebase las apps usan datos de ejemplo en memoria, para poder ver
// todas las pantallas sin configurar nada. Nada se comparte entre celulares.
export const MODO_DEMO = !firebaseConfig.apiKey;

// Ajustes regionales: cámbialos según el país donde se use la app.
export const NUMERO_EMERGENCIA = '911';
export const IDIOMA_VOZ = 'es-MX';

// Minutos después de la hora programada en que una pastilla sin confirmar se marca como olvidada.
export const MINUTOS_TOLERANCIA_PASTILLA = 30;

// Los códigos para vincular el celular del paciente o invitar cuidadores vencen después de esto.
export const HORAS_VIGENCIA_CODIGO = 24;
````

### src/tipos.ts

````ts
export type Rol = 'familiar' | 'medico' | 'vecino';

export const ROLES: { valor: Rol; nombre: string; descripcion: string }[] = [
  {
    valor: 'familiar',
    nombre: 'Familiar',
    descripcion: 'Ve la ubicación, recibe emergencias y puede editar agenda, medicinas y familia.',
  },
  {
    valor: 'medico',
    nombre: 'Médico',
    descripcion: 'Igual que un familiar: puede ajustar medicamentos y horarios.',
  },
  {
    valor: 'vecino',
    nombre: 'Vecino o amigo',
    descripcion: 'Ve la ubicación y recibe emergencias, pero no puede cambiar nada.',
  },
];

export interface Ubicacion {
  lat: number;
  lng: number;
  precision?: number | null;
  ts: number;
}

export interface Paciente {
  id: string;
  nombre: string;
  foto?: string | null;
  telefono?: string;
  contactoPrincipal?: { nombre: string; telefono: string } | null;
  numeroEmergencia?: string;
  cuidadores: string[];
  roles: Record<string, Rol>;
  dispositivoUid?: string | null;
  ubicacion?: Ubicacion | null;
  bateria?: number | null;
  creado: number;
}

export interface Familiar {
  id: string;
  nombre: string;
  parentesco: string;
  edad?: number | null;
  telefono?: string;
  notas?: string;
  foto?: string | null;
}

export interface Medicamento {
  id: string;
  nombre: string;
  dosis: string;
  /** Horas del día en formato "HH:MM". */
  horarios: string[];
  indicaciones?: string;
  foto?: string | null;
  activo: boolean;
}

export interface Toma {
  id: string;
  medicamentoId: string;
  /** Día local "AAAA-MM-DD". */
  fecha: string;
  hora: string;
  tomadaEn: number;
}

export type IconoEvento =
  | 'comida'
  | 'medico'
  | 'paseo'
  | 'visita'
  | 'bano'
  | 'dormir'
  | 'actividad'
  | 'otro';

export interface Evento {
  id: string;
  titulo: string;
  hora: string;
  repetir: 'diario' | 'unaVez';
  /** Solo para eventos de una vez: "AAAA-MM-DD". */
  fecha?: string | null;
  icono: IconoEvento;
  notas?: string;
}

export interface Alerta {
  id: string;
  tipo: 'emergencia';
  ts: number;
  ubicacion?: Ubicacion | null;
  atendida: boolean;
  atendidaPor?: string | null;
}

/** Una persona del equipo de cuidado de un paciente. */
export interface Miembro {
  id: string;
  nombre: string;
  telefono?: string;
  rol: Rol;
  pushToken?: string | null;
}

export interface PuntoRecorrido {
  id: string;
  lat: number;
  lng: number;
  ts: number;
}

export interface Nota {
  id: string;
  texto: string;
  autor: string;
  autorUid: string;
  ts: number;
}

export interface PerfilCuidador {
  nombre: string;
  telefono?: string;
}
````

### src/tema.ts

````ts
import type MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import type { ComponentProps } from 'react';

import type { IconoEvento } from './tipos';

export type NombreIcono = ComponentProps<typeof MaterialCommunityIcons>['name'];

// App del paciente: fondo cálido, texto muy oscuro y un color fijo por sección,
// para que cada botón se reconozca por su color además del texto.
export const paciente = {
  fondo: '#FFF8EE',
  tarjeta: '#FFFFFF',
  borde: '#E8DCC8',
  texto: '#1B1B1B',
  textoSuave: '#4A4A4A',
  familia: '#1F5FBF',
  pastillas: '#6A3FA0',
  dia: '#B04F00',
  llamar: '#1E7B34',
  sos: '#C62828',
  exito: '#1E7B34',
};

export const cuidador = {
  fondo: '#F3F5F7',
  tarjeta: '#FFFFFF',
  borde: '#DDE3E8',
  texto: '#14212B',
  textoSuave: '#5B6770',
  primario: '#1F5FBF',
  primarioSuave: '#E6EEFA',
  peligro: '#C62828',
  peligroSuave: '#FDECEC',
  exito: '#1E7B34',
  exitoSuave: '#E7F4EA',
  aviso: '#B04F00',
  avisoSuave: '#FFF1E0',
};

export const ICONOS_EVENTO: Record<IconoEvento, { icono: NombreIcono; nombre: string }> = {
  comida: { icono: 'silverware-fork-knife', nombre: 'Comida' },
  medico: { icono: 'stethoscope', nombre: 'Médico' },
  paseo: { icono: 'walk', nombre: 'Paseo' },
  visita: { icono: 'account-heart', nombre: 'Visita' },
  bano: { icono: 'shower', nombre: 'Baño' },
  dormir: { icono: 'bed', nombre: 'Dormir' },
  actividad: { icono: 'puzzle', nombre: 'Actividad' },
  otro: { icono: 'calendar-star', nombre: 'Otro' },
};
````

### src/datos/almacen.ts

````ts
import AsyncStorage from '@react-native-async-storage/async-storage';

import { MODO_DEMO } from '@/config';

import { ID_PACIENTE_DEMO } from './semilla-demo';

// Preferencias guardadas en el propio celular.
const CLAVE_PACIENTE_DISPOSITIVO = 'paciente.id';
const CLAVE_PACIENTE_ELEGIDO = 'cuidador.pacienteElegido';

/** Paciente al que está vinculado este celular (app del paciente). */
export async function pacienteDelDispositivo(): Promise<string | null> {
  if (MODO_DEMO) return ID_PACIENTE_DEMO;
  return AsyncStorage.getItem(CLAVE_PACIENTE_DISPOSITIVO);
}

export async function recordarPacienteDelDispositivo(pacienteId: string | null) {
  if (pacienteId) await AsyncStorage.setItem(CLAVE_PACIENTE_DISPOSITIVO, pacienteId);
  else await AsyncStorage.removeItem(CLAVE_PACIENTE_DISPOSITIVO);
}

/** Paciente que el cuidador tiene abierto, si cuida a más de uno. */
export const pacienteElegido = () => AsyncStorage.getItem(CLAVE_PACIENTE_ELEGIDO);

export const recordarPacienteElegido = (pacienteId: string) =>
  AsyncStorage.setItem(CLAVE_PACIENTE_ELEGIDO, pacienteId);
````

### src/datos/api.ts

````ts
import {
  createUserWithEmailAndPassword,
  sendPasswordResetEmail,
  signInAnonymously,
  signInWithEmailAndPassword,
  signOut,
} from 'firebase/auth';
import { arrayUnion, doc, updateDoc } from 'firebase/firestore';

import { HORAS_VIGENCIA_CODIGO, MODO_DEMO, NUMERO_EMERGENCIA } from '@/config';
import type {
  Evento,
  Familiar,
  Medicamento,
  Miembro,
  Paciente,
  PerfilCuidador,
  Rol,
  Ubicacion,
} from '@/tipos';
import { diaISO, idToma } from '@/utilidades/fechas';
import { distanciaMetros } from '@/utilidades/geo';

import { backend } from './backend';
import { auth, db } from './firebase';

export const rutas = {
  paciente: (pid: string) => `pacientes/${pid}`,
  familiares: (pid: string) => `pacientes/${pid}/familiares`,
  medicamentos: (pid: string) => `pacientes/${pid}/medicamentos`,
  tomas: (pid: string) => `pacientes/${pid}/tomas`,
  agenda: (pid: string) => `pacientes/${pid}/agenda`,
  alertas: (pid: string) => `pacientes/${pid}/alertas`,
  recorrido: (pid: string) => `pacientes/${pid}/recorrido`,
  equipo: (pid: string) => `pacientes/${pid}/equipo`,
  bitacora: (pid: string) => `pacientes/${pid}/bitacora`,
};

// ---------- Cuentas de cuidadores ----------

export async function registrarCuidador(perfil: PerfilCuidador, correo: string, contrasena: string) {
  const { user } = await createUserWithEmailAndPassword(auth(), correo.trim(), contrasena);
  await backend.guardar(`cuidadores/${user.uid}`, perfil);
}

export async function iniciarSesion(correo: string, contrasena: string) {
  await signInWithEmailAndPassword(auth(), correo.trim(), contrasena);
}

/** Firebase manda al correo un enlace para crear una contraseña nueva. */
export async function recuperarContrasena(correo: string) {
  const sesion = auth();
  sesion.languageCode = 'es';
  await sendPasswordResetEmail(sesion, correo.trim());
}

export async function cerrarSesion() {
  if (!MODO_DEMO) await signOut(auth());
}

/** El celular del paciente entra con una cuenta anónima: la persona no escribe correo ni contraseña. */
export async function asegurarSesionDispositivo(): Promise<string> {
  if (MODO_DEMO) return 'demo-dispositivo';
  const sesion = auth();
  await sesion.authStateReady();
  if (!sesion.currentUser) await signInAnonymously(sesion);
  return sesion.currentUser!.uid;
}

// ---------- Pacientes y equipo de cuidado ----------

export async function crearPaciente(
  uid: string,
  perfil: PerfilCuidador,
  datos: { nombre: string; telefono?: string },
): Promise<string> {
  const pacienteId = await backend.agregar('pacientes', {
    nombre: datos.nombre.trim(),
    telefono: datos.telefono?.trim() ?? '',
    foto: null,
    contactoPrincipal: perfil.telefono ? { nombre: perfil.nombre, telefono: perfil.telefono } : null,
    numeroEmergencia: NUMERO_EMERGENCIA,
    cuidadores: [uid],
    roles: { [uid]: 'familiar' },
    dispositivoUid: null,
    ubicacion: null,
    bateria: null,
    creado: Date.now(),
  } satisfies Omit<Paciente, 'id'>);
  await guardarMiembro(pacienteId, uid, {
    nombre: perfil.nombre,
    telefono: perfil.telefono ?? '',
    rol: 'familiar',
  });
  return pacienteId;
}

export async function actualizarPaciente(pid: string, datos: Partial<Omit<Paciente, 'id'>>) {
  await backend.guardar(rutas.paciente(pid), datos, { combinar: true });
}

export async function guardarMiembro(pid: string, uid: string, datos: Partial<Omit<Miembro, 'id'>>) {
  await backend.guardar(`${rutas.equipo(pid)}/${uid}`, datos, { combinar: true });
}

export async function leerEquipo(pid: string): Promise<Miembro[]> {
  return (await backend.leerColeccion(rutas.equipo(pid))) as unknown as Miembro[];
}

// ---------- Códigos para vincular el celular del paciente o sumar cuidadores ----------

// Sin 0/O ni 1/I para que no se confundan al dictarlos.
const LETRAS_CODIGO = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

function nuevoCodigo(): string {
  return Array.from(
    { length: 6 },
    () => LETRAS_CODIGO[Math.floor(Math.random() * LETRAS_CODIGO.length)],
  ).join('');
}

export async function crearCodigo(
  pid: string,
  nombrePaciente: string,
  tipo: 'dispositivo' | 'cuidador',
  rol: Rol = 'familiar',
): Promise<string> {
  const expiraMs = Date.now() + HORAS_VIGENCIA_CODIGO * 3600000;
  // Si el código ya existe, las reglas rechazan sobrescribirlo y se prueba con otro.
  for (let intento = 0; ; intento++) {
    const codigo = nuevoCodigo();
    try {
      await backend.guardar(`vinculos/${codigo}`, {
        tipo,
        pacienteId: pid,
        nombrePaciente,
        rol: tipo === 'cuidador' ? rol : null,
        expiraMs,
        // Las reglas de seguridad comparan contra una fecha de Firestore.
        expira: MODO_DEMO ? expiraMs : new Date(expiraMs),
      });
      return codigo;
    } catch (error) {
      if (intento >= 2) throw error;
    }
  }
}

async function leerCodigo(codigo: string, tipo: 'dispositivo' | 'cuidador') {
  const id = codigo.trim().toUpperCase();
  const vinculo = id ? await backend.leerDoc(`vinculos/${id}`) : null;
  if (!vinculo || vinculo.tipo !== tipo) {
    throw new Error('El código no es válido. Revisa que esté bien escrito.');
  }
  if (Number(vinculo.expiraMs) < Date.now()) {
    throw new Error('El código ya venció. Pide uno nuevo.');
  }
  return {
    id,
    pacienteId: String(vinculo.pacienteId),
    rol: (vinculo.rol as Rol | null) ?? 'familiar',
  };
}

export async function unirseComoCuidador(
  uid: string,
  perfil: PerfilCuidador,
  codigo: string,
): Promise<string> {
  const vinculo = await leerCodigo(codigo, 'cuidador');
  if (!MODO_DEMO) {
    await updateDoc(doc(db(), rutas.paciente(vinculo.pacienteId)), {
      cuidadores: arrayUnion(uid),
      [`roles.${uid}`]: vinculo.rol,
      codigoUsado: vinculo.id,
    });
  }
  await guardarMiembro(vinculo.pacienteId, uid, {
    nombre: perfil.nombre,
    telefono: perfil.telefono ?? '',
    rol: vinculo.rol,
  });
  return vinculo.pacienteId;
}

export async function vincularDispositivo(codigo: string): Promise<string> {
  const uid = await asegurarSesionDispositivo();
  const vinculo = await leerCodigo(codigo, 'dispositivo');
  if (!MODO_DEMO) {
    await updateDoc(doc(db(), rutas.paciente(vinculo.pacienteId)), {
      dispositivoUid: uid,
      codigoUsado: vinculo.id,
    });
  }
  return vinculo.pacienteId;
}

// ---------- Ubicación ----------

let ultimoPuntoGuardado: Ubicacion | null = null;

export async function reportarUbicacion(pid: string, ubicacion: Ubicacion, bateria: number | null) {
  await backend.guardar(rutas.paciente(pid), { ubicacion, bateria }, { combinar: true });
  // El recorrido guarda un punto si la persona se movió o pasó un rato, para no llenar la base.
  const anterior = ultimoPuntoGuardado;
  if (
    !anterior ||
    distanciaMetros(anterior, ubicacion) > 25 ||
    ubicacion.ts - anterior.ts > 10 * 60000
  ) {
    ultimoPuntoGuardado = ubicacion;
    await backend.agregar(rutas.recorrido(pid), {
      lat: ubicacion.lat,
      lng: ubicacion.lng,
      ts: ubicacion.ts,
    });
  }
}

// ---------- Pastillas, alertas y notas ----------

export async function registrarToma(pid: string, medicamentoId: string, hora: string) {
  const fecha = diaISO();
  await backend.guardar(`${rutas.tomas(pid)}/${idToma(fecha, medicamentoId, hora)}`, {
    medicamentoId,
    fecha,
    hora,
    tomadaEn: Date.now(),
  });
}

export async function crearAlerta(pid: string, ubicacion: Ubicacion | null): Promise<string> {
  return backend.agregar(rutas.alertas(pid), {
    tipo: 'emergencia',
    ts: Date.now(),
    ubicacion,
    atendida: false,
    atendidaPor: null,
  });
}

export async function marcarAlertaAtendida(pid: string, alertaId: string, quien: string) {
  await backend.guardar(
    `${rutas.alertas(pid)}/${alertaId}`,
    { atendida: true, atendidaPor: quien },
    { combinar: true },
  );
}

export async function agregarNota(pid: string, texto: string, autor: string, autorUid: string) {
  await backend.agregar(rutas.bitacora(pid), { texto: texto.trim(), autor, autorUid, ts: Date.now() });
}

// ---------- Familia, medicinas y agenda ----------

async function guardarElemento(coleccion: string, id: string | undefined, datos: object) {
  if (id) {
    await backend.guardar(`${coleccion}/${id}`, datos);
    return id;
  }
  return backend.agregar(coleccion, datos);
}

export const guardarFamiliar = (pid: string, datos: Omit<Familiar, 'id'>, id?: string) =>
  guardarElemento(rutas.familiares(pid), id, datos);

export const guardarMedicamento = (pid: string, datos: Omit<Medicamento, 'id'>, id?: string) =>
  guardarElemento(rutas.medicamentos(pid), id, datos);

export const guardarEvento = (pid: string, datos: Omit<Evento, 'id'>, id?: string) =>
  guardarElemento(rutas.agenda(pid), id, datos);

export const borrar = (ruta: string) => backend.borrar(ruta);
````

### src/datos/backend-demo.ts

````ts
import type { Backend, Consulta, Documento } from './backend';
import { sembrarDemo } from './semilla-demo';

// Almacén en memoria para el modo demostración: se pierde al cerrar la app.
const documentos = new Map<string, Record<string, unknown>>();
const oyentes = new Set<() => void>();

sembrarDemo((ruta, datos) => documentos.set(ruta, datos));

const padreDe = (ruta: string) => ruta.slice(0, ruta.lastIndexOf('/'));
const idDe = (ruta: string) => ruta.slice(ruta.lastIndexOf('/') + 1);

function leer(ruta: string): Documento | null {
  const datos = documentos.get(ruta);
  return datos ? { id: idDe(ruta), ...datos } : null;
}

function consultar(ruta: string, consulta?: Consulta): Documento[] {
  let lista: Documento[] = [];
  for (const [rutaDoc, datos] of documentos) {
    if (padreDe(rutaDoc) === ruta) lista.push({ id: idDe(rutaDoc), ...datos });
  }
  const { contiene, desde, ordenarPor, descendente, limite } = consulta ?? {};
  if (contiene) {
    lista = lista.filter((d) => {
      const valor = d[contiene.campo];
      return Array.isArray(valor) && valor.includes(contiene.valor);
    });
  }
  if (desde) lista = lista.filter((d) => Number(d[desde.campo]) >= desde.valor);
  if (ordenarPor) {
    const signo = descendente ? -1 : 1;
    lista.sort((a, b) => {
      const x = a[ordenarPor];
      const y = b[ordenarPor];
      const orden =
        typeof x === 'string' && typeof y === 'string' ? x.localeCompare(y) : Number(x) - Number(y);
      return orden * signo;
    });
  }
  return limite ? lista.slice(0, limite) : lista;
}

function avisar() {
  oyentes.forEach((oyente) => oyente());
}

function escuchar(oyente: () => void) {
  oyentes.add(oyente);
  oyente();
  return () => {
    oyentes.delete(oyente);
  };
}

export const backendDemo: Backend = {
  escucharDoc: (ruta, cb) => escuchar(() => cb(leer(ruta))),
  escucharColeccion: (ruta, consulta, cb) => escuchar(() => cb(consultar(ruta, consulta))),
  leerDoc: async (ruta) => leer(ruta),
  leerColeccion: async (ruta, consulta) => consultar(ruta, consulta),

  async guardar(ruta, datos, opciones) {
    const previo = opciones?.combinar ? documentos.get(ruta) : undefined;
    documentos.set(ruta, { ...previo, ...datos });
    avisar();
  },

  async agregar(rutaColeccion, datos) {
    const id = Math.random().toString(36).slice(2, 12);
    documentos.set(`${rutaColeccion}/${id}`, { ...datos });
    avisar();
    return id;
  },

  async borrar(ruta) {
    documentos.delete(ruta);
    avisar();
  },
};
````

### src/datos/backend-firebase.ts

````ts
import {
  addDoc,
  collection,
  deleteDoc,
  doc,
  getDoc,
  getDocs,
  limit,
  onSnapshot,
  orderBy,
  query,
  setDoc,
  where,
  type DocumentSnapshot,
  type QueryConstraint,
} from 'firebase/firestore';

import type { Backend, Consulta, Documento } from './backend';
import { db } from './firebase';

function restricciones(consulta?: Consulta): QueryConstraint[] {
  const lista: QueryConstraint[] = [];
  if (consulta?.contiene) {
    lista.push(where(consulta.contiene.campo, 'array-contains', consulta.contiene.valor));
  }
  if (consulta?.desde) lista.push(where(consulta.desde.campo, '>=', consulta.desde.valor));
  if (consulta?.ordenarPor) {
    lista.push(orderBy(consulta.ordenarPor, consulta.descendente ? 'desc' : 'asc'));
  }
  if (consulta?.limite) lista.push(limit(consulta.limite));
  return lista;
}

function aDocumento(snap: DocumentSnapshot): Documento {
  return { id: snap.id, ...snap.data() };
}

function consultaDe(ruta: string, consulta?: Consulta) {
  return query(collection(db(), ruta), ...restricciones(consulta));
}

export const backendFirebase: Backend = {
  escucharDoc(ruta, cb) {
    return onSnapshot(
      doc(db(), ruta),
      (snap) => cb(snap.exists() ? aDocumento(snap) : null),
      (error) => {
        console.warn(`No se pudo leer ${ruta}:`, error.message);
        cb(null);
      },
    );
  },

  escucharColeccion(ruta, consulta, cb) {
    return onSnapshot(
      consultaDe(ruta, consulta),
      (snap) => cb(snap.docs.map(aDocumento)),
      (error) => {
        console.warn(`No se pudo leer ${ruta}:`, error.message);
        cb([]);
      },
    );
  },

  async leerDoc(ruta) {
    const snap = await getDoc(doc(db(), ruta));
    return snap.exists() ? aDocumento(snap) : null;
  },

  async leerColeccion(ruta, consulta) {
    const snap = await getDocs(consultaDe(ruta, consulta));
    return snap.docs.map(aDocumento);
  },

  async guardar(ruta, datos, opciones) {
    await setDoc(doc(db(), ruta), datos, { merge: !!opciones?.combinar });
  },

  async agregar(rutaColeccion, datos) {
    const ref = await addDoc(collection(db(), rutaColeccion), datos);
    return ref.id;
  },

  async borrar(ruta) {
    await deleteDoc(doc(db(), ruta));
  },
};
````

### src/datos/backend.ts

````ts
import { MODO_DEMO } from '@/config';

import { backendDemo } from './backend-demo';
import { backendFirebase } from './backend-firebase';

export interface Consulta {
  ordenarPor?: string;
  descendente?: boolean;
  limite?: number;
  /** Solo documentos cuyo campo numérico sea mayor o igual al valor. */
  desde?: { campo: string; valor: number };
  /** Solo documentos cuyo arreglo contiene el valor. */
  contiene?: { campo: string; valor: string };
}

export type Documento = { id: string } & Record<string, unknown>;

/**
 * Operaciones mínimas sobre documentos identificados por su ruta ("pacientes/abc/familiares/x").
 * Hay dos implementaciones: Firestore y una en memoria para el modo demostración.
 */
export interface Backend {
  escucharDoc(ruta: string, cb: (doc: Documento | null) => void): () => void;
  escucharColeccion(
    ruta: string,
    consulta: Consulta | undefined,
    cb: (docs: Documento[]) => void,
  ): () => void;
  leerDoc(ruta: string): Promise<Documento | null>;
  leerColeccion(ruta: string, consulta?: Consulta): Promise<Documento[]>;
  guardar(ruta: string, datos: object, opciones?: { combinar?: boolean }): Promise<void>;
  agregar(rutaColeccion: string, datos: object): Promise<string>;
  borrar(ruta: string): Promise<void>;
}

export const backend: Backend = MODO_DEMO ? backendDemo : backendFirebase;
````

### src/datos/firebase.ts

````ts
import AsyncStorage from '@react-native-async-storage/async-storage';
import { getApp, getApps, initializeApp, type FirebaseApp } from 'firebase/app';
import * as FirebaseAuth from 'firebase/auth';
import { getFirestore, type Firestore } from 'firebase/firestore';
import { Platform } from 'react-native';

import { firebaseConfig } from '@/config';

// getReactNativePersistence existe en la versión de React Native de firebase/auth,
// pero los tipos públicos del paquete no lo declaran.
const { getReactNativePersistence } = FirebaseAuth as unknown as {
  getReactNativePersistence: (almacen: typeof AsyncStorage) => FirebaseAuth.Persistence;
};

let app: FirebaseApp | undefined;
let authInstancia: FirebaseAuth.Auth | undefined;
let dbInstancia: Firestore | undefined;

// Firebase se inicia solo la primera vez que se usa, así el modo demostración no lo toca.
function obtenerApp(): FirebaseApp {
  app ??= getApps().length ? getApp() : initializeApp(firebaseConfig);
  return app;
}

export function auth(): FirebaseAuth.Auth {
  authInstancia ??=
    Platform.OS === 'web'
      ? FirebaseAuth.getAuth(obtenerApp())
      : FirebaseAuth.initializeAuth(obtenerApp(), {
          persistence: getReactNativePersistence(AsyncStorage),
        });
  return authInstancia;
}

export function db(): Firestore {
  dbInstancia ??= getFirestore(obtenerApp());
  return dbInstancia;
}
````

### src/datos/hooks.ts

````ts
import { useEffect, useState } from 'react';

import { backend, type Consulta } from './backend';

const VACIO: never[] = [];

/** Documento en tiempo real. Con ruta null no escucha nada. */
export function useDocumento<T>(ruta: string | null): { datos: T | null; cargando: boolean } {
  const [estado, setEstado] = useState<{ ruta: string; datos: T | null } | null>(null);

  useEffect(() => {
    if (!ruta) return;
    return backend.escucharDoc(ruta, (doc) => setEstado({ ruta, datos: doc as T | null }));
  }, [ruta]);

  // Mientras llega la nueva ruta no se muestran datos de la anterior.
  const listo = !!ruta && estado?.ruta === ruta;
  return { datos: listo ? estado.datos : null, cargando: !!ruta && !listo };
}

/** Colección en tiempo real. Con ruta null devuelve una lista vacía. */
export function useColeccion<T>(
  ruta: string | null,
  consulta?: Consulta,
): { datos: T[]; cargando: boolean } {
  const claveConsulta = JSON.stringify(consulta ?? null);
  const clave = `${ruta}|${claveConsulta}`;
  const [estado, setEstado] = useState<{ clave: string; datos: T[] } | null>(null);

  useEffect(() => {
    if (!ruta) return;
    const parametros = (JSON.parse(claveConsulta) as Consulta | null) ?? undefined;
    return backend.escucharColeccion(ruta, parametros, (docs) =>
      setEstado({ clave: `${ruta}|${claveConsulta}`, datos: docs as unknown as T[] }),
    );
  }, [ruta, claveConsulta]);

  const listo = !!ruta && estado?.clave === clave;
  return { datos: listo ? estado.datos : VACIO, cargando: !!ruta && !listo };
}

/** Fecha actual que se renueva cada cierto tiempo, para relojes y estados que dependen de la hora. */
export function useAhora(cadaMs = 30000): Date {
  const [ahora, setAhora] = useState(() => new Date());
  useEffect(() => {
    const id = setInterval(() => setAhora(new Date()), cadaMs);
    return () => clearInterval(id);
  }, [cadaMs]);
  return ahora;
}
````

### src/datos/semilla-demo.ts

````ts
import { diaISO, idToma, inicioDelDia } from '@/utilidades/fechas';

export const ID_PACIENTE_DEMO = 'demo';
export const UID_CUIDADOR_DEMO = 'demo-cuidador';

type Poner = (ruta: string, datos: Record<string, unknown>) => void;

/** Datos de ejemplo del modo demostración: María, su familia, medicinas y su día. */
export function sembrarDemo(poner: Poner) {
  const ahora = Date.now();
  const hoy = diaISO();
  const base = `pacientes/${ID_PACIENTE_DEMO}`;
  const casa = { lat: 19.4326, lng: -99.1332 };
  const minutos = (m: number) => m * 60000;

  // Un paseo de ida y vuelta durante las últimas tres horas.
  const recorrido = Array.from({ length: 13 }, (_, i) => {
    const avance = Math.sin((i / 12) * Math.PI);
    return {
      lat: casa.lat + avance * 0.004,
      lng: casa.lng + avance * 0.003 + (i > 6 ? 0.0008 : 0),
      ts: ahora - minutos(180 - i * 14),
    };
  });
  recorrido.forEach((punto, i) => poner(`${base}/recorrido/p${i}`, punto));
  const ultimo = recorrido[recorrido.length - 1];

  poner(`cuidadores/${UID_CUIDADOR_DEMO}`, { nombre: 'Ana López', telefono: '5551234567' });

  poner(base, {
    nombre: 'María',
    foto: null,
    telefono: '5559876543',
    contactoPrincipal: { nombre: 'Ana', telefono: '5551234567' },
    numeroEmergencia: '911',
    cuidadores: [UID_CUIDADOR_DEMO],
    roles: { [UID_CUIDADOR_DEMO]: 'familiar' },
    dispositivoUid: 'demo-dispositivo',
    ubicacion: { lat: ultimo.lat, lng: ultimo.lng, precision: 15, ts: ultimo.ts },
    bateria: 0.64,
    creado: ahora,
  });

  poner(`${base}/equipo/${UID_CUIDADOR_DEMO}`, {
    nombre: 'Ana López',
    telefono: '5551234567',
    rol: 'familiar',
  });
  poner(`${base}/equipo/dr-ramirez`, { nombre: 'Dr. Ramírez', telefono: '5550001111', rol: 'medico' });
  poner(`${base}/equipo/don-luis`, { nombre: 'Don Luis (vecino)', telefono: '5550002222', rol: 'vecino' });

  poner(`${base}/familiares/ana`, {
    nombre: 'Ana',
    parentesco: 'Hija',
    edad: 45,
    telefono: '5551234567',
    notas: 'Vive cerca y te visita los domingos. Le encanta cocinar contigo.',
    foto: null,
  });
  poner(`${base}/familiares/carlos`, {
    nombre: 'Carlos',
    parentesco: 'Nieto',
    edad: 17,
    telefono: '',
    notas: 'Es hijo de Ana. Estudia la preparatoria y juega fútbol.',
    foto: null,
  });
  poner(`${base}/familiares/roberto`, {
    nombre: 'Roberto',
    parentesco: 'Hermano',
    edad: 72,
    telefono: '5550003333',
    notas: 'Tu hermano menor. Le gusta platicar de cuando eran niños en el rancho.',
    foto: null,
  });

  poner(`${base}/medicamentos/donepezilo`, {
    nombre: 'Donepezilo',
    dosis: '1 tableta de 10 mg',
    horarios: ['08:00'],
    indicaciones: 'Con el desayuno.',
    foto: null,
    activo: true,
  });
  poner(`${base}/medicamentos/memantina`, {
    nombre: 'Memantina',
    dosis: '1 tableta de 10 mg',
    horarios: ['08:00', '20:00'],
    indicaciones: '',
    foto: null,
    activo: true,
  });
  poner(`${base}/medicamentos/vitamina-d`, {
    nombre: 'Vitamina D',
    dosis: '1 cápsula',
    horarios: ['14:00'],
    indicaciones: 'Con la comida.',
    foto: null,
    activo: true,
  });

  // Las pastillas de la mañana ya se tomaron (si ya pasó la mañana).
  const ochoYCinco = inicioDelDia() + minutos(8 * 60 + 5);
  if (ahora > ochoYCinco) {
    for (const medicamentoId of ['donepezilo', 'memantina']) {
      poner(`${base}/tomas/${idToma(hoy, medicamentoId, '08:00')}`, {
        medicamentoId,
        fecha: hoy,
        hora: '08:00',
        tomadaEn: ochoYCinco,
      });
    }
  }

  const eventos = [
    { id: 'desayuno', titulo: 'Desayuno', hora: '08:30', icono: 'comida' },
    { id: 'caminata', titulo: 'Caminata por el parque', hora: '10:00', icono: 'paseo' },
    { id: 'comida', titulo: 'Comida', hora: '14:00', icono: 'comida' },
    { id: 'visita', titulo: 'Visita de Ana', hora: '17:00', icono: 'visita', fecha: hoy },
    { id: 'cena', titulo: 'Cena', hora: '19:30', icono: 'comida' },
    { id: 'dormir', titulo: 'Hora de dormir', hora: '21:30', icono: 'dormir' },
  ];
  for (const { id, fecha, ...evento } of eventos) {
    poner(`${base}/agenda/${id}`, {
      ...evento,
      repetir: fecha ? 'unaVez' : 'diario',
      fecha: fecha ?? null,
      notas: '',
    });
  }

  poner(`${base}/bitacora/n1`, {
    texto: 'Durmió bien y desayunó completo. Preguntó por Roberto.',
    autor: 'Ana López',
    autorUid: UID_CUIDADOR_DEMO,
    ts: inicioDelDia() + minutos(9 * 60),
  });
}
````

### src/datos/sesion-cuidador.tsx

````tsx
import { onAuthStateChanged } from 'firebase/auth';
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ComponentType,
  type ReactNode,
} from 'react';

import { MODO_DEMO } from '@/config';
import { obtenerTokenPush } from '@/servicios/notificaciones';
import type { Paciente, PerfilCuidador, Rol } from '@/tipos';

import { pacienteElegido, recordarPacienteElegido } from './almacen';
import { guardarMiembro } from './api';
import { auth } from './firebase';
import { useColeccion, useDocumento } from './hooks';
import { UID_CUIDADOR_DEMO } from './semilla-demo';

interface SesionCuidador {
  cargando: boolean;
  uid: string | null;
  perfil: PerfilCuidador | null;
  pacientes: Paciente[];
  pacienteId: string | null;
  paciente: Paciente | null;
  rol: Rol | null;
  /** Los vecinos y amigos solo pueden ver; familiares y médicos pueden editar. */
  puedeEditar: boolean;
  elegirPaciente: (id: string) => void;
}

const Contexto = createContext<SesionCuidador | null>(null);

export function useSesionCuidador(): SesionCuidador {
  const valor = useContext(Contexto);
  if (!valor) throw new Error('useSesionCuidador debe usarse dentro de SesionCuidadorProvider');
  return valor;
}

export type SesionConPaciente = Omit<SesionCuidador, 'paciente' | 'pacienteId' | 'uid'> & {
  paciente: Paciente;
  pacienteId: string;
  uid: string;
};

/**
 * Envuelve una pantalla que necesita un paciente elegido y le pasa la sesión ya sin nulos.
 * Si el paciente desaparece (por ejemplo, al cerrar sesión) no muestra nada mientras
 * la navegación cambia de pantalla.
 */
export function conPaciente(Pantalla: ComponentType<SesionConPaciente>) {
  return function PantallaConPaciente() {
    const sesion = useSesionCuidador();
    if (!sesion.paciente || !sesion.uid) return null;
    return (
      <Pantalla
        {...sesion}
        paciente={sesion.paciente}
        pacienteId={sesion.paciente.id}
        uid={sesion.uid}
      />
    );
  };
}

export function SesionCuidadorProvider({ children }: { children: ReactNode }) {
  const [cuenta, setCuenta] = useState<{ uid: string | null } | null>(
    MODO_DEMO ? { uid: UID_CUIDADOR_DEMO } : null,
  );
  const uid = cuenta?.uid ?? null;

  useEffect(() => {
    if (MODO_DEMO) return;
    return onAuthStateChanged(auth(), (usuario) =>
      setCuenta({ uid: usuario && !usuario.isAnonymous ? usuario.uid : null }),
    );
  }, []);

  const { datos: perfil, cargando: cargandoPerfil } = useDocumento<PerfilCuidador>(
    uid ? `cuidadores/${uid}` : null,
  );
  const { datos: pacientes, cargando: cargandoPacientes } = useColeccion<Paciente>(
    uid ? 'pacientes' : null,
    uid ? { contiene: { campo: 'cuidadores', valor: uid } } : undefined,
  );

  const [elegido, setElegido] = useState<{ id: string | null } | null>(null);
  useEffect(() => {
    pacienteElegido()
      .then((id) => setElegido({ id }))
      .catch(() => setElegido({ id: null }));
  }, []);

  const elegirPaciente = useCallback((id: string) => {
    setElegido({ id });
    recordarPacienteElegido(id);
  }, []);

  const paciente = pacientes.find((p) => p.id === elegido?.id) ?? pacientes[0] ?? null;
  const rol = paciente && uid ? (paciente.roles?.[uid] ?? null) : null;

  // Guarda el token push de este celular para que el paciente pueda avisarle en una emergencia.
  const pacienteId = paciente?.id ?? null;
  useEffect(() => {
    if (MODO_DEMO || !uid || !pacienteId) return;
    obtenerTokenPush().then((token) => {
      if (token) guardarMiembro(pacienteId, uid, { pushToken: token });
    });
  }, [uid, pacienteId]);

  const valor = useMemo<SesionCuidador>(
    () => ({
      cargando: !cuenta || !elegido || (!!uid && (cargandoPerfil || cargandoPacientes)),
      uid,
      perfil,
      pacientes,
      pacienteId,
      paciente,
      rol,
      puedeEditar: !!rol && rol !== 'vecino',
      elegirPaciente,
    }),
    [cuenta, elegido, uid, cargandoPerfil, cargandoPacientes, perfil, pacientes, pacienteId, paciente, rol, elegirPaciente],
  );

  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}
````

### src/datos/sesion-paciente.tsx

````tsx
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';

import { cancelarRecordatorios, programarRecordatorios } from '@/servicios/notificaciones';
import {
  detenerRastreo,
  iniciarRastreo,
  seguirEnPrimerPlano,
  type EstadoRastreo,
} from '@/servicios/ubicacion';
import type { Evento, Medicamento, Paciente } from '@/tipos';

import { pacienteDelDispositivo, recordarPacienteDelDispositivo } from './almacen';
import { asegurarSesionDispositivo, rutas, vincularDispositivo } from './api';
import { useColeccion, useDocumento } from './hooks';

interface SesionPaciente {
  cargando: boolean;
  pacienteId: string | null;
  paciente: Paciente | null;
  rastreo: EstadoRastreo;
  activarRastreo: () => Promise<void>;
  vincular: (codigo: string) => Promise<void>;
  desvincular: () => Promise<void>;
}

const Contexto = createContext<SesionPaciente | null>(null);

export function useSesionPaciente(): SesionPaciente {
  const valor = useContext(Contexto);
  if (!valor) throw new Error('useSesionPaciente debe usarse dentro de SesionPacienteProvider');
  return valor;
}

/** Sesión del celular del paciente: a quién está vinculado y los servicios que corren en él. */
export function SesionPacienteProvider({ children }: { children: ReactNode }) {
  const [inicio, setInicio] = useState<{ pacienteId: string | null } | null>(null);
  const pacienteId = inicio?.pacienteId ?? null;

  useEffect(() => {
    asegurarSesionDispositivo()
      .then(pacienteDelDispositivo)
      .then((id) => setInicio({ pacienteId: id }))
      .catch((error) => {
        console.warn('No se pudo iniciar la sesión del dispositivo:', error);
        setInicio({ pacienteId: null });
      });
  }, []);

  const { datos: paciente, cargando: cargandoPaciente } = useDocumento<Paciente>(
    pacienteId ? rutas.paciente(pacienteId) : null,
  );

  // Ubicación: en segundo plano si el celular lo permite; si no, mientras la app está abierta.
  const [rastreo, setRastreo] = useState<EstadoRastreo>('inactivo');
  const activarRastreo = useCallback(async () => setRastreo(await iniciarRastreo()), []);

  useEffect(() => {
    if (!pacienteId) return;
    let vigente = true;
    iniciarRastreo().then((estado) => {
      if (vigente) setRastreo(estado);
    });
    return () => {
      vigente = false;
    };
  }, [pacienteId]);

  useEffect(() => {
    if (rastreo !== 'primer-plano') return;
    let cancelado = false;
    let suscripcion: { remove: () => void } | undefined;
    seguirEnPrimerPlano()
      .then((s) => (cancelado ? s.remove() : (suscripcion = s)))
      .catch((error) => console.warn('No se pudo seguir la ubicación:', error));
    return () => {
      cancelado = true;
      suscripcion?.remove();
    };
  }, [rastreo]);

  // Recordatorios: se reprograman solo cuando cambian horarios o nombres, no con cada lectura.
  const { datos: medicamentos, cargando: cargandoMedicamentos } = useColeccion<Medicamento>(
    pacienteId ? rutas.medicamentos(pacienteId) : null,
  );
  const { datos: eventos, cargando: cargandoEventos } = useColeccion<Evento>(
    pacienteId ? rutas.agenda(pacienteId) : null,
  );
  const claveRecordatorios = JSON.stringify([
    medicamentos.map((m) => [m.id, m.nombre, m.dosis, m.horarios, m.activo]),
    eventos.map((e) => [e.id, e.titulo, e.hora, e.repetir, e.fecha]),
  ]);

  useEffect(() => {
    if (!pacienteId || cargandoMedicamentos || cargandoEventos) return;
    programarRecordatorios(medicamentos, eventos).catch((error) =>
      console.warn('No se pudieron programar los recordatorios:', error),
    );
    // medicamentos y eventos están representados por claveRecordatorios.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pacienteId, cargandoMedicamentos, cargandoEventos, claveRecordatorios]);

  const vincular = useCallback(async (codigo: string) => {
    const id = await vincularDispositivo(codigo);
    await recordarPacienteDelDispositivo(id);
    setInicio({ pacienteId: id });
  }, []);

  const desvincular = useCallback(async () => {
    await detenerRastreo();
    await cancelarRecordatorios();
    await recordarPacienteDelDispositivo(null);
    setRastreo('inactivo');
    setInicio({ pacienteId: null });
  }, []);

  const valor = useMemo<SesionPaciente>(
    () => ({
      cargando: !inicio || cargandoPaciente,
      pacienteId,
      paciente,
      rastreo,
      activarRastreo,
      vincular,
      desvincular,
    }),
    [inicio, cargandoPaciente, pacienteId, paciente, rastreo, activarRastreo, vincular, desvincular],
  );

  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}
````

### src/servicios/emergencia.ts

````ts
import { crearAlerta, leerEquipo } from '@/datos/api';
import type { Paciente } from '@/tipos';

import { enviarPush } from './notificaciones';
import { ubicacionActual } from './ubicacion';

/** Registra la emergencia con la ubicación actual y avisa al celular de cada cuidador. */
export async function pedirAyuda(pacienteId: string, paciente: Paciente): Promise<void> {
  const ubicacion = (await ubicacionActual()) ?? paciente.ubicacion ?? null;
  const alertaId = await crearAlerta(pacienteId, ubicacion);
  try {
    const equipo = await leerEquipo(pacienteId);
    const tokens = equipo.map((m) => m.pushToken).filter((t): t is string => !!t);
    await enviarPush(
      tokens,
      `🚨 ${paciente.nombre} necesita ayuda`,
      'Presionó el botón de emergencia. Toca para ver dónde está.',
      { tipo: 'emergencia', pacienteId, alertaId, ruta: '/cuidador/mapa' },
    );
  } catch (error) {
    // La alerta ya quedó guardada: los cuidadores con la app abierta la ven igual.
    console.warn('No se pudo enviar el aviso push:', error);
  }
}
````

### src/servicios/fotos.ts

````ts
import { ImageManipulator, SaveFormat } from 'expo-image-manipulator';
import * as ImagePicker from 'expo-image-picker';

const opciones: ImagePicker.ImagePickerOptions = {
  mediaTypes: ['images'],
  allowsEditing: true,
  aspect: [1, 1],
  quality: 1,
};

/**
 * Toma o elige una foto cuadrada y la devuelve como data URI JPEG de 480 px.
 * Así cabe dentro del documento de la base de datos (límite de 1 MB) y no hace falta
 * Firebase Storage, que exige el plan de pago.
 */
export async function elegirFoto(origen: 'camara' | 'galeria'): Promise<string | null> {
  if (origen === 'camara') {
    const permiso = await ImagePicker.requestCameraPermissionsAsync();
    if (!permiso.granted) throw new Error('Se necesita permiso para usar la cámara.');
  }
  const resultado =
    origen === 'camara'
      ? await ImagePicker.launchCameraAsync(opciones)
      : await ImagePicker.launchImageLibraryAsync(opciones);
  if (resultado.canceled) return null;

  const contexto = ImageManipulator.manipulate(resultado.assets[0].uri);
  contexto.resize({ width: 480, height: null });
  const imagen = await contexto.renderAsync();
  const { base64 } = await imagen.saveAsync({ base64: true, compress: 0.6, format: SaveFormat.JPEG });
  return `data:image/jpeg;base64,${base64}`;
}
````

### src/servicios/llamadas.ts

````ts
import { Alert, Linking } from 'react-native';

const soloDigitos = (telefono: string) => telefono.replace(/[^\d+]/g, '');

async function abrir(url: string) {
  try {
    await Linking.openURL(url);
  } catch {
    Alert.alert('No se pudo abrir', 'Este celular no permitió abrir la aplicación.');
  }
}

/** Abre el marcador del teléfono con el número listo para llamar. */
export const llamar = (telefono: string) => abrir(`tel:${soloDigitos(telefono)}`);

/** WhatsApp necesita el número con código de país, por ejemplo +52 55 1234 5678. */
export const abrirWhatsApp = (telefono: string) =>
  abrir(`https://wa.me/${soloDigitos(telefono).replace('+', '')}`);

export const abrirEnlace = abrir;
````

### src/servicios/notificaciones.ts

````ts
import Constants from 'expo-constants';
import type { NotificationChannelInput, NotificationResponse } from 'expo-notifications';
import { useRouter } from 'expo-router';
import { useEffect } from 'react';
import { Platform } from 'react-native';

import type { Evento, Medicamento } from '@/tipos';
import { horaAmigable } from '@/utilidades/fechas';

const CANAL_PASTILLAS = 'pastillas';
const CANAL_AGENDA = 'agenda';
const CANAL_ALERTAS = 'alertas';

/**
 * Los módulos de notificaciones se cargan con require dentro de un try, no con import:
 * si a Expo Go le falta alguna pieza nativa (pasó con ExpoApplication), el import normal
 * tumbaba la app entera. Así la app abre igual, solo que sin avisos.
 */
function cargar<T>(nombre: string, cargarModulo: () => T): T | null {
  if (Platform.OS === 'web') return null;
  try {
    return cargarModulo();
  } catch (error) {
    console.warn(`${nombre} no está disponible en esta app:`, error);
    return null;
  }
}

/* eslint-disable @typescript-eslint/no-require-imports -- require a propósito, ver arriba */
const Notifications = cargar(
  'expo-notifications',
  () => require('expo-notifications') as typeof import('expo-notifications'),
);
const Device = cargar('expo-device', () => require('expo-device') as typeof import('expo-device'));
/* eslint-enable @typescript-eslint/no-require-imports */

Notifications?.setNotificationHandler({
  handleNotification: async () => ({
    shouldShowBanner: true,
    shouldShowList: true,
    shouldPlaySound: true,
    shouldSetBadge: false,
  }),
});

async function crearCanal(id: string, opciones: NotificationChannelInput) {
  if (!Notifications) return;
  try {
    await Notifications.setNotificationChannelAsync(id, opciones);
  } catch (error) {
    // Expo Go rechaza en algunos Android las opciones avanzadas del canal: se reintenta
    // solo con nombre e importancia para que los avisos sigan llegando.
    console.warn(`Canal "${id}" sin opciones avanzadas:`, error);
    try {
      await Notifications.setNotificationChannelAsync(id, {
        name: opciones.name,
        importance: opciones.importance,
      });
    } catch (otroError) {
      console.warn(`No se pudo crear el canal "${id}":`, otroError);
    }
  }
}

/** Crea los canales de Android y pide permiso. Devuelve si se pueden mostrar notificaciones. */
export async function prepararNotificaciones(): Promise<boolean> {
  if (!Notifications) return false;
  const { AndroidImportance, AndroidNotificationVisibility } = Notifications;
  if (Platform.OS === 'android') {
    // Android 13 exige crear los canales antes de pedir el permiso.
    await crearCanal(CANAL_PASTILLAS, {
      name: 'Recordatorio de pastillas',
      importance: AndroidImportance.MAX,
      vibrationPattern: [0, 500, 300, 500],
      lockscreenVisibility: AndroidNotificationVisibility.PUBLIC,
    });
    await crearCanal(CANAL_AGENDA, {
      name: 'Actividades del día',
      importance: AndroidImportance.HIGH,
    });
    await crearCanal(CANAL_ALERTAS, {
      name: 'Emergencias',
      importance: AndroidImportance.MAX,
      vibrationPattern: [0, 800, 400, 800, 400, 800],
      lockscreenVisibility: AndroidNotificationVisibility.PUBLIC,
    });
  }
  const actual = await Notifications.getPermissionsAsync();
  if (actual.granted) return true;
  return (await Notifications.requestPermissionsAsync()).granted;
}

const separarHora = (hora: string) => {
  const [hour, minute] = hora.split(':').map(Number);
  return { hour, minute };
};

export async function cancelarRecordatorios() {
  await Notifications?.cancelAllScheduledNotificationsAsync();
}

/** Vuelve a programar todas las alarmas de pastillas y actividades del celular del paciente. */
export async function programarRecordatorios(medicamentos: Medicamento[], eventos: Evento[]) {
  if (!Notifications) return;
  const { SchedulableTriggerInputTypes } = Notifications;
  await Notifications.cancelAllScheduledNotificationsAsync();

  for (const medicamento of medicamentos) {
    if (!medicamento.activo) continue;
    for (const hora of medicamento.horarios) {
      await Notifications.scheduleNotificationAsync({
        content: {
          title: '💊 Hora de tu pastilla',
          body: `${medicamento.nombre}: ${medicamento.dosis}`,
          data: { ruta: '/paciente/pastillas' },
          sound: 'default',
        },
        trigger: {
          type: SchedulableTriggerInputTypes.DAILY,
          ...separarHora(hora),
          channelId: CANAL_PASTILLAS,
          // Para medicinas conviene la alarma exacta, que Android no retrasa para ahorrar batería.
          delivery: 'alarmClock',
        },
      });
    }
  }

  const ahora = Date.now();
  for (const evento of eventos) {
    const content = {
      title: `📅 ${evento.titulo}`,
      body: `Es la hora: ${horaAmigable(evento.hora)}`,
      data: { ruta: '/paciente/mi-dia' },
    };
    const { hour, minute } = separarHora(evento.hora);
    if (evento.repetir === 'diario') {
      await Notifications.scheduleNotificationAsync({
        content,
        trigger: { type: SchedulableTriggerInputTypes.DAILY, hour, minute, channelId: CANAL_AGENDA },
      });
    } else if (evento.fecha) {
      const [anio, mes, dia] = evento.fecha.split('-').map(Number);
      const cuando = new Date(anio, mes - 1, dia, hour, minute);
      if (cuando.getTime() > ahora) {
        await Notifications.scheduleNotificationAsync({
          content,
          trigger: { type: SchedulableTriggerInputTypes.DATE, date: cuando, channelId: CANAL_AGENDA },
        });
      }
    }
  }
}

/** Notificación inmediata en este mismo celular. */
export async function avisoInmediato(titulo: string, cuerpo: string) {
  await Notifications?.scheduleNotificationAsync({
    content: { title: titulo, body: cuerpo, sound: 'default' },
    trigger: { channelId: CANAL_ALERTAS },
  });
}

/**
 * Token para recibir avisos push de otros celulares. Requiere una app compilada con EAS
 * (Expo Go en Android ya no recibe push) y EAS_PROJECT_ID en el .env.
 */
export async function obtenerTokenPush(): Promise<string | null> {
  if (!Notifications || !Device?.isDevice) return null;
  const projectId =
    Constants.expoConfig?.extra?.eas?.projectId ?? Constants.easConfig?.projectId;
  if (!projectId) return null;
  try {
    if (!(await prepararNotificaciones())) return null;
    return (await Notifications.getExpoPushTokenAsync({ projectId })).data;
  } catch (error) {
    console.warn('No se pudo obtener el token push:', error);
    return null;
  }
}

/** Envía un aviso push a los celulares de los cuidadores mediante el servicio gratuito de Expo. */
export async function enviarPush(
  tokens: string[],
  titulo: string,
  cuerpo: string,
  datos: Record<string, string>,
) {
  if (!tokens.length) return;
  await fetch('https://exp.host/--/api/v2/push/send', {
    method: 'POST',
    headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
    body: JSON.stringify(
      tokens.map((to) => ({
        to,
        title: titulo,
        body: cuerpo,
        data: datos,
        sound: 'default',
        priority: 'high',
        channelId: CANAL_ALERTAS,
      })),
    ),
  });
}

/** Al tocar una notificación que trae una ruta, abre esa pantalla. */
export function useAbrirDesdeNotificacion() {
  const router = useRouter();

  useEffect(() => {
    const modulo = Notifications;
    if (!modulo) return;
    const abrir = (respuesta: NotificationResponse | null) => {
      const ruta = respuesta?.notification.request.content.data?.ruta;
      if (typeof ruta === 'string') router.push(ruta);
    };
    // Si la app estaba cerrada, la notificación tocada llega como "última respuesta".
    modulo.getLastNotificationResponseAsync().then((respuesta) => {
      abrir(respuesta);
      if (respuesta) modulo.clearLastNotificationResponseAsync();
    });
    const suscripcion = modulo.addNotificationResponseReceivedListener(abrir);
    return () => suscripcion.remove();
  }, [router]);
}
````

### src/servicios/tareas.ts

````ts
import type { LocationObject } from 'expo-location';
import * as TaskManager from 'expo-task-manager';
import { Platform } from 'react-native';

import { VARIANTE } from '@/config';

import { TAREA_UBICACION, enviarUbicacion } from './ubicacion';

// Se define al cargar la app y no dentro de un componente: Android puede despertar la app
// en segundo plano solo para ejecutar esta tarea, sin abrir ninguna pantalla.
if (VARIANTE === 'paciente' && Platform.OS !== 'web') {
  try {
    TaskManager.defineTask<{ locations: LocationObject[] }>(TAREA_UBICACION, async ({ data, error }) => {
      if (error || !data?.locations?.length) return;
      await enviarUbicacion(data.locations[data.locations.length - 1], true);
    });
  } catch (error) {
    // Expo Go en Android no incluye TaskManager: ahí solo se comparte con la app abierta.
    console.warn('TaskManager no disponible:', error);
  }
}
````

### src/servicios/ubicacion.ts

````ts
import * as Battery from 'expo-battery';
import * as Location from 'expo-location';
import * as TaskManager from 'expo-task-manager';
import { Platform } from 'react-native';

import { pacienteDelDispositivo } from '@/datos/almacen';
import { asegurarSesionDispositivo, reportarUbicacion } from '@/datos/api';
import type { Ubicacion } from '@/tipos';

export const TAREA_UBICACION = 'memoria-ubicacion';

/**
 * segundo-plano: se comparte aunque la app esté cerrada (requiere app compilada).
 * primer-plano: solo mientras la app está abierta (por ejemplo en Expo Go).
 */
export type EstadoRastreo = 'inactivo' | 'segundo-plano' | 'primer-plano' | 'sin-permiso';

const aUbicacion = (posicion: Location.LocationObject): Ubicacion => ({
  lat: posicion.coords.latitude,
  lng: posicion.coords.longitude,
  precision: posicion.coords.accuracy ?? null,
  ts: posicion.timestamp,
});

let ultimoEnvio = 0;

/** Sube la posición y la batería del paciente. También la llama la tarea en segundo plano. */
export async function enviarUbicacion(posicion: Location.LocationObject, forzar = false) {
  if (!forzar && Date.now() - ultimoEnvio < 30000) return;
  const pacienteId = await pacienteDelDispositivo();
  if (!pacienteId) return;
  ultimoEnvio = Date.now();
  // En segundo plano la app puede arrancar sin sesión cargada todavía.
  await asegurarSesionDispositivo();
  const nivel = await Battery.getBatteryLevelAsync().catch(() => -1);
  await reportarUbicacion(pacienteId, aUbicacion(posicion), nivel >= 0 ? nivel : null);
}

export async function iniciarRastreo(): Promise<EstadoRastreo> {
  const permiso = await Location.requestForegroundPermissionsAsync();
  if (!permiso.granted) return 'sin-permiso';

  Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced })
    .then((posicion) => enviarUbicacion(posicion, true))
    .catch((error) => console.warn('No se pudo leer la ubicación:', error));

  if (Platform.OS === 'web') return 'primer-plano';
  try {
    if (!(await TaskManager.isAvailableAsync())) return 'primer-plano';
    const fondo = await Location.requestBackgroundPermissionsAsync();
    if (!fondo.granted) return 'primer-plano';
    if (!(await Location.hasStartedLocationUpdatesAsync(TAREA_UBICACION))) {
      await Location.startLocationUpdatesAsync(TAREA_UBICACION, {
        accuracy: Location.Accuracy.Balanced,
        timeInterval: 5 * 60000,
        distanceInterval: 50,
        pausesUpdatesAutomatically: false,
        showsBackgroundLocationIndicator: true,
        foregroundService: {
          notificationTitle: 'Memoria te acompaña',
          notificationBody: 'Tu familia puede ver dónde estás para cuidarte.',
          notificationColor: '#1E7B34',
          killServiceOnDestroy: false,
        },
      });
    }
    return 'segundo-plano';
  } catch (error) {
    console.warn('Ubicación en segundo plano no disponible:', error);
    return 'primer-plano';
  }
}

export async function detenerRastreo() {
  if (Platform.OS === 'web') return;
  try {
    if (await Location.hasStartedLocationUpdatesAsync(TAREA_UBICACION)) {
      await Location.stopLocationUpdatesAsync(TAREA_UBICACION);
    }
  } catch (error) {
    console.warn('No se pudo detener el rastreo:', error);
  }
}

/** Seguimiento mientras la app está abierta, cuando no hay rastreo en segundo plano. */
export function seguirEnPrimerPlano(): Promise<Location.LocationSubscription> {
  return Location.watchPositionAsync(
    { accuracy: Location.Accuracy.Balanced, timeInterval: 60000, distanceInterval: 30 },
    (posicion) => {
      enviarUbicacion(posicion).catch((error) => console.warn('No se pudo enviar la ubicación:', error));
    },
  );
}

/** Posición lo más precisa posible sin esperar más de unos segundos. */
export async function ubicacionActual(esperaMs = 6000): Promise<Ubicacion | null> {
  try {
    const precisa = await Promise.race([
      Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.High }),
      new Promise<null>((resolver) => setTimeout(() => resolver(null), esperaMs)),
    ]);
    const posicion = precisa ?? (await Location.getLastKnownPositionAsync());
    return posicion ? aUbicacion(posicion) : null;
  } catch {
    return null;
  }
}
````

### src/servicios/voz.ts

````ts
import * as Speech from 'expo-speech';

import { IDIOMA_VOZ } from '@/config';

/** Lee un texto en voz alta, un poco más lento de lo normal. Corta lo que se estuviera leyendo. */
export async function decir(texto: string) {
  await Speech.stop();
  Speech.speak(texto, { language: IDIOMA_VOZ, rate: 0.85 });
}

export function callar() {
  Speech.stop();
}
````

### src/utilidades/fechas.ts

````ts
import { MINUTOS_TOLERANCIA_PASTILLA } from '@/config';
import type { NombreIcono } from '@/tema';
import type { Evento, Medicamento, Toma } from '@/tipos';

// Nombres propios en lugar de Intl, que no siempre trae datos en español en Android.
const DIAS = ['domingo', 'lunes', 'martes', 'miércoles', 'jueves', 'viernes', 'sábado'];
const MESES = [
  'enero',
  'febrero',
  'marzo',
  'abril',
  'mayo',
  'junio',
  'julio',
  'agosto',
  'septiembre',
  'octubre',
  'noviembre',
  'diciembre',
];

const dosDigitos = (n: number) => String(n).padStart(2, '0');

const capitalizar = (texto: string) => texto.charAt(0).toUpperCase() + texto.slice(1);

/** "Martes 3 de noviembre" */
export function fechaLarga(fecha = new Date()): string {
  return capitalizar(`${DIAS[fecha.getDay()]} ${fecha.getDate()} de ${MESES[fecha.getMonth()]}`);
}

/** Día local en formato "AAAA-MM-DD". */
export function diaISO(fecha = new Date()): string {
  return `${fecha.getFullYear()}-${dosDigitos(fecha.getMonth() + 1)}-${dosDigitos(fecha.getDate())}`;
}

export function inicioDelDia(fecha = new Date()): number {
  return new Date(fecha.getFullYear(), fecha.getMonth(), fecha.getDate()).getTime();
}

export function horaDe(fecha = new Date()): string {
  return `${dosDigitos(fecha.getHours())}:${dosDigitos(fecha.getMinutes())}`;
}

export const HORA_VALIDA = /^([01]\d|2[0-3]):[0-5]\d$/;

/** Acepta "8:00", "0800" u "08:00" y devuelve "08:00"; null si no es una hora válida. */
export function normalizarHora(texto: string): string | null {
  const partes = texto.trim().match(/^(\d{1,2}):?(\d{2})$/);
  if (!partes) return null;
  const hora = `${partes[1].padStart(2, '0')}:${partes[2]}`;
  return HORA_VALIDA.test(hora) ? hora : null;
}

export function diaSiguiente(fecha = new Date()): string {
  return diaISO(new Date(fecha.getFullYear(), fecha.getMonth(), fecha.getDate() + 1));
}

/** "08:30" → 510 */
export function aMinutos(hora: string): number {
  const [h, m] = hora.split(':').map(Number);
  return h * 60 + m;
}

function parteDelDia(horas: number): 'madrugada' | 'mañana' | 'tarde' | 'noche' {
  if (horas < 5) return 'madrugada';
  if (horas < 12) return 'mañana';
  if (horas < 19) return 'tarde';
  return 'noche';
}

/** "14:30" → "2:30 de la tarde". Más fácil de entender que el formato de 24 horas. */
export function horaAmigable(hora: string): string {
  const [h, m] = hora.split(':').map(Number);
  const h12 = h % 12 === 0 ? 12 : h % 12;
  return `${h12}:${dosDigitos(m)} de la ${parteDelDia(h)}`;
}

/** "Son las 10 y 42 de la mañana", pensado para leerse en voz alta. */
export function horaHablada(fecha = new Date()): string {
  const h = fecha.getHours();
  const m = fecha.getMinutes();
  const h12 = h % 12 === 0 ? 12 : h % 12;
  const inicio = h12 === 1 ? 'Es la una' : `Son las ${h12}`;
  return `${inicio}${m ? ` y ${m}` : ''} de la ${parteDelDia(h)}`;
}

export function momentoDelDia(fecha = new Date()): { saludo: string; icono: NombreIcono } {
  const parte = parteDelDia(fecha.getHours());
  if (parte === 'mañana') return { saludo: 'Buenos días', icono: 'weather-sunny' };
  if (parte === 'tarde') return { saludo: 'Buenas tardes', icono: 'weather-partly-cloudy' };
  return { saludo: 'Buenas noches', icono: 'weather-night' };
}

/** "hace 5 minutos", "hace 2 horas" */
export function haceCuanto(ts: number, ahora = Date.now()): string {
  const minutos = Math.max(0, Math.round((ahora - ts) / 60000));
  if (minutos < 1) return 'justo ahora';
  if (minutos < 60) return `hace ${minutos} min`;
  const horas = Math.round(minutos / 60);
  if (horas < 24) return `hace ${horas} h`;
  const dias = Math.round(horas / 24);
  return `hace ${dias} ${dias === 1 ? 'día' : 'días'}`;
}

export function eventosDelDia(eventos: Evento[], fecha = new Date()): Evento[] {
  const dia = diaISO(fecha);
  return eventos
    .filter((e) => e.repetir === 'diario' || e.fecha === dia)
    .sort((a, b) => aMinutos(a.hora) - aMinutos(b.hora));
}

export type EstadoDosis = 'tomada' | 'pendiente' | 'toca' | 'olvidada';

export interface Dosis {
  medicamento: Medicamento;
  hora: string;
  estado: EstadoDosis;
  toma?: Toma;
}

export const idToma = (fecha: string, medicamentoId: string, hora: string) =>
  `${fecha}_${medicamentoId}_${hora.replace(':', '')}`;

/** Todas las dosis de hoy con su estado, ordenadas por hora. */
export function dosisDelDia(medicamentos: Medicamento[], tomas: Toma[], ahora = new Date()): Dosis[] {
  const dia = diaISO(ahora);
  const minutosAhora = ahora.getHours() * 60 + ahora.getMinutes();
  const tomasPorId = new Map(tomas.map((t) => [t.id, t]));
  const lista: Dosis[] = [];
  for (const medicamento of medicamentos) {
    if (!medicamento.activo) continue;
    for (const hora of medicamento.horarios) {
      const toma = tomasPorId.get(idToma(dia, medicamento.id, hora));
      const minutos = aMinutos(hora);
      let estado: EstadoDosis;
      if (toma) estado = 'tomada';
      else if (minutosAhora < minutos) estado = 'pendiente';
      else if (minutosAhora <= minutos + MINUTOS_TOLERANCIA_PASTILLA) estado = 'toca';
      else estado = 'olvidada';
      lista.push({ medicamento, hora, estado, toma });
    }
  }
  return lista.sort((a, b) => aMinutos(a.hora) - aMinutos(b.hora));
}
````

### src/utilidades/geo.ts

````ts
const RADIO_TIERRA_M = 6371000;

/** Distancia en metros entre dos coordenadas (fórmula del haversine). */
export function distanciaMetros(
  a: { lat: number; lng: number },
  b: { lat: number; lng: number },
): number {
  const rad = (grados: number) => (grados * Math.PI) / 180;
  const dLat = rad(b.lat - a.lat);
  const dLng = rad(b.lng - a.lng);
  const h =
    Math.sin(dLat / 2) ** 2 + Math.cos(rad(a.lat)) * Math.cos(rad(b.lat)) * Math.sin(dLng / 2) ** 2;
  return 2 * RADIO_TIERRA_M * Math.asin(Math.sqrt(h));
}

/** Abre Google Maps con la ruta para llegar hasta la persona. */
export function urlComoLlegar(lat: number, lng: number): string {
  return `https://www.google.com/maps/dir/?api=1&destination=${lat},${lng}`;
}

export function urlVerEnMapa(lat: number, lng: number): string {
  return `https://www.google.com/maps/search/?api=1&query=${lat},${lng}`;
}
````

### src/utilidades/qr.ts

````ts
import QRCode from 'qrcode';

/** Contenido del QR de un familiar. Solo lleva el identificador: los datos viven en la base protegida. */
export const qrDeFamiliar = (familiarId: string) => `memoria://paciente/familia/${familiarId}`;

/** Contenido del QR para vincular el celular del paciente. */
export const qrDeVinculo = (codigo: string) => `MEMORIA-VINCULAR:${codigo}`;

/** Lee un QR escaneado y devuelve el familiar o el código de vínculo que contiene. */
export function leerQR(
  contenido: string,
): { tipo: 'familiar'; id: string } | { tipo: 'vinculo'; codigo: string } | null {
  const familiar = contenido.match(/^memoria:\/\/paciente\/familia\/([\w-]+)$/);
  if (familiar) return { tipo: 'familiar', id: familiar[1] };
  const vinculo = contenido.match(/^MEMORIA-VINCULAR:([A-Z0-9]+)$/);
  if (vinculo) return { tipo: 'vinculo', codigo: vinculo[1] };
  return null;
}

/** Trazo SVG del QR: un cuadrito de 1×1 por cada módulo oscuro. */
export function trazoQR(contenido: string): { tamano: number; d: string } {
  const { size, data } = QRCode.create(contenido, { errorCorrectionLevel: 'M' }).modules;
  let d = '';
  for (let fila = 0; fila < size; fila++) {
    for (let col = 0; col < size; col++) {
      if (data[fila * size + col]) d += `M${col} ${fila}h1v1h-1z`;
    }
  }
  return { tamano: size, d };
}

/** El QR como texto SVG, para insertarlo en la hoja que se imprime. */
export function svgQR(contenido: string, pixeles: number): string {
  const { tamano, d } = trazoQR(contenido);
  const margen = 2;
  const total = tamano + margen * 2;
  return (
    `<svg xmlns="http://www.w3.org/2000/svg" width="${pixeles}" height="${pixeles}" ` +
    `viewBox="${-margen} ${-margen} ${total} ${total}" shape-rendering="crispEdges">` +
    `<rect x="${-margen}" y="${-margen}" width="${total}" height="${total}" fill="#fff"/>` +
    `<path d="${d}" fill="#000"/></svg>`
  );
}
````

### src/componentes/Avatar.tsx

````tsx
import { Image, StyleSheet, Text, View } from 'react-native';

const COLORES = ['#1F5FBF', '#6A3FA0', '#B04F00', '#1E7B34', '#AD1457', '#00796B'];

interface Props {
  nombre: string;
  foto?: string | null;
  tamano?: number;
  /** Las fotos grandes del paciente se ven mejor cuadradas con esquinas redondeadas. */
  cuadrado?: boolean;
}

/** Foto de la persona o, si no hay, sus iniciales sobre un color fijo según el nombre. */
export function Avatar({ nombre, foto, tamano = 56, cuadrado = false }: Props) {
  const forma = {
    width: tamano,
    height: tamano,
    borderRadius: cuadrado ? tamano * 0.12 : tamano / 2,
  };
  if (foto) {
    return <Image source={{ uri: foto }} style={forma} accessibilityLabel={`Foto de ${nombre}`} />;
  }
  const suma = [...nombre].reduce((total, letra) => total + letra.charCodeAt(0), 0);
  const iniciales = nombre
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((parte) => parte[0]?.toUpperCase())
    .join('');
  return (
    <View style={[forma, estilos.iniciales, { backgroundColor: COLORES[suma % COLORES.length] }]}>
      <Text style={[estilos.texto, { fontSize: tamano * 0.38 }]}>{iniciales || '?'}</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  iniciales: { alignItems: 'center', justifyContent: 'center' },
  texto: { color: '#FFFFFF', fontWeight: '700' },
});
````

### src/componentes/BannerDemo.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { StyleSheet, Text, View } from 'react-native';

import { MODO_DEMO } from '@/config';

/** Aviso visible mientras la app funciona con datos de ejemplo. */
export function BannerDemo() {
  if (!MODO_DEMO) return null;
  return (
    <View style={estilos.banner}>
      <MaterialCommunityIcons name="flask-outline" size={20} color="#5B4300" />
      <Text style={estilos.texto}>
        Modo demostración: datos de ejemplo que no se guardan. Configura Firebase para usarla de
        verdad.
      </Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  banner: {
    flexDirection: 'row',
    gap: 8,
    alignItems: 'center',
    backgroundColor: '#FFF4C2',
    borderColor: '#E9D27A',
    borderWidth: 1,
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 8,
  },
  texto: { flex: 1, color: '#5B4300', fontSize: 13 },
});
````

### src/componentes/Cargando.tsx

````tsx
import { ActivityIndicator, StyleSheet, View } from 'react-native';

export function Cargando({ fondo = '#FFFFFF' }: { fondo?: string }) {
  return (
    <View style={[estilos.centro, { backgroundColor: fondo }]}>
      <ActivityIndicator size="large" color="#1F5FBF" />
    </View>
  );
}

const estilos = StyleSheet.create({
  centro: { flex: 1, alignItems: 'center', justifyContent: 'center' },
});
````

### src/componentes/CodigoQR.tsx

````tsx
import { useMemo } from 'react';
import Svg, { Path, Rect } from 'react-native-svg';

import { trazoQR } from '@/utilidades/qr';

const MARGEN = 2;

export function CodigoQR({ valor, tamano = 220 }: { valor: string; tamano?: number }) {
  const { tamano: modulos, d } = useMemo(() => trazoQR(valor), [valor]);
  const total = modulos + MARGEN * 2;
  return (
    <Svg
      width={tamano}
      height={tamano}
      viewBox={`${-MARGEN} ${-MARGEN} ${total} ${total}`}
      accessibilityLabel="Código QR"
    >
      <Rect x={-MARGEN} y={-MARGEN} width={total} height={total} fill="#FFFFFF" />
      <Path d={d} fill="#000000" />
    </Svg>
  );
}
````

### src/componentes/EscanerQR.tsx

````tsx
import { CameraView, useCameraPermissions } from 'expo-camera';
import { useRef } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';

interface Props {
  onLeido: (contenido: string) => void;
  alto?: number;
  /** Textos y botón más grandes para la app del paciente. */
  grande?: boolean;
}

export function EscanerQR({ onLeido, alto = 320, grande = false }: Props) {
  const [permiso, pedirPermiso] = useCameraPermissions();
  // La cámara reporta el mismo código muchas veces por segundo: se atiende solo la primera.
  const ocupado = useRef(false);

  if (!permiso) return <View style={[estilos.marco, { height: alto }]} />;

  if (!permiso.granted) {
    return (
      <View style={[estilos.marco, estilos.sinPermiso, { height: alto }]}>
        <Text style={[estilos.aviso, grande && estilos.avisoGrande]}>
          Para leer el código hace falta usar la cámara.
        </Text>
        <Pressable
          onPress={pedirPermiso}
          accessibilityRole="button"
          style={[estilos.boton, grande && estilos.botonGrande]}
        >
          <Text style={[estilos.textoBoton, grande && estilos.textoBotonGrande]}>Permitir cámara</Text>
        </Pressable>
      </View>
    );
  }

  return (
    <View style={[estilos.marco, { height: alto }]}>
      <CameraView
        style={StyleSheet.absoluteFill}
        facing="back"
        barcodeScannerSettings={{ barcodeTypes: ['qr'] }}
        onBarcodeScanned={({ data }) => {
          if (ocupado.current) return;
          ocupado.current = true;
          onLeido(data);
          setTimeout(() => (ocupado.current = false), 2500);
        }}
      />
      <View style={estilos.mira} pointerEvents="none" />
    </View>
  );
}

const estilos = StyleSheet.create({
  marco: {
    borderRadius: 20,
    overflow: 'hidden',
    backgroundColor: '#222',
    alignItems: 'center',
    justifyContent: 'center',
  },
  sinPermiso: { padding: 20, gap: 16, backgroundColor: '#ECEFF3' },
  aviso: { fontSize: 16, color: '#14212B', textAlign: 'center' },
  avisoGrande: { fontSize: 24 },
  boton: { backgroundColor: '#1F5FBF', paddingVertical: 12, paddingHorizontal: 20, borderRadius: 12 },
  botonGrande: { paddingVertical: 20, paddingHorizontal: 28, borderRadius: 18 },
  textoBoton: { color: '#FFFFFF', fontSize: 16, fontWeight: '700' },
  textoBotonGrande: { fontSize: 24 },
  mira: {
    width: '62%',
    aspectRatio: 1,
    borderWidth: 4,
    borderColor: '#FFFFFF',
    borderRadius: 24,
    opacity: 0.85,
  },
});
````

### src/componentes/MapaPaciente.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import Constants, { ExecutionEnvironment } from 'expo-constants';
import { useEffect, useRef } from 'react';
import { Platform, StyleSheet, Text, View } from 'react-native';
import MapView, { Marker, Polyline, PROVIDER_GOOGLE } from 'react-native-maps';

import { cuidador as colores } from '@/tema';
import type { PuntoRecorrido, Ubicacion } from '@/tipos';

interface Props {
  nombre: string;
  ubicacion: Ubicacion;
  recorrido: PuntoRecorrido[];
}

const ZOOM = { latitudeDelta: 0.012, longitudeDelta: 0.012 };

// En Android el mapa es de Google y la app compilada necesita su propia clave
// (GOOGLE_MAPS_API_KEY); Expo Go trae la suya. Sin clave el mapa saldría en blanco.
const mapaDisponible =
  Platform.OS !== 'android' ||
  Constants.executionEnvironment === ExecutionEnvironment.StoreClient ||
  Constants.expoConfig?.extra?.mapaGoogleAndroid === true;

/** Mapa de Google (en Android) o Apple (en iPhone) con la posición actual y el recorrido de hoy. */
export function MapaPaciente({ nombre, ubicacion, recorrido }: Props) {
  const mapa = useRef<MapView>(null);

  // Sigue a la persona cuando llega una ubicación nueva.
  useEffect(() => {
    mapa.current?.animateToRegion({ latitude: ubicacion.lat, longitude: ubicacion.lng, ...ZOOM }, 600);
  }, [ubicacion.lat, ubicacion.lng]);

  if (!mapaDisponible) {
    return (
      <View style={estilos.sinMapa}>
        <MaterialCommunityIcons name="map-marker-radius" size={56} color={colores.primario} />
        <Text style={estilos.titulo}>{nombre} tiene ubicación</Text>
        <Text style={estilos.texto}>
          Toca “Abrir en Google Maps” o “Cómo llegar” para verla en el mapa.
        </Text>
      </View>
    );
  }

  return (
    <MapView
      ref={mapa}
      style={StyleSheet.absoluteFill}
      provider={Platform.OS === 'android' ? PROVIDER_GOOGLE : undefined}
      initialRegion={{ latitude: ubicacion.lat, longitude: ubicacion.lng, ...ZOOM }}
      showsCompass
      toolbarEnabled={false}
    >
      {recorrido.length > 1 && (
        <Polyline
          coordinates={recorrido.map((p) => ({ latitude: p.lat, longitude: p.lng }))}
          strokeColor="#1F5FBF"
          strokeWidth={4}
        />
      )}
      <Marker
        coordinate={{ latitude: ubicacion.lat, longitude: ubicacion.lng }}
        title={nombre}
        pinColor="#C62828"
      />
    </MapView>
  );
}

const estilos = StyleSheet.create({
  sinMapa: {
    position: 'absolute',
    top: 0,
    right: 0,
    bottom: 0,
    left: 0,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    padding: 24,
    paddingBottom: 180,
    backgroundColor: colores.primarioSuave,
  },
  titulo: { fontSize: 20, fontWeight: '800', color: colores.texto, textAlign: 'center' },
  texto: { fontSize: 15, color: colores.textoSuave, textAlign: 'center' },
});
````

### src/componentes/MapaPaciente.web.tsx

````tsx
import { StyleSheet, View } from 'react-native';

import type { PuntoRecorrido, Ubicacion } from '@/tipos';

interface Props {
  nombre: string;
  ubicacion: Ubicacion;
  recorrido: PuntoRecorrido[];
}

// react-native-maps no funciona en navegador: en la vista web se usa el mapa embebido de Google.
export function MapaPaciente({ ubicacion }: Props) {
  return (
    <View style={StyleSheet.absoluteFill}>
      <iframe
        title="Ubicación"
        src={`https://maps.google.com/maps?q=${ubicacion.lat},${ubicacion.lng}&z=16&output=embed`}
        style={{ border: 0, width: '100%', height: '100%' }}
      />
    </View>
  );
}
````

### src/app/_layout.tsx

````tsx
import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { VARIANTE } from '@/config';

// Cada variante solo puede abrir su propia parte: la app del paciente nunca muestra
// las pantallas del cuidador y viceversa.
export default function LayoutRaiz() {
  return (
    <SafeAreaProvider>
      <StatusBar style="dark" />
      <Stack screenOptions={{ headerShown: false }}>
        <Stack.Screen name="index" />
        <Stack.Protected guard={VARIANTE === 'paciente'}>
          <Stack.Screen name="paciente" />
        </Stack.Protected>
        <Stack.Protected guard={VARIANTE === 'cuidador'}>
          <Stack.Screen name="cuidador" />
        </Stack.Protected>
      </Stack>
    </SafeAreaProvider>
  );
}
````

### src/app/index.tsx

````tsx
import { Redirect } from 'expo-router';

import { VARIANTE } from '@/config';

export default function Entrada() {
  return <Redirect href={VARIANTE === 'cuidador' ? '/cuidador' : '/paciente'} />;
}
````

---

## 3. App del paciente: "Memoria"

Pantallas de src/app/paciente y sus componentes grandes y simples.

### src/app/paciente/ajustes.tsx

````tsx
import { Alert, Platform, StyleSheet, Text } from 'react-native';

import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { MODO_DEMO } from '@/config';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { avisoInmediato } from '@/servicios/notificaciones';
import type { EstadoRastreo } from '@/servicios/ubicacion';
import { paciente as colores } from '@/tema';

const TEXTO_RASTREO: Record<EstadoRastreo, string> = {
  'segundo-plano': 'La ubicación se comparte siempre, aunque la app esté cerrada.',
  'primer-plano':
    'La ubicación solo se comparte con la app abierta. Para compartirla siempre, instala la app compilada (no Expo Go) y permite la ubicación "Todo el tiempo".',
  'sin-permiso': 'No hay permiso de ubicación. Toca "Activar ubicación".',
  inactivo: 'La ubicación todavía no se ha activado.',
};

/**
 * Ajustes para el cuidador. Se abren manteniendo presionada la fecha 3 segundos,
 * para que la persona no llegue aquí por accidente.
 */
export default function Ajustes() {
  const { paciente, rastreo, activarRastreo, desvincular } = useSesionPaciente();

  const confirmarDesvincular = () => {
    const mensaje = 'Este celular dejará de compartir la ubicación y de recibir la agenda.';
    if (Platform.OS === 'web') {
      desvincular();
      return;
    }
    Alert.alert('¿Desvincular este celular?', mensaje, [
      { text: 'Cancelar', style: 'cancel' },
      { text: 'Desvincular', style: 'destructive', onPress: desvincular },
    ]);
  };

  return (
    <Pantalla titulo="Ajustes">
      <Tarjeta>
        <Text style={estilos.etiqueta}>Celular de</Text>
        <Text style={estilos.valor}>{paciente?.nombre ?? '—'}</Text>
        {MODO_DEMO && <Text style={estilos.nota}>Modo demostración</Text>}
      </Tarjeta>
      <Tarjeta>
        <Text style={estilos.etiqueta}>Ubicación</Text>
        <Text style={estilos.nota}>{TEXTO_RASTREO[rastreo]}</Text>
        {rastreo !== 'segundo-plano' && (
          <BotonAccion
            etiqueta="Activar ubicación"
            icono="crosshairs-gps"
            color={colores.familia}
            onPress={activarRastreo}
          />
        )}
      </Tarjeta>
      <BotonAccion
        etiqueta="Probar recordatorio"
        icono="bell-ring"
        color={colores.pastillas}
        contorno
        onPress={() => avisoInmediato('💊 Prueba de recordatorio', 'Así se verán los avisos de pastillas.')}
      />
      <BotonAccion
        etiqueta="Desvincular este celular"
        icono="link-variant-off"
        color={colores.sos}
        contorno
        onPress={confirmarDesvincular}
      />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  etiqueta: { fontSize: 20, color: colores.textoSuave, fontWeight: '600' },
  valor: { fontSize: 30, fontWeight: '800', color: colores.texto },
  nota: { fontSize: 20, lineHeight: 28, color: colores.texto },
});
````

### src/app/paciente/ayuda.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { ActivityIndicator, StyleSheet, Text } from 'react-native';

import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { NUMERO_EMERGENCIA } from '@/config';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { pedirAyuda } from '@/servicios/emergencia';
import { llamar } from '@/servicios/llamadas';
import { decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';

type Estado = 'enviando' | 'enviado' | 'error';

/** Se abre al soltar el botón de emergencia: avisa a la familia y ofrece llamar. */
export default function Ayuda() {
  const router = useRouter();
  const { paciente, pacienteId } = useSesionPaciente();
  const [estado, setEstado] = useState<Estado>('enviando');
  const iniciado = useRef(false);
  const contacto = paciente?.contactoPrincipal;
  const numeroEmergencia = paciente?.numeroEmergencia || NUMERO_EMERGENCIA;

  useEffect(() => {
    if (iniciado.current || !paciente || !pacienteId) return;
    iniciado.current = true;
    decir('No te preocupes. Estoy avisando a tu familia.');
    pedirAyuda(pacienteId, paciente)
      .then(() => {
        setEstado('enviado');
        decir('Tu familia ya sabe que necesitas ayuda.');
        // Abre el marcador con el número listo; la persona solo tiene que tocar llamar.
        if (contacto?.telefono) setTimeout(() => llamar(contacto.telefono), 2500);
      })
      .catch((error) => {
        console.warn('No se pudo enviar la alerta:', error);
        setEstado('error');
        decir('No pude avisar por internet. Toca el botón verde para llamar.');
      });
  }, [paciente, pacienteId, contacto]);

  return (
    <Pantalla volver={false}>
      <Tarjeta color={estado === 'error' ? colores.sos : colores.exito} estilo={estilos.centro}>
        {estado === 'enviando' ? (
          <ActivityIndicator size="large" color={colores.sos} />
        ) : (
          <MaterialCommunityIcons
            name={estado === 'enviado' ? 'check-circle' : 'wifi-off'}
            size={80}
            color={estado === 'enviado' ? colores.exito : colores.sos}
          />
        )}
        <Text style={estilos.titulo}>
          {estado === 'enviando' && 'Avisando a tu familia…'}
          {estado === 'enviado' && 'Tu familia ya sabe que necesitas ayuda'}
          {estado === 'error' && 'No se pudo avisar por internet'}
        </Text>
        <Text style={estilos.texto}>Quédate donde estás. Ya vienen a ayudarte.</Text>
      </Tarjeta>

      {!!contacto?.telefono && (
        <BotonAccion
          etiqueta={`Llamar a ${contacto.nombre}`}
          icono="phone"
          color={colores.llamar}
          onPress={() => llamar(contacto.telefono)}
        />
      )}
      <BotonAccion
        etiqueta={`Llamar al ${numeroEmergencia}`}
        icono="ambulance"
        color={colores.sos}
        contorno
        onPress={() => llamar(numeroEmergencia)}
      />
      <BotonAccion
        etiqueta="Volver al inicio"
        icono="home"
        color={colores.textoSuave}
        contorno
        onPress={() => router.replace('/paciente')}
      />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  centro: { alignItems: 'center', paddingVertical: 28 },
  titulo: { fontSize: 32, fontWeight: '900', color: colores.texto, textAlign: 'center' },
  texto: { fontSize: 24, color: colores.textoSuave, textAlign: 'center' },
});
````

### src/app/paciente/escanear.tsx

````tsx
import { useRouter } from 'expo-router';
import { StyleSheet, Text } from 'react-native';

import { EscanerQR } from '@/componentes/EscanerQR';
import { Pantalla } from '@/componentes/paciente/Pantalla';
import { decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';
import { leerQR } from '@/utilidades/qr';

export default function Escanear() {
  const router = useRouter();

  const alLeer = (contenido: string) => {
    const qr = leerQR(contenido);
    if (qr?.tipo === 'familiar') router.replace(`/paciente/familia/${qr.id}`);
    else decir('Ese código no es de tu familia. Prueba con otro.');
  };

  return (
    <Pantalla titulo="¿Quién es?">
      <Text style={estilos.instruccion}>
        Apunta la cámara al código que está junto a la foto.
      </Text>
      <EscanerQR onLeido={alLeer} alto={380} grande />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  instruccion: { fontSize: 26, lineHeight: 34, color: colores.texto },
});
````

### src/app/paciente/familia/index.tsx

````tsx
import { useRouter } from 'expo-router';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { paciente as colores } from '@/tema';
import type { Familiar } from '@/tipos';

export default function MiFamilia() {
  const router = useRouter();
  const { pacienteId } = useSesionPaciente();
  const { datos: familiares, cargando } = useColeccion<Familiar>(
    pacienteId ? rutas.familiares(pacienteId) : null,
    { ordenarPor: 'nombre' },
  );

  return (
    <Pantalla titulo="Mi familia">
      <BotonAccion
        etiqueta="Escanear un código"
        icono="qrcode-scan"
        color={colores.familia}
        onPress={() => router.push('/paciente/escanear')}
      />
      {!cargando && familiares.length === 0 && (
        <Tarjeta>
          <Text style={estilos.vacio}>Tu familia todavía no ha agregado fotos.</Text>
        </Tarjeta>
      )}
      <View style={estilos.cuadricula}>
        {familiares.map((familiar) => (
          <Pressable
            key={familiar.id}
            onPress={() => router.push(`/paciente/familia/${familiar.id}`)}
            accessibilityRole="button"
            accessibilityLabel={`${familiar.nombre}, ${familiar.parentesco}`}
            style={({ pressed }) => [estilos.persona, pressed && estilos.presionado]}
          >
            <Avatar nombre={familiar.nombre} foto={familiar.foto} tamano={130} cuadrado />
            <Text style={estilos.nombre} numberOfLines={1}>
              {familiar.nombre}
            </Text>
            {!!familiar.parentesco && <Text style={estilos.parentesco}>{familiar.parentesco}</Text>}
          </Pressable>
        ))}
      </View>
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  vacio: { fontSize: 24, color: colores.textoSuave, textAlign: 'center' },
  cuadricula: { flexDirection: 'row', flexWrap: 'wrap', gap: 14 },
  persona: {
    flexBasis: '47%',
    alignItems: 'center',
    gap: 6,
    padding: 14,
    borderRadius: 24,
    borderWidth: 2,
    borderColor: colores.borde,
    backgroundColor: colores.tarjeta,
  },
  presionado: { opacity: 0.75 },
  nombre: { fontSize: 28, fontWeight: '800', color: colores.texto },
  parentesco: { fontSize: 22, color: colores.textoSuave },
});
````

### src/app/paciente/familia/[id].tsx

````tsx
import { useLocalSearchParams } from 'expo-router';
import { useEffect } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { llamar } from '@/servicios/llamadas';
import { callar, decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';
import type { Familiar } from '@/tipos';

function descripcion(familiar: Familiar): string {
  return [
    `Se llama ${familiar.nombre}.`,
    familiar.parentesco && `Es tu ${familiar.parentesco.toLowerCase()}.`,
    familiar.edad && `Tiene ${familiar.edad} años.`,
    familiar.notas,
  ]
    .filter(Boolean)
    .join(' ');
}

/** Ficha de un familiar: se abre al tocar su foto o al escanear su código QR, y se lee en voz alta. */
export default function FichaFamiliar() {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { pacienteId } = useSesionPaciente();
  const { datos: familiar, cargando } = useDocumento<Familiar>(
    pacienteId && id ? `${rutas.familiares(pacienteId)}/${id}` : null,
  );

  const texto = familiar ? descripcion(familiar) : '';
  useEffect(() => {
    if (texto) decir(texto);
    return () => callar();
  }, [texto]);

  if (cargando) return <Pantalla>{null}</Pantalla>;

  if (!familiar) {
    return (
      <Pantalla titulo="No encontré a esta persona">
        <Tarjeta>
          <Text style={estilos.texto}>
            Este código no es de tu familia. Pide ayuda a alguien de confianza.
          </Text>
        </Tarjeta>
      </Pantalla>
    );
  }

  return (
    <Pantalla>
      <View style={estilos.foto}>
        <Avatar nombre={familiar.nombre} foto={familiar.foto} tamano={260} cuadrado />
      </View>
      <View style={estilos.centro}>
        <Text style={estilos.etiqueta}>Se llama</Text>
        <Text style={estilos.nombre}>{familiar.nombre}</Text>
        {!!familiar.parentesco && (
          <Text style={estilos.parentesco}>Es tu {familiar.parentesco.toLowerCase()}</Text>
        )}
        {!!familiar.edad && <Text style={estilos.edad}>Tiene {familiar.edad} años</Text>}
      </View>
      {!!familiar.notas && (
        <Tarjeta>
          <Text style={estilos.texto}>{familiar.notas}</Text>
        </Tarjeta>
      )}
      <BotonAccion
        etiqueta="Escuchar otra vez"
        icono="volume-high"
        color={colores.familia}
        contorno
        onPress={() => decir(texto)}
      />
      {!!familiar.telefono && (
        <BotonAccion
          etiqueta={`Llamar a ${familiar.nombre}`}
          icono="phone"
          color={colores.llamar}
          onPress={() => llamar(familiar.telefono!)}
        />
      )}
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  foto: { alignItems: 'center' },
  centro: { alignItems: 'center', gap: 4 },
  etiqueta: { fontSize: 24, color: colores.textoSuave },
  nombre: { fontSize: 52, fontWeight: '900', color: colores.texto, textAlign: 'center' },
  parentesco: { fontSize: 32, fontWeight: '700', color: colores.familia, textAlign: 'center' },
  edad: { fontSize: 26, color: colores.texto },
  texto: { fontSize: 26, lineHeight: 36, color: colores.texto },
});
````

### src/app/paciente/index.tsx

````tsx
import { useRouter } from 'expo-router';
import { ScrollView, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { BannerDemo } from '@/componentes/BannerDemo';
import { BotonAccion, BotonGrande } from '@/componentes/paciente/Botones';
import { BotonSOS } from '@/componentes/paciente/BotonSOS';
import { EncabezadoFecha } from '@/componentes/paciente/EncabezadoFecha';
import { Tarjeta } from '@/componentes/paciente/Pantalla';
import { rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { llamar } from '@/servicios/llamadas';
import { useAbrirDesdeNotificacion } from '@/servicios/notificaciones';
import { paciente as colores } from '@/tema';
import type { Medicamento, Toma } from '@/tipos';
import { dosisDelDia, inicioDelDia } from '@/utilidades/fechas';

export default function InicioPaciente() {
  const router = useRouter();
  const margen = useSafeAreaInsets();
  const { paciente, pacienteId, desvincular } = useSesionPaciente();
  const ahora = useAhora();
  useAbrirDesdeNotificacion();

  const { datos: medicamentos } = useColeccion<Medicamento>(
    pacienteId ? rutas.medicamentos(pacienteId) : null,
  );
  const { datos: tomas } = useColeccion<Toma>(pacienteId ? rutas.tomas(pacienteId) : null, {
    desde: { campo: 'tomadaEn', valor: inicioDelDia(ahora) },
  });
  const pendientes = dosisDelDia(medicamentos, tomas, ahora).filter(
    (d) => d.estado === 'toca' || d.estado === 'olvidada',
  ).length;

  if (!paciente) {
    // El cuidador desvinculó este celular o se borró el perfil.
    return (
      <View style={[estilos.fondo, estilos.centro, { paddingTop: margen.top }]}>
        <Tarjeta>
          <Text style={estilos.aviso}>Este celular ya no está conectado con la familia.</Text>
          <BotonAccion etiqueta="Conectar otra vez" icono="link-variant" onPress={desvincular} />
        </Tarjeta>
      </View>
    );
  }

  const contacto = paciente.contactoPrincipal;
  return (
    <ScrollView
      style={estilos.fondo}
      contentContainerStyle={[
        estilos.contenido,
        { paddingTop: margen.top + 12, paddingBottom: margen.bottom + 24 },
      ]}
    >
      <BannerDemo />
      <EncabezadoFecha nombre={paciente.nombre} onAjustes={() => router.push('/paciente/ajustes')} />
      <View style={estilos.cuadricula}>
        <BotonGrande
          etiqueta="Mi familia"
          icono="account-group"
          color={colores.familia}
          onPress={() => router.push('/paciente/familia')}
        />
        <BotonGrande
          etiqueta="Mis pastillas"
          icono="pill"
          color={colores.pastillas}
          insignia={pendientes}
          onPress={() => router.push('/paciente/pastillas')}
        />
        <BotonGrande
          etiqueta="Mi día"
          icono="calendar-today"
          color={colores.dia}
          onPress={() => router.push('/paciente/mi-dia')}
        />
        {contacto?.telefono ? (
          <BotonGrande
            etiqueta={`Llamar a ${contacto.nombre}`}
            icono="phone"
            color={colores.llamar}
            onPress={() => llamar(contacto.telefono)}
          />
        ) : (
          <BotonGrande
            etiqueta="¿Quién es?"
            icono="qrcode-scan"
            color={colores.llamar}
            onPress={() => router.push('/paciente/escanear')}
          />
        )}
      </View>
      <BotonSOS onActivar={() => router.push('/paciente/ayuda')} />
    </ScrollView>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: colores.fondo },
  centro: { justifyContent: 'center', padding: 20 },
  contenido: { paddingHorizontal: 16, gap: 16 },
  cuadricula: { flexDirection: 'row', flexWrap: 'wrap', gap: 14 },
  aviso: { fontSize: 28, fontWeight: '700', color: colores.texto, textAlign: 'center' },
});
````

### src/app/paciente/mi-dia.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useEffect } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { callar, decir } from '@/servicios/voz';
import { ICONOS_EVENTO, paciente as colores } from '@/tema';
import type { Evento } from '@/tipos';
import { aMinutos, eventosDelDia, fechaLarga, horaAmigable } from '@/utilidades/fechas';

// Una actividad sigue contando como "lo que sigue" hasta 30 minutos después de su hora.
const MINUTOS_EN_CURSO = 30;

export default function MiDia() {
  const { pacienteId } = useSesionPaciente();
  const ahora = useAhora();
  const { datos, cargando } = useColeccion<Evento>(pacienteId ? rutas.agenda(pacienteId) : null);
  const eventos = eventosDelDia(datos, ahora);
  const minutosAhora = ahora.getHours() * 60 + ahora.getMinutes();
  const siguiente = eventos.find((e) => aMinutos(e.hora) + MINUTOS_EN_CURSO >= minutosAhora);

  useEffect(() => {
    if (cargando) return;
    decir(
      siguiente
        ? `Lo que sigue: ${siguiente.titulo}, a las ${horaAmigable(siguiente.hora)}.`
        : 'Ya terminaron las actividades de hoy.',
    );
    return () => callar();
    // Solo una vez, cuando terminan de cargar los datos.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cargando]);

  return (
    <Pantalla titulo="Mi día">
      <Text style={estilos.fecha}>{fechaLarga(ahora)}</Text>
      {!cargando && eventos.length === 0 && (
        <Tarjeta>
          <Text style={estilos.vacio}>Hoy no hay actividades anotadas.</Text>
        </Tarjeta>
      )}
      {eventos.map((evento) => {
        const esSiguiente = evento.id === siguiente?.id;
        const yaPaso = aMinutos(evento.hora) + MINUTOS_EN_CURSO < minutosAhora;
        return (
          <Tarjeta
            key={evento.id}
            color={esSiguiente ? colores.dia : undefined}
            estilo={yaPaso ? estilos.pasada : undefined}
          >
            {esSiguiente && <Text style={estilos.sigue}>LO QUE SIGUE</Text>}
            <View style={estilos.fila}>
              <MaterialCommunityIcons
                name={ICONOS_EVENTO[evento.icono]?.icono ?? 'calendar-star'}
                size={52}
                color={esSiguiente ? colores.dia : colores.textoSuave}
              />
              <View style={estilos.textos}>
                <Text style={estilos.hora}>{horaAmigable(evento.hora)}</Text>
                <Text style={estilos.titulo}>{evento.titulo}</Text>
                {!!evento.notas && <Text style={estilos.notas}>{evento.notas}</Text>}
              </View>
              {yaPaso && <MaterialCommunityIcons name="check" size={36} color={colores.exito} />}
            </View>
          </Tarjeta>
        );
      })}
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  fecha: { fontSize: 26, fontWeight: '700', color: colores.textoSuave, marginTop: -8 },
  vacio: { fontSize: 24, color: colores.textoSuave, textAlign: 'center' },
  pasada: { opacity: 0.55 },
  sigue: { fontSize: 18, fontWeight: '900', color: colores.dia, letterSpacing: 1 },
  fila: { flexDirection: 'row', alignItems: 'center', gap: 16 },
  textos: { flex: 1 },
  hora: { fontSize: 22, fontWeight: '700', color: colores.textoSuave },
  titulo: { fontSize: 30, fontWeight: '800', color: colores.texto },
  notas: { fontSize: 20, color: colores.textoSuave },
});
````

### src/app/paciente/pastillas.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import * as Haptics from 'expo-haptics';
import { useEffect } from 'react';
import { Image, StyleSheet, Text, View } from 'react-native';

import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { registrarToma, rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { callar, decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';
import type { Medicamento, Toma } from '@/tipos';
import { dosisDelDia, horaAmigable, horaDe, inicioDelDia, type Dosis } from '@/utilidades/fechas';

export default function MisPastillas() {
  const { pacienteId } = useSesionPaciente();
  const ahora = useAhora();
  const medicamentos = useColeccion<Medicamento>(pacienteId ? rutas.medicamentos(pacienteId) : null);
  const tomas = useColeccion<Toma>(pacienteId ? rutas.tomas(pacienteId) : null, {
    desde: { campo: 'tomadaEn', valor: inicioDelDia(ahora) },
  });
  const cargando = medicamentos.cargando || tomas.cargando;
  const dosis = dosisDelDia(medicamentos.datos, tomas.datos, ahora);
  const porTomar = dosis.filter((d) => d.estado === 'toca' || d.estado === 'olvidada');

  // Al entrar se dice en voz alta qué toca tomar ahora.
  useEffect(() => {
    if (cargando) return;
    decir(
      porTomar.length
        ? `Te toca tomar ${porTomar.map((d) => d.medicamento.nombre).join(' y ')}.`
        : 'No tienes pastillas pendientes ahora.',
    );
    return () => callar();
    // Solo una vez, cuando terminan de cargar los datos.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [cargando]);

  const tomar = async (d: Dosis) => {
    if (!pacienteId) return;
    await registrarToma(pacienteId, d.medicamento.id, d.hora);
    Haptics.notificationAsync(Haptics.NotificationFeedbackType.Success).catch(() => {});
    decir('Muy bien. Ya quedó anotado.');
  };

  return (
    <Pantalla titulo="Mis pastillas">
      {!cargando && porTomar.length === 0 && (
        <Tarjeta color={colores.exito}>
          <View style={estilos.fila}>
            <MaterialCommunityIcons name="check-circle" size={48} color={colores.exito} />
            <Text style={estilos.mensaje}>No tienes pastillas pendientes ahora.</Text>
          </View>
        </Tarjeta>
      )}
      {!cargando && dosis.length === 0 && (
        <Text style={estilos.nota}>Tu familia todavía no ha anotado medicinas.</Text>
      )}
      {dosis.map((d) => (
        <TarjetaDosis key={`${d.medicamento.id}-${d.hora}`} dosis={d} onTomar={() => tomar(d)} />
      ))}
    </Pantalla>
  );
}

function TarjetaDosis({ dosis, onTomar }: { dosis: Dosis; onTomar: () => void }) {
  const { medicamento, hora, estado, toma } = dosis;
  const resaltar = estado === 'toca' || estado === 'olvidada';
  return (
    <Tarjeta
      color={resaltar ? colores.pastillas : undefined}
      estilo={estado === 'tomada' || estado === 'pendiente' ? estilos.apagada : undefined}
    >
      <View style={estilos.fila}>
        {medicamento.foto ? (
          <Image source={{ uri: medicamento.foto }} style={estilos.foto} />
        ) : (
          <View style={[estilos.foto, estilos.sinFoto]}>
            <MaterialCommunityIcons name="pill" size={52} color={colores.pastillas} />
          </View>
        )}
        <View style={estilos.textos}>
          <Text style={estilos.nombre}>{medicamento.nombre}</Text>
          <Text style={estilos.detalle}>{medicamento.dosis}</Text>
          <Text style={estilos.detalle}>{horaAmigable(hora)}</Text>
        </View>
      </View>
      {!!medicamento.indicaciones && <Text style={estilos.detalle}>{medicamento.indicaciones}</Text>}

      {estado === 'tomada' && toma && (
        <View style={estilos.fila}>
          <MaterialCommunityIcons name="check-circle" size={34} color={colores.exito} />
          <Text style={[estilos.estado, { color: colores.exito }]}>
            Ya la tomaste ({horaAmigable(horaDe(new Date(toma.tomadaEn)))})
          </Text>
        </View>
      )}
      {estado === 'pendiente' && <Text style={estilos.estado}>Todavía no es hora</Text>}
      {estado === 'olvidada' && (
        <Text style={[estilos.estado, { color: colores.dia }]}>Ya pasó la hora</Text>
      )}
      {resaltar && (
        <BotonAccion
          etiqueta="Ya me la tomé"
          icono="check-bold"
          color={colores.exito}
          onPress={onTomar}
        />
      )}
    </Tarjeta>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  mensaje: { flex: 1, fontSize: 26, fontWeight: '700', color: colores.texto },
  nota: { fontSize: 22, color: colores.textoSuave, textAlign: 'center' },
  apagada: { opacity: 0.7 },
  foto: { width: 96, height: 96, borderRadius: 18 },
  sinFoto: { backgroundColor: '#F1EAF8', alignItems: 'center', justifyContent: 'center' },
  textos: { flex: 1, gap: 2 },
  nombre: { fontSize: 30, fontWeight: '800', color: colores.texto },
  detalle: { fontSize: 22, color: colores.textoSuave },
  estado: { fontSize: 24, fontWeight: '700', color: colores.textoSuave, flexShrink: 1 },
});
````

### src/app/paciente/vincular.tsx

````tsx
import { useState } from 'react';
import { StyleSheet, Text, TextInput } from 'react-native';

import { EscanerQR } from '@/componentes/EscanerQR';
import { BotonAccion } from '@/componentes/paciente/Botones';
import { Pantalla, Tarjeta } from '@/componentes/paciente/Pantalla';
import { useSesionPaciente } from '@/datos/sesion-paciente';
import { paciente as colores } from '@/tema';
import { leerQR } from '@/utilidades/qr';

/** Primera configuración del celular del paciente. La hace un familiar, una sola vez. */
export default function Vincular() {
  const { vincular } = useSesionPaciente();
  const [codigo, setCodigo] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const enviar = async (valor: string) => {
    if (enviando) return;
    setEnviando(true);
    setError(null);
    try {
      // Al vincularse, el layout cambia solo a la pantalla de inicio.
      await vincular(valor);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo vincular.');
      setEnviando(false);
    }
  };

  return (
    <Pantalla titulo="Bienvenido a Memoria" volver={false}>
      <Tarjeta>
        <Text style={estilos.paso}>Este paso lo hace un familiar:</Text>
        <Text style={estilos.texto}>
          1. En la app Memoria Cuidador, entra a Más → Celular del paciente.
        </Text>
        <Text style={estilos.texto}>2. Apunta esta cámara al código que aparece ahí.</Text>
      </Tarjeta>
      <EscanerQR
        alto={300}
        grande
        onLeido={(contenido) => {
          const qr = leerQR(contenido);
          if (qr?.tipo === 'vinculo') enviar(qr.codigo);
          else setError('Ese no es un código para vincular.');
        }}
      />
      <Text style={estilos.texto}>O escribe el código de 6 letras:</Text>
      <TextInput
        value={codigo}
        onChangeText={(texto) => setCodigo(texto.toUpperCase())}
        autoCapitalize="characters"
        autoCorrect={false}
        maxLength={6}
        placeholder="ABC234"
        placeholderTextColor="#B5AA98"
        style={estilos.campo}
        accessibilityLabel="Código de vinculación"
      />
      {error && <Text style={estilos.error}>{error}</Text>}
      <BotonAccion
        etiqueta={enviando ? 'Vinculando…' : 'Vincular'}
        icono="link-variant"
        color={colores.familia}
        desactivado={enviando || codigo.length < 6}
        onPress={() => enviar(codigo)}
      />
    </Pantalla>
  );
}

const estilos = StyleSheet.create({
  paso: { fontSize: 22, fontWeight: '800', color: colores.texto },
  texto: { fontSize: 22, lineHeight: 30, color: colores.texto },
  campo: {
    fontSize: 40,
    fontWeight: '800',
    letterSpacing: 8,
    textAlign: 'center',
    color: colores.texto,
    backgroundColor: colores.tarjeta,
    borderWidth: 3,
    borderColor: colores.borde,
    borderRadius: 18,
    paddingVertical: 14,
  },
  error: { fontSize: 22, fontWeight: '700', color: colores.sos },
});
````

### src/app/paciente/_layout.tsx

````tsx
import { Stack } from 'expo-router';
import { useEffect } from 'react';

import { Cargando } from '@/componentes/Cargando';
import { SesionPacienteProvider, useSesionPaciente } from '@/datos/sesion-paciente';
import { prepararNotificaciones } from '@/servicios/notificaciones';
import { paciente as colores } from '@/tema';

export default function LayoutPaciente() {
  return (
    <SesionPacienteProvider>
      <NavegacionPaciente />
    </SesionPacienteProvider>
  );
}

function NavegacionPaciente() {
  const { cargando, pacienteId } = useSesionPaciente();

  useEffect(() => {
    prepararNotificaciones().catch((error) => console.warn('Notificaciones no disponibles:', error));
  }, []);

  if (cargando) return <Cargando fondo={colores.fondo} />;

  // Hasta que un cuidador vincula este celular solo se ve la pantalla de vinculación.
  const vinculado = !!pacienteId;
  return (
    <Stack screenOptions={{ headerShown: false, contentStyle: { backgroundColor: colores.fondo } }}>
      <Stack.Protected guard={vinculado}>
        <Stack.Screen name="index" />
        <Stack.Screen name="familia/index" />
        <Stack.Screen name="familia/[id]" />
        <Stack.Screen name="pastillas" />
        <Stack.Screen name="mi-dia" />
        <Stack.Screen name="escanear" />
        <Stack.Screen name="ayuda" options={{ gestureEnabled: false }} />
        <Stack.Screen name="ajustes" />
      </Stack.Protected>
      <Stack.Protected guard={!vinculado}>
        <Stack.Screen name="vincular" />
      </Stack.Protected>
    </Stack>
  );
}
````

### src/componentes/paciente/Botones.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import * as Haptics from 'expo-haptics';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { paciente as colores, type NombreIcono } from '@/tema';

const vibrar = () => Haptics.selectionAsync().catch(() => {});

interface PropsBotonGrande {
  etiqueta: string;
  icono: NombreIcono;
  color: string;
  onPress: () => void;
  /** Número pequeño en la esquina, por ejemplo pastillas pendientes. */
  insignia?: number;
}

/** Botón cuadrado de la pantalla de inicio: ícono enorme y texto corto. */
export function BotonGrande({ etiqueta, icono, color, onPress, insignia }: PropsBotonGrande) {
  return (
    <Pressable
      onPress={() => {
        vibrar();
        onPress();
      }}
      accessibilityRole="button"
      accessibilityLabel={insignia ? `${etiqueta}, ${insignia} pendientes` : etiqueta}
      style={({ pressed }) => [
        estilos.grande,
        { backgroundColor: color },
        pressed && estilos.presionado,
      ]}
    >
      <MaterialCommunityIcons name={icono} size={64} color="#FFFFFF" />
      <Text style={estilos.etiquetaGrande} numberOfLines={2} adjustsFontSizeToFit>
        {etiqueta}
      </Text>
      {!!insignia && (
        <View style={estilos.insignia}>
          <Text style={estilos.textoInsignia}>{insignia}</Text>
        </View>
      )}
    </Pressable>
  );
}

interface PropsBotonAccion {
  etiqueta: string;
  icono: NombreIcono;
  onPress: () => void;
  color?: string;
  /** Contorno en lugar de relleno, para acciones secundarias. */
  contorno?: boolean;
  desactivado?: boolean;
}

/** Botón ancho para la acción principal de una pantalla ("Ya me la tomé", "Llamar a Ana"). */
export function BotonAccion({
  etiqueta,
  icono,
  onPress,
  color = colores.familia,
  contorno = false,
  desactivado = false,
}: PropsBotonAccion) {
  const colorTexto = contorno ? color : '#FFFFFF';
  return (
    <Pressable
      onPress={() => {
        vibrar();
        onPress();
      }}
      disabled={desactivado}
      accessibilityRole="button"
      accessibilityState={{ disabled: desactivado }}
      style={({ pressed }) => [
        estilos.accion,
        contorno
          ? { borderColor: color, borderWidth: 3, backgroundColor: colores.tarjeta }
          : { backgroundColor: color },
        (pressed || desactivado) && estilos.presionado,
      ]}
    >
      <MaterialCommunityIcons name={icono} size={36} color={colorTexto} />
      <Text style={[estilos.etiquetaAccion, { color: colorTexto }]}>{etiqueta}</Text>
    </Pressable>
  );
}

const estilos = StyleSheet.create({
  grande: {
    flexBasis: '47%',
    flexGrow: 1,
    minHeight: 160,
    borderRadius: 24,
    padding: 16,
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
  },
  presionado: { opacity: 0.75, transform: [{ scale: 0.98 }] },
  etiquetaGrande: { color: '#FFFFFF', fontSize: 26, fontWeight: '800', textAlign: 'center' },
  insignia: {
    position: 'absolute',
    top: 10,
    right: 10,
    minWidth: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#FFFFFF',
    alignItems: 'center',
    justifyContent: 'center',
    paddingHorizontal: 8,
  },
  textoInsignia: { color: colores.sos, fontSize: 22, fontWeight: '800' },
  accion: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 12,
    minHeight: 76,
    borderRadius: 20,
    paddingHorizontal: 20,
    paddingVertical: 14,
  },
  etiquetaAccion: { fontSize: 26, fontWeight: '800', flexShrink: 1, textAlign: 'center' },
});
````

### src/componentes/paciente/BotonSOS.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import * as Haptics from 'expo-haptics';
import { useState } from 'react';
import { Animated, Easing, Pressable, StyleSheet, Text, View } from 'react-native';

import { paciente as colores } from '@/tema';

// Hay que mantenerlo presionado este tiempo, para que un toque sin querer no dispare la alarma.
const DURACION_MS = 2500;

export function BotonSOS({ onActivar }: { onActivar: () => void }) {
  const [progreso] = useState(() => new Animated.Value(0));
  const [presionando, setPresionando] = useState(false);

  const empezar = () => {
    setPresionando(true);
    Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Heavy).catch(() => {});
    Animated.timing(progreso, {
      toValue: 1,
      duration: DURACION_MS,
      easing: Easing.linear,
      useNativeDriver: false,
    }).start(({ finished }) => {
      if (!finished) return;
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Warning).catch(() => {});
      progreso.setValue(0);
      setPresionando(false);
      onActivar();
    });
  };

  const soltar = () => {
    progreso.stopAnimation();
    Animated.timing(progreso, { toValue: 0, duration: 200, useNativeDriver: false }).start();
    setPresionando(false);
  };

  return (
    <Pressable
      onPressIn={empezar}
      onPressOut={soltar}
      accessibilityRole="button"
      accessibilityLabel="Necesito ayuda. Mantén presionado para avisar a tu familia."
      // Con lector de pantalla no se puede mantener presionado: el doble toque lo activa.
      accessibilityActions={[{ name: 'activate' }]}
      onAccessibilityAction={onActivar}
      style={estilos.boton}
    >
      <Animated.View
        style={[
          estilos.relleno,
          { width: progreso.interpolate({ inputRange: [0, 1], outputRange: ['0%', '100%'] }) },
        ]}
      />
      <MaterialCommunityIcons name="alarm-light" size={56} color="#FFFFFF" />
      <View style={estilos.textos}>
        <Text style={estilos.titulo}>{presionando ? 'Sigue presionando…' : 'Necesito ayuda'}</Text>
        <Text style={estilos.subtitulo}>Mantén presionado</Text>
      </View>
    </Pressable>
  );
}

const estilos = StyleSheet.create({
  boton: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 16,
    minHeight: 120,
    borderRadius: 28,
    paddingHorizontal: 24,
    backgroundColor: colores.sos,
    overflow: 'hidden',
    borderWidth: 4,
    borderColor: '#8E1B1B',
  },
  relleno: {
    position: 'absolute',
    left: 0,
    top: 0,
    bottom: 0,
    backgroundColor: '#8E1B1B',
  },
  textos: { flex: 1 },
  titulo: { color: '#FFFFFF', fontSize: 28, fontWeight: '900' },
  subtitulo: { color: '#FFE3E3', fontSize: 20, fontWeight: '600' },
});
````

### src/componentes/paciente/EncabezadoFecha.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { Pressable, StyleSheet, Text, View } from 'react-native';

import { useAhora } from '@/datos/hooks';
import { decir } from '@/servicios/voz';
import { paciente as colores } from '@/tema';
import { fechaLarga, horaAmigable, horaDe, horaHablada, momentoDelDia } from '@/utilidades/fechas';

interface Props {
  nombre: string;
  /** Mantener presionado 3 segundos abre los ajustes, pensados para el cuidador. */
  onAjustes: () => void;
}

/** Saludo, día y hora siempre visibles: ayudan a la persona a ubicarse en el tiempo. */
export function EncabezadoFecha({ nombre, onAjustes }: Props) {
  const ahora = useAhora(15000);
  const { saludo, icono } = momentoDelDia(ahora);
  const fecha = fechaLarga(ahora);

  return (
    <Pressable
      onPress={() => decir(`${saludo}, ${nombre}. Hoy es ${fecha}. ${horaHablada(ahora)}.`)}
      onLongPress={onAjustes}
      delayLongPress={3000}
      accessibilityRole="button"
      accessibilityLabel={`Hoy es ${fecha}. Toca para escucharlo.`}
      style={estilos.tarjeta}
    >
      <View style={estilos.fila}>
        <MaterialCommunityIcons name={icono} size={60} color={colores.dia} />
        <View style={estilos.textos}>
          <Text style={estilos.saludo}>
            {saludo}, {nombre}
          </Text>
          <Text style={estilos.fecha}>{fecha}</Text>
        </View>
      </View>
      <Text style={estilos.hora}>{horaAmigable(horaDe(ahora))}</Text>
      <View style={estilos.escuchar}>
        <MaterialCommunityIcons name="volume-high" size={22} color={colores.textoSuave} />
        <Text style={estilos.textoEscuchar}>Toca para escuchar</Text>
      </View>
    </Pressable>
  );
}

const estilos = StyleSheet.create({
  tarjeta: {
    backgroundColor: colores.tarjeta,
    borderRadius: 24,
    borderWidth: 2,
    borderColor: colores.borde,
    padding: 20,
    gap: 6,
  },
  fila: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  textos: { flex: 1 },
  saludo: { fontSize: 24, color: colores.textoSuave, fontWeight: '600' },
  fecha: { fontSize: 32, color: colores.texto, fontWeight: '800' },
  hora: { fontSize: 30, color: colores.texto, fontWeight: '700' },
  escuchar: { flexDirection: 'row', alignItems: 'center', gap: 6 },
  textoEscuchar: { fontSize: 18, color: colores.textoSuave },
});
````

### src/componentes/paciente/Pantalla.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';
import type { ReactNode } from 'react';
import { Pressable, ScrollView, StyleSheet, Text, View, type ViewStyle } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { paciente as colores } from '@/tema';

interface Props {
  titulo?: string;
  children: ReactNode;
  /** Muestra el botón grande de "Volver". */
  volver?: boolean;
}

/** Marco común de las pantallas del paciente: botón de volver grande, título y contenido. */
export function Pantalla({ titulo, children, volver = true }: Props) {
  const router = useRouter();
  const margen = useSafeAreaInsets();

  return (
    <View style={[estilos.fondo, { paddingTop: margen.top }]}>
      {volver && (
        <Pressable
          onPress={() => (router.canGoBack() ? router.back() : router.replace('/paciente'))}
          accessibilityRole="button"
          accessibilityLabel="Volver"
          style={({ pressed }) => [estilos.volver, pressed && estilos.presionado]}
        >
          <MaterialCommunityIcons name="arrow-left" size={36} color={colores.texto} />
          <Text style={estilos.textoVolver}>Volver</Text>
        </Pressable>
      )}
      <ScrollView
        contentContainerStyle={[estilos.contenido, { paddingBottom: margen.bottom + 32 }]}
      >
        {titulo && (
          <Text style={estilos.titulo} accessibilityRole="header">
            {titulo}
          </Text>
        )}
        {children}
      </ScrollView>
    </View>
  );
}

/** Recuadro blanco; con `color` se resalta con un borde grueso de ese color. */
export function Tarjeta({
  children,
  color,
  estilo,
}: {
  children: ReactNode;
  color?: string;
  estilo?: ViewStyle;
}) {
  return (
    <View style={[estilos.tarjeta, color ? { borderColor: color, borderWidth: 4 } : null, estilo]}>
      {children}
    </View>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: colores.fondo },
  tarjeta: {
    backgroundColor: colores.tarjeta,
    borderRadius: 24,
    borderWidth: 2,
    borderColor: colores.borde,
    padding: 20,
    gap: 12,
  },
  volver: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    gap: 8,
    marginTop: 8,
    marginLeft: 12,
    paddingVertical: 12,
    paddingHorizontal: 18,
    borderRadius: 16,
    borderWidth: 2,
    borderColor: colores.borde,
    backgroundColor: colores.tarjeta,
  },
  presionado: { opacity: 0.7 },
  textoVolver: { fontSize: 24, fontWeight: '700', color: colores.texto },
  contenido: { padding: 20, gap: 18 },
  titulo: { fontSize: 36, fontWeight: '800', color: colores.texto },
});
````

---

## 4. App del cuidador: "Memoria Cuidador"

Pantallas de src/app/cuidador (login, pestañas y formularios) y sus componentes.

### src/app/cuidador/(tabs)/agenda.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';

import { Boton, Fila, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores, ICONOS_EVENTO } from '@/tema';
import type { Evento } from '@/tipos';
import { aMinutos, diaISO, horaAmigable } from '@/utilidades/fechas';

export default conPaciente(function Agenda({ paciente, pacienteId, puedeEditar }) {
  const router = useRouter();
  const { datos, cargando } = useColeccion<Evento>(rutas.agenda(pacienteId));
  const hoy = diaISO();

  const porHora = (a: Evento, b: Evento) => aMinutos(a.hora) - aMinutos(b.hora);
  const diarios = datos.filter((e) => e.repetir === 'diario').sort(porHora);
  // Las actividades de una sola vez que ya pasaron no se muestran.
  const especificos = datos
    .filter((e) => e.repetir === 'unaVez' && (e.fecha ?? '') >= hoy)
    .sort((a, b) => (a.fecha ?? '').localeCompare(b.fecha ?? '') || porHora(a, b));

  const fila = (evento: Evento, subtitulo: string) => (
    <Fila
      key={evento.id}
      izquierda={
        <MaterialCommunityIcons
          name={ICONOS_EVENTO[evento.icono]?.icono ?? 'calendar-star'}
          size={26}
          color={colores.primario}
        />
      }
      titulo={evento.titulo}
      subtitulo={subtitulo}
      onPress={puedeEditar ? () => router.push(`/cuidador/evento/${evento.id}`) : undefined}
    />
  );

  return (
    <PantallaCuidador>
      <TextoSuave>
        Lo que agregues aquí aparece en “Mi día” del celular de {paciente.nombre} y le suena un aviso
        a la hora indicada.
      </TextoSuave>
      {puedeEditar && (
        <Boton texto="Agregar actividad" icono="plus" onPress={() => router.push('/cuidador/evento/nuevo')} />
      )}
      <Tarjeta titulo="TODOS LOS DÍAS">
        {!cargando && diarios.length === 0 ? (
          <Vacio icono="calendar-refresh" texto="Sin rutina diaria todavía." />
        ) : (
          diarios.map((e) => fila(e, horaAmigable(e.hora)))
        )}
      </Tarjeta>
      <Tarjeta titulo="FECHAS ESPECÍFICAS">
        {!cargando && especificos.length === 0 ? (
          <Vacio icono="calendar-blank" texto="Sin citas ni visitas próximas." />
        ) : (
          especificos.map((e) =>
            fila(e, `${e.fecha === hoy ? 'Hoy' : e.fecha} · ${horaAmigable(e.hora)}`),
          )
        )}
      </Tarjeta>
    </PantallaCuidador>
  );
});
````

### src/app/cuidador/(tabs)/familia.tsx

````tsx
import { useRouter } from 'expo-router';

import { Avatar } from '@/componentes/Avatar';
import { Boton, Fila, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import type { Familiar } from '@/tipos';

export default conPaciente(function Familia({ paciente, pacienteId, puedeEditar }) {
  const router = useRouter();
  const { datos: familiares, cargando } = useColeccion<Familiar>(rutas.familiares(pacienteId), {
    ordenarPor: 'nombre',
  });

  return (
    <PantallaCuidador>
      <TextoSuave>
        Agrega a las personas cercanas con foto y datos que ayuden a {paciente.nombre} a reconocerlas.
        Cada una tiene un código QR para imprimir y pegar junto a su foto: al escanearlo, su celular
        muestra quién es y lo dice en voz alta.
      </TextoSuave>
      {puedeEditar && (
        <Boton
          texto="Agregar familiar"
          icono="account-plus"
          onPress={() => router.push('/cuidador/familiar/nuevo')}
        />
      )}
      <Tarjeta>
        {!cargando && familiares.length === 0 ? (
          <Vacio icono="account-group-outline" texto="Todavía no hay familiares." />
        ) : (
          familiares.map((f) => (
            <Fila
              key={f.id}
              izquierda={<Avatar nombre={f.nombre} foto={f.foto} tamano={48} />}
              titulo={f.nombre}
              subtitulo={[f.parentesco, f.edad ? `${f.edad} años` : null].filter(Boolean).join(' · ')}
              derecha={
                <Boton
                  texto="QR"
                  icono="qrcode"
                  variante="secundario"
                  compacto
                  onPress={() => router.push(`/cuidador/familiar-qr/${f.id}`)}
                />
              }
              onPress={puedeEditar ? () => router.push(`/cuidador/familiar/${f.id}`) : undefined}
            />
          ))
        )}
      </Tarjeta>
    </PantallaCuidador>
  );
});
````

### src/app/cuidador/(tabs)/index.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';
import { StyleSheet, Text, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { BannerDemo } from '@/componentes/BannerDemo';
import { EtiquetaDosis } from '@/componentes/cuidador/EstadoDosis';
import {
  Boton,
  estilosComunes,
  Fila,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
  Vacio,
} from '@/componentes/cuidador/ui';
import { marcarAlertaAtendida, rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { abrirEnlace, abrirWhatsApp, llamar } from '@/servicios/llamadas';
import { cuidador as colores, ICONOS_EVENTO } from '@/tema';
import type { Alerta, Evento, Medicamento, Toma } from '@/tipos';
import {
  aMinutos,
  dosisDelDia,
  eventosDelDia,
  haceCuanto,
  horaAmigable,
  inicioDelDia,
} from '@/utilidades/fechas';
import { urlComoLlegar } from '@/utilidades/geo';

// Si la última ubicación tiene más de esto, se avisa que puede estar desactualizada.
const MINUTOS_UBICACION_VIEJA = 30;

export default conPaciente(function InicioCuidador({ paciente, pacienteId, perfil, uid, puedeEditar }) {
  const router = useRouter();
  const ahora = useAhora();

  const { datos: alertas } = useColeccion<Alerta>(rutas.alertas(pacienteId), {
    ordenarPor: 'ts',
    descendente: true,
    limite: 10,
  });
  const { datos: medicamentos } = useColeccion<Medicamento>(rutas.medicamentos(pacienteId));
  const { datos: tomas } = useColeccion<Toma>(rutas.tomas(pacienteId), {
    desde: { campo: 'tomadaEn', valor: inicioDelDia(ahora) },
  });
  const { datos: eventos } = useColeccion<Evento>(rutas.agenda(pacienteId));

  const activas = alertas.filter((a) => !a.atendida);
  const dosis = dosisDelDia(medicamentos, tomas, ahora);
  const minutosAhora = ahora.getHours() * 60 + ahora.getMinutes();
  const proximos = eventosDelDia(eventos, ahora)
    .filter((e) => aMinutos(e.hora) >= minutosAhora - 30)
    .slice(0, 3);

  const { ubicacion, bateria } = paciente;
  const ubicacionVieja =
    !!ubicacion && ahora.getTime() - ubicacion.ts > MINUTOS_UBICACION_VIEJA * 60000;

  return (
    <PantallaCuidador>
      <BannerDemo />

      {activas.map((alerta) => (
        <Tarjeta key={alerta.id} fondo={colores.peligroSuave}>
          <View style={estilos.filaAlerta}>
            <MaterialCommunityIcons name="alarm-light" size={32} color={colores.peligro} />
            <View style={estilos.flex}>
              <Text style={estilos.tituloAlerta}>{paciente.nombre} pidió ayuda</Text>
              <TextoSuave>{haceCuanto(alerta.ts, ahora.getTime())}</TextoSuave>
            </View>
          </View>
          <View style={estilosComunes.filaBotones}>
            <Boton texto="Ver en mapa" icono="map-marker" compacto onPress={() => router.push('/cuidador/mapa')} />
            {!!paciente.telefono && (
              <Boton texto="Llamar" icono="phone" variante="exito" compacto onPress={() => llamar(paciente.telefono!)} />
            )}
            <Boton
              texto="Ya está atendida"
              icono="check"
              variante="secundario"
              compacto
              onPress={() => marcarAlertaAtendida(pacienteId, alerta.id, perfil?.nombre ?? uid)}
            />
          </View>
        </Tarjeta>
      ))}

      <Tarjeta>
        <View style={estilos.filaEstado}>
          <Avatar nombre={paciente.nombre} foto={paciente.foto} tamano={64} />
          <View style={estilos.flex}>
            <Text style={estilosComunes.titulo}>{paciente.nombre}</Text>
            <TextoSuave>
              {ubicacion
                ? `Ubicación ${haceCuanto(ubicacion.ts, ahora.getTime())}`
                : 'Sin ubicación todavía'}
            </TextoSuave>
            {bateria != null && (
              <View style={estilos.bateria}>
                <MaterialCommunityIcons
                  name={bateria < 0.2 ? 'battery-alert' : 'battery-medium'}
                  size={18}
                  color={bateria < 0.2 ? colores.peligro : colores.exito}
                />
                <Text style={[estilos.textoBateria, bateria < 0.2 && { color: colores.peligro }]}>
                  Batería {Math.round(bateria * 100)}%
                </Text>
              </View>
            )}
          </View>
        </View>
        {!paciente.dispositivoUid && (
          <Fila
            izquierda={<MaterialCommunityIcons name="cellphone-link" size={24} color={colores.aviso} />}
            titulo="Su celular no está vinculado"
            subtitulo="Vincúlalo para ver su ubicación y enviarle recordatorios."
            onPress={() => router.push('/cuidador/vincular-celular')}
          />
        )}
        {ubicacionVieja && (
          <TextoSuave>
            ⚠️ La ubicación no se actualiza desde hace rato: puede que su celular esté apagado o sin
            internet.
          </TextoSuave>
        )}
        <View style={estilosComunes.filaBotones}>
          {!!paciente.telefono && (
            <>
              <Boton texto="Llamar" icono="phone" variante="exito" compacto onPress={() => llamar(paciente.telefono!)} />
              <Boton
                texto="WhatsApp"
                icono="whatsapp"
                variante="secundario"
                compacto
                onPress={() => abrirWhatsApp(paciente.telefono!)}
              />
            </>
          )}
          {ubicacion && (
            <Boton
              texto="Cómo llegar"
              icono="directions"
              variante="secundario"
              compacto
              onPress={() => abrirEnlace(urlComoLlegar(ubicacion.lat, ubicacion.lng))}
            />
          )}
        </View>
      </Tarjeta>

      <Tarjeta titulo="MEDICINAS DE HOY">
        {dosis.length === 0 ? (
          <Vacio icono="pill" texto="No hay medicinas registradas." />
        ) : (
          dosis.map((d) => (
            <Fila
              key={`${d.medicamento.id}-${d.hora}`}
              titulo={d.medicamento.nombre}
              subtitulo={`${horaAmigable(d.hora)} · ${d.medicamento.dosis}`}
              derecha={<EtiquetaDosis estado={d.estado} />}
            />
          ))
        )}
        {puedeEditar && (
          <Boton
            texto="Administrar medicinas"
            variante="secundario"
            compacto
            onPress={() => router.push('/cuidador/medicinas')}
          />
        )}
      </Tarjeta>

      <Tarjeta titulo="LO QUE SIGUE HOY">
        {proximos.length === 0 ? (
          <Vacio icono="calendar-check" texto="No quedan actividades para hoy." />
        ) : (
          proximos.map((evento) => (
            <Fila
              key={evento.id}
              izquierda={
                <MaterialCommunityIcons
                  name={ICONOS_EVENTO[evento.icono]?.icono ?? 'calendar-star'}
                  size={24}
                  color={colores.primario}
                />
              }
              titulo={evento.titulo}
              subtitulo={horaAmigable(evento.hora)}
            />
          ))
        )}
      </Tarjeta>
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  flex: { flex: 1 },
  filaAlerta: { flexDirection: 'row', alignItems: 'center', gap: 12 },
  tituloAlerta: { fontSize: 18, fontWeight: '800', color: colores.peligro },
  filaEstado: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  bateria: { flexDirection: 'row', alignItems: 'center', gap: 4, marginTop: 2 },
  textoBateria: { fontSize: 14, fontWeight: '600', color: colores.textoSuave },
});
````

### src/app/cuidador/(tabs)/mapa.tsx

````tsx
import { useRouter } from 'expo-router';
import { StyleSheet, View } from 'react-native';

import { Boton, estilosComunes, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { MapaPaciente } from '@/componentes/MapaPaciente';
import { rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { abrirEnlace, llamar } from '@/servicios/llamadas';
import { cuidador as colores } from '@/tema';
import type { PuntoRecorrido } from '@/tipos';
import { haceCuanto, horaAmigable, horaDe, inicioDelDia } from '@/utilidades/fechas';
import { urlComoLlegar, urlVerEnMapa } from '@/utilidades/geo';

export default conPaciente(function Mapa({ paciente, pacienteId }) {
  const router = useRouter();
  const ahora = useAhora();
  const { datos: recorrido } = useColeccion<PuntoRecorrido>(rutas.recorrido(pacienteId), {
    desde: { campo: 'ts', valor: inicioDelDia(ahora) },
    ordenarPor: 'ts',
  });
  const { ubicacion } = paciente;

  if (!ubicacion) {
    return (
      <PantallaCuidador>
        <Tarjeta>
          <Vacio
            icono="map-marker-question"
            texto={`Todavía no hay ubicación de ${paciente.nombre}. Vincula su celular y acepta el permiso de ubicación.`}
          />
          {!paciente.dispositivoUid && (
            <Boton
              texto="Vincular su celular"
              icono="cellphone-link"
              onPress={() => router.push('/cuidador/vincular-celular')}
            />
          )}
        </Tarjeta>
      </PantallaCuidador>
    );
  }

  return (
    <View style={estilos.contenedor}>
      <MapaPaciente nombre={paciente.nombre} ubicacion={ubicacion} recorrido={recorrido} />
      <View style={estilos.panel}>
        <Tarjeta>
          <TextoSuave>
            Última ubicación {haceCuanto(ubicacion.ts, ahora.getTime())} (
            {horaAmigable(horaDe(new Date(ubicacion.ts)))})
            {ubicacion.precision ? ` · precisión ±${Math.round(ubicacion.precision)} m` : ''}
          </TextoSuave>
          <View style={estilosComunes.filaBotones}>
            <Boton
              texto="Cómo llegar"
              icono="directions"
              compacto
              onPress={() => abrirEnlace(urlComoLlegar(ubicacion.lat, ubicacion.lng))}
            />
            <Boton
              texto="Abrir en Google Maps"
              icono="google-maps"
              variante="secundario"
              compacto
              onPress={() => abrirEnlace(urlVerEnMapa(ubicacion.lat, ubicacion.lng))}
            />
            {!!paciente.telefono && (
              <Boton
                texto="Llamar"
                icono="phone"
                variante="exito"
                compacto
                onPress={() => llamar(paciente.telefono!)}
              />
            )}
          </View>
        </Tarjeta>
      </View>
    </View>
  );
});

const estilos = StyleSheet.create({
  contenedor: { flex: 1, backgroundColor: colores.fondo },
  panel: { position: 'absolute', left: 12, right: 12, bottom: 12 },
});
````

### src/app/cuidador/(tabs)/mas.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useRouter } from 'expo-router';

import { Avatar } from '@/componentes/Avatar';
import { Boton, Fila, PantallaCuidador, Tarjeta, TextoSuave } from '@/componentes/cuidador/ui';
import { MODO_DEMO } from '@/config';
import { cerrarSesion, rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { llamar } from '@/servicios/llamadas';
import { cuidador as colores } from '@/tema';
import { ROLES, type Miembro } from '@/tipos';

const nombreRol = (rol: Miembro['rol']) => ROLES.find((r) => r.valor === rol)?.nombre ?? rol;

export default conPaciente(function Mas({
  paciente,
  pacienteId,
  pacientes,
  uid,
  rol,
  puedeEditar,
  elegirPaciente,
}) {
  const router = useRouter();
  const { datos: equipo } = useColeccion<Miembro>(rutas.equipo(pacienteId), { ordenarPor: 'nombre' });

  return (
    <PantallaCuidador>
      <Tarjeta titulo="PACIENTE">
        <Fila
          izquierda={<Avatar nombre={paciente.nombre} foto={paciente.foto} tamano={48} />}
          titulo={paciente.nombre}
          subtitulo={`Tu rol: ${rol ? nombreRol(rol) : '—'}`}
          onPress={puedeEditar ? () => router.push('/cuidador/paciente-datos') : undefined}
        />
        <Fila
          izquierda={
            <MaterialCommunityIcons
              name={paciente.dispositivoUid ? 'cellphone-check' : 'cellphone-link'}
              size={26}
              color={paciente.dispositivoUid ? colores.exito : colores.aviso}
            />
          }
          titulo="Celular del paciente"
          subtitulo={paciente.dispositivoUid ? 'Vinculado' : 'Sin vincular'}
          onPress={puedeEditar ? () => router.push('/cuidador/vincular-celular') : undefined}
        />
        <Fila
          izquierda={<MaterialCommunityIcons name="notebook-outline" size={26} color={colores.primario} />}
          titulo="Bitácora"
          subtitulo="Notas compartidas entre cuidadores"
          onPress={() => router.push('/cuidador/bitacora')}
        />
      </Tarjeta>

      <Tarjeta titulo="EQUIPO DE CUIDADO">
        {equipo.map((miembro) => (
          <Fila
            key={miembro.id}
            izquierda={<Avatar nombre={miembro.nombre} tamano={40} />}
            titulo={miembro.id === uid ? `${miembro.nombre} (tú)` : miembro.nombre}
            subtitulo={nombreRol(miembro.rol)}
            derecha={
              miembro.id !== uid && miembro.telefono ? (
                <Boton
                  texto="Llamar"
                  icono="phone"
                  variante="secundario"
                  compacto
                  onPress={() => llamar(miembro.telefono!)}
                />
              ) : undefined
            }
          />
        ))}
        {puedeEditar && (
          <Boton
            texto="Invitar a alguien"
            icono="account-plus"
            variante="secundario"
            onPress={() => router.push('/cuidador/invitar')}
          />
        )}
      </Tarjeta>

      {pacientes.length > 1 && (
        <Tarjeta titulo="CAMBIAR DE PACIENTE">
          {pacientes
            .filter((p) => p.id !== pacienteId)
            .map((p) => (
              <Fila
                key={p.id}
                izquierda={<Avatar nombre={p.nombre} foto={p.foto} tamano={40} />}
                titulo={p.nombre}
                onPress={() => elegirPaciente(p.id)}
              />
            ))}
        </Tarjeta>
      )}

      <Boton
        texto="Cuidar a otra persona"
        icono="account-multiple-plus"
        variante="secundario"
        onPress={() => router.push('/cuidador/bienvenida')}
      />
      {MODO_DEMO ? (
        <TextoSuave>En modo demostración no hay cuentas: configura Firebase para iniciar sesión.</TextoSuave>
      ) : (
        <Boton texto="Cerrar sesión" icono="logout" variante="peligro" onPress={cerrarSesion} />
      )}
    </PantallaCuidador>
  );
});
````

### src/app/cuidador/(tabs)/medicinas.tsx

````tsx
import { useRouter } from 'expo-router';
import { Image, StyleSheet, View } from 'react-native';

import { EtiquetaDosis } from '@/componentes/cuidador/EstadoDosis';
import { Boton, Fila, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { MINUTOS_TOLERANCIA_PASTILLA } from '@/config';
import { registrarToma, rutas } from '@/datos/api';
import { useAhora, useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import type { Medicamento, Toma } from '@/tipos';
import { dosisDelDia, horaAmigable, horaDe, inicioDelDia } from '@/utilidades/fechas';

export default conPaciente(function Medicinas({ paciente, pacienteId, puedeEditar }) {
  const router = useRouter();
  const ahora = useAhora();
  const { datos: medicamentos, cargando } = useColeccion<Medicamento>(rutas.medicamentos(pacienteId), {
    ordenarPor: 'nombre',
  });
  const { datos: tomas } = useColeccion<Toma>(rutas.tomas(pacienteId), {
    desde: { campo: 'tomadaEn', valor: inicioDelDia(ahora) },
  });
  const dosis = dosisDelDia(medicamentos, tomas, ahora);

  return (
    <PantallaCuidador>
      <Tarjeta titulo="HOY">
        {dosis.length === 0 ? (
          <Vacio icono="pill" texto="No hay tomas programadas para hoy." />
        ) : (
          dosis.map((d) => (
            <View key={`${d.medicamento.id}-${d.hora}`}>
              <Fila
                titulo={`${horaAmigable(d.hora)} · ${d.medicamento.nombre}`}
                subtitulo={
                  d.toma
                    ? `Confirmada a las ${horaAmigable(horaDe(new Date(d.toma.tomadaEn)))}`
                    : d.medicamento.dosis
                }
                derecha={<EtiquetaDosis estado={d.estado} />}
              />
              {/* Por si el cuidador se la dio en persona y el paciente no la confirmó. */}
              {d.estado !== 'tomada' && d.estado !== 'pendiente' && (
                <Boton
                  texto="Marcar como tomada"
                  icono="check"
                  variante="secundario"
                  compacto
                  onPress={() => registrarToma(pacienteId, d.medicamento.id, d.hora)}
                />
              )}
            </View>
          ))
        )}
      </Tarjeta>

      {puedeEditar && (
        <Boton
          texto="Agregar medicamento"
          icono="plus"
          onPress={() => router.push('/cuidador/medicamento/nuevo')}
        />
      )}
      <Tarjeta titulo="MEDICAMENTOS">
        {!cargando && medicamentos.length === 0 ? (
          <Vacio
            icono="pill-off"
            texto={`Agrega las medicinas de ${paciente.nombre} y su celular le recordará tomarlas.`}
          />
        ) : (
          medicamentos.map((m) => (
            <Fila
              key={m.id}
              izquierda={
                m.foto ? <Image source={{ uri: m.foto }} style={estilos.foto} /> : undefined
              }
              titulo={m.activo ? m.nombre : `${m.nombre} (pausado)`}
              subtitulo={`${m.dosis} · ${m.horarios.map(horaAmigable).join(', ')}`}
              onPress={puedeEditar ? () => router.push(`/cuidador/medicamento/${m.id}`) : undefined}
            />
          ))
        )}
      </Tarjeta>
      <TextoSuave>
        Si una toma no se confirma en {MINUTOS_TOLERANCIA_PASTILLA} minutos, aparece como “No
        confirmada” en rojo.
      </TextoSuave>
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  foto: { width: 44, height: 44, borderRadius: 8, backgroundColor: colores.fondo },
});
````

### src/app/cuidador/(tabs)/_layout.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { Tabs } from 'expo-router';
import type { ColorValue } from 'react-native';

import { useSesionCuidador } from '@/datos/sesion-cuidador';
import { cuidador as colores, type NombreIcono } from '@/tema';

function icono(nombre: NombreIcono) {
  return function IconoPestana({ color, size }: { color: ColorValue; size: number }) {
    return <MaterialCommunityIcons name={nombre} size={size} color={color as string} />;
  };
}

export default function PestanasCuidador() {
  const { paciente } = useSesionCuidador();
  return (
    <Tabs
      screenOptions={{
        tabBarActiveTintColor: colores.primario,
        tabBarInactiveTintColor: colores.textoSuave,
        headerTitleStyle: { color: colores.texto },
        sceneStyle: { backgroundColor: colores.fondo },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{ title: 'Inicio', headerTitle: paciente?.nombre ?? 'Inicio', tabBarIcon: icono('home-heart') }}
      />
      <Tabs.Screen name="mapa" options={{ title: 'Ubicación', tabBarIcon: icono('map-marker-radius') }} />
      <Tabs.Screen name="agenda" options={{ title: 'Agenda', tabBarIcon: icono('calendar-clock') }} />
      <Tabs.Screen name="medicinas" options={{ title: 'Medicinas', tabBarIcon: icono('pill') }} />
      <Tabs.Screen name="familia" options={{ title: 'Familia', tabBarIcon: icono('account-group') }} />
      <Tabs.Screen name="mas" options={{ title: 'Más', tabBarIcon: icono('dots-horizontal-circle') }} />
    </Tabs>
  );
}
````

### src/app/cuidador/bienvenida.tsx

````tsx
import { useRouter } from 'expo-router';
import { useState } from 'react';

import {
  Boton,
  Campo,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { cerrarSesion, crearPaciente, unirseComoCuidador } from '@/datos/api';
import { useSesionCuidador } from '@/datos/sesion-cuidador';

/** Primer paso del cuidador: registrar a la persona que cuida o unirse con un código de invitación. */
export default function Bienvenida() {
  const router = useRouter();
  const { uid, perfil, paciente, elegirPaciente } = useSesionCuidador();
  const [nombre, setNombre] = useState('');
  const [telefono, setTelefono] = useState('');
  const [codigo, setCodigo] = useState('');
  const [ocupado, setOcupado] = useState<'crear' | 'unirse' | null>(null);
  const [error, setError] = useState<string | null>(null);

  const listo = (pacienteId: string) => {
    elegirPaciente(pacienteId);
    router.replace('/cuidador');
  };

  const crear = async () => {
    if (!uid) return;
    setOcupado('crear');
    setError(null);
    try {
      listo(await crearPaciente(uid, perfil ?? { nombre: 'Cuidador' }, { nombre, telefono }));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo registrar.');
    } finally {
      setOcupado(null);
    }
  };

  const unirse = async () => {
    if (!uid) return;
    setOcupado('unirse');
    setError(null);
    try {
      listo(await unirseComoCuidador(uid, perfil ?? { nombre: 'Cuidador' }, codigo));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo usar el código.');
    } finally {
      setOcupado(null);
    }
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="REGISTRAR A LA PERSONA QUE CUIDO">
        <TextoSuave>
          Crea su perfil. Después podrás vincular su celular y agregar familia, medicinas y agenda.
        </TextoSuave>
        <Campo etiqueta="Nombre" value={nombre} onChangeText={setNombre} placeholder="María" />
        <Campo
          etiqueta="Su teléfono (opcional)"
          value={telefono}
          onChangeText={setTelefono}
          keyboardType="phone-pad"
        />
        <Boton
          texto="Registrar"
          icono="account-plus"
          onPress={crear}
          cargando={ocupado === 'crear'}
          desactivado={!nombre.trim() || !!ocupado}
        />
      </Tarjeta>

      <Tarjeta titulo="ME INVITARON A UN EQUIPO">
        <TextoSuave>Escribe el código que te compartió otro cuidador.</TextoSuave>
        <Campo
          etiqueta="Código de invitación"
          value={codigo}
          onChangeText={(texto) => setCodigo(texto.toUpperCase())}
          autoCapitalize="characters"
          maxLength={6}
          placeholder="ABC234"
        />
        <Boton
          texto="Unirme"
          icono="account-group"
          variante="secundario"
          onPress={unirse}
          cargando={ocupado === 'unirse'}
          desactivado={codigo.length < 6 || !!ocupado}
        />
      </Tarjeta>

      <MensajeError texto={error} />
      {paciente ? (
        <Boton texto="Volver" variante="secundario" onPress={() => router.back()} />
      ) : (
        <Boton texto="Cerrar sesión" icono="logout" variante="peligro" onPress={cerrarSesion} />
      )}
    </PantallaCuidador>
  );
}
````

### src/app/cuidador/bitacora.tsx

````tsx
import { useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { Boton, Campo, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { agregarNota, rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import type { Nota } from '@/tipos';
import { fechaLarga, horaAmigable, horaDe } from '@/utilidades/fechas';

/** Notas compartidas: cómo amaneció, qué comió, cambios de ánimo… Útiles para el médico. */
export default conPaciente(function Bitacora({ pacienteId, perfil, uid }) {
  const { datos: notas, cargando } = useColeccion<Nota>(rutas.bitacora(pacienteId), {
    ordenarPor: 'ts',
    descendente: true,
    limite: 50,
  });
  const [texto, setTexto] = useState('');
  const [guardando, setGuardando] = useState(false);

  const guardar = async () => {
    setGuardando(true);
    try {
      await agregarNota(pacienteId, texto, perfil?.nombre ?? 'Cuidador', uid);
      setTexto('');
    } finally {
      setGuardando(false);
    }
  };

  return (
    <PantallaCuidador>
      <Tarjeta>
        <Campo
          etiqueta="Nueva nota"
          value={texto}
          onChangeText={setTexto}
          multiline
          placeholder="Hoy estuvo desorientada en la tarde, preguntó por su mamá…"
        />
        <Boton texto="Guardar nota" icono="note-plus" onPress={guardar} cargando={guardando} desactivado={!texto.trim()} />
      </Tarjeta>
      {!cargando && notas.length === 0 && <Vacio icono="notebook-outline" texto="Sin notas todavía." />}
      {notas.map((nota) => {
        const fecha = new Date(nota.ts);
        return (
          <Tarjeta key={nota.id}>
            <View style={estilos.encabezado}>
              <Text style={estilos.autor}>{nota.autor}</Text>
              <TextoSuave>
                {fechaLarga(fecha)} · {horaAmigable(horaDe(fecha))}
              </TextoSuave>
            </View>
            <Text style={estilos.texto}>{nota.texto}</Text>
          </Tarjeta>
        );
      })}
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  encabezado: { gap: 2 },
  autor: { fontSize: 15, fontWeight: '800', color: colores.texto },
  texto: { fontSize: 16, lineHeight: 22, color: colores.texto },
});
````

### src/app/cuidador/evento/[id].tsx

````tsx
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useState } from 'react';

import { Cargando } from '@/componentes/Cargando';
import { confirmar } from '@/componentes/cuidador/confirmar';
import { Boton, Campo, Chips, MensajeError, PantallaCuidador, Tarjeta } from '@/componentes/cuidador/ui';
import { borrar, guardarEvento, rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { ICONOS_EVENTO } from '@/tema';
import type { Evento, IconoEvento } from '@/tipos';
import { diaISO, diaSiguiente, normalizarHora } from '@/utilidades/fechas';

const FECHA_VALIDA = /^\d{4}-\d{2}-\d{2}$/;

export default conPaciente(function EditarEvento({ pacienteId }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const nuevo = id === 'nuevo';
  const { datos, cargando } = useDocumento<Evento>(nuevo ? null : `${rutas.agenda(pacienteId)}/${id}`);
  if (cargando) return <Cargando />;
  return <Formulario pacienteId={pacienteId} id={nuevo ? undefined : id} inicial={datos} />;
});

function Formulario({
  pacienteId,
  id,
  inicial,
}: {
  pacienteId: string;
  id?: string;
  inicial: Evento | null;
}) {
  const router = useRouter();
  const [titulo, setTitulo] = useState(inicial?.titulo ?? '');
  const [icono, setIcono] = useState<IconoEvento>(inicial?.icono ?? 'actividad');
  const [hora, setHora] = useState(inicial?.hora ?? '');
  const [repetir, setRepetir] = useState<Evento['repetir']>(inicial?.repetir ?? 'diario');
  const [fecha, setFecha] = useState(inicial?.fecha ?? diaISO());
  const [notas, setNotas] = useState(inicial?.notas ?? '');
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const guardar = async () => {
    const horaValida = normalizarHora(hora);
    if (!titulo.trim()) return setError('Escribe qué actividad es.');
    if (!horaValida) return setError('Escribe la hora como 08:00 o 17:30.');
    if (repetir === 'unaVez' && !FECHA_VALIDA.test(fecha)) {
      return setError('Escribe la fecha como AAAA-MM-DD.');
    }
    setGuardando(true);
    setError(null);
    try {
      await guardarEvento(
        pacienteId,
        {
          titulo: titulo.trim(),
          icono,
          hora: horaValida,
          repetir,
          fecha: repetir === 'unaVez' ? fecha : null,
          notas: notas.trim(),
        },
        id,
      );
      router.back();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar.');
      setGuardando(false);
    }
  };

  const eliminar = async () => {
    if (!id || !(await confirmar(`¿Borrar "${titulo}"?`, 'Se quitará de su agenda.'))) return;
    await borrar(`${rutas.agenda(pacienteId)}/${id}`);
    router.back();
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="ACTIVIDAD">
        <Campo etiqueta="¿Qué es?" value={titulo} onChangeText={setTitulo} placeholder="Visita de Ana" />
        <Chips
          opciones={(Object.keys(ICONOS_EVENTO) as IconoEvento[]).map((clave) => ({
            valor: clave,
            texto: ICONOS_EVENTO[clave].nombre,
            icono: ICONOS_EVENTO[clave].icono,
          }))}
          valor={icono}
          onCambiar={setIcono}
        />
        <Campo
          etiqueta="Hora"
          value={hora}
          onChangeText={setHora}
          placeholder="17:00"
          keyboardType="numbers-and-punctuation"
          maxLength={5}
        />
        <Campo etiqueta="Notas (opcional)" value={notas} onChangeText={setNotas} placeholder="Trae galletas" />
      </Tarjeta>
      <Tarjeta titulo="¿CUÁNDO?">
        <Chips
          opciones={[
            { valor: 'diario', texto: 'Todos los días', icono: 'calendar-refresh' },
            { valor: 'unaVez', texto: 'Un día específico', icono: 'calendar' },
          ]}
          valor={repetir}
          onCambiar={setRepetir}
        />
        {repetir === 'unaVez' && (
          <>
            <Chips
              opciones={[
                { valor: diaISO(), texto: 'Hoy' },
                { valor: diaSiguiente(), texto: 'Mañana' },
              ]}
              valor={fecha}
              onCambiar={setFecha}
            />
            <Campo
              etiqueta="Fecha (AAAA-MM-DD)"
              value={fecha}
              onChangeText={setFecha}
              keyboardType="numbers-and-punctuation"
              maxLength={10}
            />
          </>
        )}
      </Tarjeta>
      <MensajeError texto={error} />
      <Boton texto="Guardar" icono="content-save" onPress={guardar} cargando={guardando} />
      {id && <Boton texto="Borrar" icono="delete" variante="peligro" onPress={eliminar} />}
    </PantallaCuidador>
  );
}
````

### src/app/cuidador/familiar/[id].tsx

````tsx
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useState } from 'react';

import { Cargando } from '@/componentes/Cargando';
import { confirmar } from '@/componentes/cuidador/confirmar';
import { SelectorFoto } from '@/componentes/cuidador/SelectorFoto';
import {
  Boton,
  Campo,
  Chips,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { borrar, guardarFamiliar, rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import type { Familiar } from '@/tipos';

const PARENTESCOS = [
  'Hija',
  'Hijo',
  'Esposa',
  'Esposo',
  'Nieta',
  'Nieto',
  'Hermana',
  'Hermano',
  'Sobrina',
  'Sobrino',
  'Amiga',
  'Amigo',
  'Vecina',
  'Vecino',
  'Médico',
  'Cuidadora',
];

export default conPaciente(function EditarFamiliar({ paciente, pacienteId }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const nuevo = id === 'nuevo';
  const { datos, cargando } = useDocumento<Familiar>(nuevo ? null : `${rutas.familiares(pacienteId)}/${id}`);
  if (cargando) return <Cargando />;
  return (
    <Formulario
      pacienteId={pacienteId}
      nombrePaciente={paciente.nombre}
      id={nuevo ? undefined : id}
      inicial={datos}
    />
  );
});

function Formulario({
  pacienteId,
  nombrePaciente,
  id,
  inicial,
}: {
  pacienteId: string;
  nombrePaciente: string;
  id?: string;
  inicial: Familiar | null;
}) {
  const router = useRouter();
  const [foto, setFoto] = useState(inicial?.foto ?? null);
  const [nombre, setNombre] = useState(inicial?.nombre ?? '');
  const [parentesco, setParentesco] = useState(inicial?.parentesco ?? '');
  const [edad, setEdad] = useState(inicial?.edad ? String(inicial.edad) : '');
  const [telefono, setTelefono] = useState(inicial?.telefono ?? '');
  const [notas, setNotas] = useState(inicial?.notas ?? '');
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const guardar = async () => {
    if (!nombre.trim()) {
      setError('Escribe el nombre.');
      return;
    }
    setGuardando(true);
    setError(null);
    try {
      const edadNumero = parseInt(edad, 10);
      const guardadoId = await guardarFamiliar(
        pacienteId,
        {
          nombre: nombre.trim(),
          parentesco: parentesco.trim(),
          edad: Number.isFinite(edadNumero) ? edadNumero : null,
          telefono: telefono.trim(),
          notas: notas.trim(),
          foto,
        },
        id,
      );
      // Al crear a alguien nuevo se pasa directo a su código QR para imprimirlo.
      if (id) router.back();
      else router.replace(`/cuidador/familiar-qr/${guardadoId}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar.');
      setGuardando(false);
    }
  };

  const eliminar = async () => {
    if (!id || !(await confirmar(`¿Borrar a ${nombre}?`, 'Su código QR dejará de funcionar.'))) return;
    await borrar(`${rutas.familiares(pacienteId)}/${id}`);
    router.back();
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="FOTO">
        <TextoSuave>Una foto de frente, reciente y con buena luz es la más fácil de reconocer.</TextoSuave>
        <SelectorFoto nombre={nombre} foto={foto} onCambiar={setFoto} />
      </Tarjeta>
      <Tarjeta titulo="DATOS">
        <Campo etiqueta="Nombre" value={nombre} onChangeText={setNombre} placeholder="Ana" />
        <Campo
          etiqueta={`¿Qué es de ${nombrePaciente}?`}
          value={parentesco}
          onChangeText={setParentesco}
          placeholder="Hija"
        />
        <Chips
          opciones={PARENTESCOS.map((p) => ({ valor: p, texto: p }))}
          valor={parentesco}
          onCambiar={setParentesco}
        />
        <Campo etiqueta="Edad" value={edad} onChangeText={setEdad} keyboardType="number-pad" maxLength={3} />
        <Campo
          etiqueta="Teléfono (para que pueda llamarle)"
          value={telefono}
          onChangeText={setTelefono}
          keyboardType="phone-pad"
        />
        <Campo
          etiqueta="Datos que le ayuden a recordar"
          value={notas}
          onChangeText={setNotas}
          multiline
          placeholder="Vive cerca y te visita los domingos. Le encanta cocinar contigo."
        />
        <TextoSuave>Todo esto se le lee en voz alta al abrir la ficha.</TextoSuave>
      </Tarjeta>
      <MensajeError texto={error} />
      <Boton texto={id ? 'Guardar cambios' : 'Guardar y crear QR'} icono="content-save" onPress={guardar} cargando={guardando} />
      {id && <Boton texto="Borrar" icono="delete" variante="peligro" onPress={eliminar} />}
    </PantallaCuidador>
  );
}
````

### src/app/cuidador/familiar-qr/[id].tsx

````tsx
import * as Print from 'expo-print';
import { useLocalSearchParams } from 'expo-router';
import * as Sharing from 'expo-sharing';
import { useState } from 'react';
import { Alert, Platform, StyleSheet, Text, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { Cargando } from '@/componentes/Cargando';
import { CodigoQR } from '@/componentes/CodigoQR';
import { Boton, estilosComunes, PantallaCuidador, Tarjeta, TextoSuave, Vacio } from '@/componentes/cuidador/ui';
import { rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import type { Familiar } from '@/tipos';
import { qrDeFamiliar, svgQR } from '@/utilidades/qr';

const escapar = (texto: string) =>
  texto.replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);

/** Hoja con 4 tarjetas iguales para recortar y pegar junto a fotos, en el refrigerador, etc. */
function hojaParaImprimir(familiar: Familiar): string {
  const qr = svgQR(qrDeFamiliar(familiar.id), 200);
  const foto = familiar.foto
    ? `<img class="foto" src="${familiar.foto}" />`
    : `<div class="foto inicial">${escapar(familiar.nombre.charAt(0).toUpperCase())}</div>`;
  const tarjeta = `
    <div class="tarjeta">
      ${foto}
      <div class="nombre">${escapar(familiar.nombre)}</div>
      ${familiar.parentesco ? `<div class="parentesco">${escapar(familiar.parentesco)}</div>` : ''}
      ${qr}
      <div class="ayuda">Escanéame con la app Memoria</div>
    </div>`;
  return `<!doctype html><html><head><meta charset="utf-8" />
    <style>
      @page { margin: 12mm; }
      body { font-family: -apple-system, Roboto, Arial, sans-serif; margin: 0; }
      .hoja { display: grid; grid-template-columns: 1fr 1fr; gap: 10mm; }
      .tarjeta { border: 2px dashed #999; border-radius: 6mm; padding: 6mm; text-align: center;
                 page-break-inside: avoid; }
      .foto { width: 40mm; height: 40mm; border-radius: 4mm; object-fit: cover; margin: 0 auto; }
      .inicial { background: #1F5FBF; color: #fff; font-size: 22mm; line-height: 40mm; font-weight: 700; }
      .nombre { font-size: 20pt; font-weight: 800; margin-top: 3mm; }
      .parentesco { font-size: 14pt; color: #1F5FBF; font-weight: 700; }
      svg { width: 40mm; height: 40mm; margin-top: 3mm; }
      .ayuda { font-size: 9pt; color: #555; }
    </style></head>
    <body><div class="hoja">${tarjeta.repeat(4)}</div></body></html>`;
}

export default conPaciente(function QRFamiliar({ paciente, pacienteId }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const { datos: familiar, cargando } = useDocumento<Familiar>(`${rutas.familiares(pacienteId)}/${id}`);
  const [ocupado, setOcupado] = useState<'imprimir' | 'compartir' | null>(null);

  if (cargando) return <Cargando />;
  if (!familiar) {
    return (
      <PantallaCuidador>
        <Vacio icono="account-question" texto="No se encontró a este familiar." />
      </PantallaCuidador>
    );
  }

  const ejecutar = async (accion: 'imprimir' | 'compartir') => {
    setOcupado(accion);
    try {
      const html = hojaParaImprimir(familiar);
      if (accion === 'imprimir') {
        await Print.printAsync({ html });
      } else {
        const { uri } = await Print.printToFileAsync({ html });
        await Sharing.shareAsync(uri, { mimeType: 'application/pdf', dialogTitle: `QR de ${familiar.nombre}` });
      }
    } catch (error) {
      Alert.alert('No se pudo', error instanceof Error ? error.message : 'Intenta de nuevo.');
    } finally {
      setOcupado(null);
    }
  };

  return (
    <PantallaCuidador>
      <Tarjeta>
        <View style={estilos.vista}>
          <Avatar nombre={familiar.nombre} foto={familiar.foto} tamano={120} cuadrado />
          <Text style={estilos.nombre}>{familiar.nombre}</Text>
          {!!familiar.parentesco && <Text style={estilos.parentesco}>{familiar.parentesco}</Text>}
          <CodigoQR valor={qrDeFamiliar(familiar.id)} tamano={200} />
        </View>
      </Tarjeta>
      <TextoSuave>
        Imprime este código y pégalo junto a una foto de {familiar.nombre}, en el refrigerador o en
        su cartera. Cuando {paciente.nombre} lo escanee con su app (Mi familia → Escanear un código),
        verá quién es y lo escuchará en voz alta. El código no contiene datos personales: solo
        funciona con la app de {paciente.nombre}.
      </TextoSuave>
      <View style={estilosComunes.filaBotones}>
        <Boton
          texto="Imprimir"
          icono="printer"
          onPress={() => ejecutar('imprimir')}
          cargando={ocupado === 'imprimir'}
        />
        {Platform.OS !== 'web' && (
          <Boton
            texto="Compartir PDF"
            icono="share-variant"
            variante="secundario"
            onPress={() => ejecutar('compartir')}
            cargando={ocupado === 'compartir'}
          />
        )}
      </View>
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  vista: { alignItems: 'center', gap: 6, paddingVertical: 8 },
  nombre: { fontSize: 26, fontWeight: '800', color: colores.texto },
  parentesco: { fontSize: 18, fontWeight: '700', color: colores.primario },
});
````

### src/app/cuidador/invitar.tsx

````tsx
import { useState } from 'react';
import { Share, StyleSheet, Text, View } from 'react-native';

import {
  Boton,
  Chips,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { HORAS_VIGENCIA_CODIGO } from '@/config';
import { crearCodigo } from '@/datos/api';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import { ROLES, type Rol } from '@/tipos';

/** Invita a otro familiar, al médico o a un vecino a formar parte del equipo de cuidado. */
export default conPaciente(function Invitar({ paciente, pacienteId }) {
  const [rol, setRol] = useState<Rol>('familiar');
  const [codigo, setCodigo] = useState<string | null>(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const generar = async () => {
    setCargando(true);
    setError(null);
    try {
      setCodigo(await crearCodigo(pacienteId, paciente.nombre, 'cuidador', rol));
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo crear la invitación.');
    } finally {
      setCargando(false);
    }
  };

  const compartir = () =>
    Share.share({
      message:
        `Te invito a cuidar a ${paciente.nombre} con la app Memoria Cuidador. ` +
        `Crea tu cuenta y usa el código ${codigo} (vence en ${HORAS_VIGENCIA_CODIGO} horas).`,
    });

  const descripcion = ROLES.find((r) => r.valor === rol)?.descripcion;

  return (
    <PantallaCuidador>
      <Tarjeta titulo="¿A QUIÉN INVITAS?">
        <Chips
          opciones={ROLES.map((r) => ({ valor: r.valor, texto: r.nombre }))}
          valor={rol}
          onCambiar={(nuevo) => {
            setRol(nuevo);
            setCodigo(null);
          }}
        />
        {descripcion && <TextoSuave>{descripcion}</TextoSuave>}
        <Boton texto="Crear código de invitación" icono="ticket-account" onPress={generar} cargando={cargando} />
      </Tarjeta>
      {codigo && (
        <Tarjeta>
          <View style={estilos.centro}>
            <TextoSuave>Código de invitación</TextoSuave>
            <Text style={estilos.codigo}>{codigo}</Text>
            <TextoSuave>
              La otra persona instala Memoria Cuidador, crea su cuenta y elige “Me invitaron a un
              equipo”.
            </TextoSuave>
          </View>
          <Boton texto="Compartir invitación" icono="share-variant" variante="secundario" onPress={compartir} />
        </Tarjeta>
      )}
      <MensajeError texto={error} />
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  centro: { alignItems: 'center', gap: 6 },
  codigo: { fontSize: 34, fontWeight: '900', letterSpacing: 6, color: colores.texto },
});
````

### src/app/cuidador/login.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useState } from 'react';
import { Pressable, StyleSheet, Text, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

import { Boton, Campo, Chips, MensajeError, PantallaCuidador, Tarjeta } from '@/componentes/cuidador/ui';
import { iniciarSesion, recuperarContrasena, registrarCuidador } from '@/datos/api';
import { cuidador as colores } from '@/tema';

type Modo = 'entrar' | 'registro';

function mensajeDeError(error: unknown): string {
  const codigo = (error as { code?: string })?.code ?? '';
  if (codigo.includes('invalid-credential') || codigo.includes('wrong-password')) {
    return 'Correo o contraseña incorrectos.';
  }
  if (codigo.includes('email-already-in-use')) return 'Ya existe una cuenta con ese correo.';
  if (codigo.includes('weak-password')) return 'La contraseña debe tener al menos 6 caracteres.';
  if (codigo.includes('invalid-email')) return 'El correo no es válido.';
  if (codigo.includes('user-not-found')) return 'No hay ninguna cuenta con ese correo.';
  if (codigo.includes('too-many-requests')) return 'Demasiados intentos. Espera unos minutos.';
  if (codigo.includes('network')) return 'Sin conexión a internet.';
  return 'No se pudo completar. Intenta de nuevo.';
}

export default function Login() {
  const margen = useSafeAreaInsets();
  const [modo, setModo] = useState<Modo>('entrar');
  const [nombre, setNombre] = useState('');
  const [telefono, setTelefono] = useState('');
  const [correo, setCorreo] = useState('');
  const [contrasena, setContrasena] = useState('');
  const [enviando, setEnviando] = useState(false);
  const [recuperando, setRecuperando] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [aviso, setAviso] = useState<string | null>(null);

  const recuperar = async () => {
    setError(null);
    setAviso(null);
    if (!correo.trim()) {
      setError('Escribe arriba el correo de tu cuenta y vuelve a tocar "¿Olvidaste tu contraseña?".');
      return;
    }
    setRecuperando(true);
    try {
      await recuperarContrasena(correo);
      setAviso(
        `Te enviamos un correo a ${correo.trim()} con un enlace para crear una contraseña nueva. ` +
          'Si no lo ves en unos minutos, revisa la carpeta de spam.',
      );
    } catch (e) {
      setError(mensajeDeError(e));
    } finally {
      setRecuperando(false);
    }
  };

  const enviar = async () => {
    setError(null);
    setAviso(null);
    if (modo === 'registro' && !nombre.trim()) {
      setError('Escribe tu nombre.');
      return;
    }
    setEnviando(true);
    try {
      // Al iniciar sesión el layout cambia solo de pantalla.
      if (modo === 'entrar') await iniciarSesion(correo, contrasena);
      else await registrarCuidador({ nombre: nombre.trim(), telefono: telefono.trim() }, correo, contrasena);
    } catch (e) {
      setError(mensajeDeError(e));
      setEnviando(false);
    }
  };

  return (
    <View style={[estilos.fondo, { paddingTop: margen.top }]}>
      <PantallaCuidador>
        <View style={estilos.marca}>
          <MaterialCommunityIcons name="hand-heart" size={56} color={colores.primario} />
          <Text style={estilos.titulo}>Memoria Cuidador</Text>
          <Text style={estilos.subtitulo}>
            Cuida a tu familiar: ubicación, medicinas, agenda y emergencias en un solo lugar.
          </Text>
        </View>
        <Tarjeta>
          <Chips
            opciones={[
              { valor: 'entrar', texto: 'Ya tengo cuenta' },
              { valor: 'registro', texto: 'Crear cuenta' },
            ]}
            valor={modo}
            onCambiar={setModo}
          />
          {modo === 'registro' && (
            <>
              <Campo etiqueta="Tu nombre" value={nombre} onChangeText={setNombre} placeholder="Ana López" />
              <Campo
                etiqueta="Tu teléfono"
                value={telefono}
                onChangeText={setTelefono}
                keyboardType="phone-pad"
                placeholder="Con lada, ej. +52 55 1234 5678"
              />
            </>
          )}
          <Campo
            etiqueta="Correo"
            value={correo}
            onChangeText={setCorreo}
            keyboardType="email-address"
            autoCapitalize="none"
            autoComplete="email"
          />
          <Campo
            etiqueta="Contraseña"
            value={contrasena}
            onChangeText={setContrasena}
            secureTextEntry
            autoComplete={modo === 'entrar' ? 'current-password' : 'new-password'}
          />
          <MensajeError texto={error} />
          {aviso && <Text style={estilos.aviso}>{aviso}</Text>}
          <Boton
            texto={modo === 'entrar' ? 'Entrar' : 'Crear cuenta'}
            icono={modo === 'entrar' ? 'login' : 'account-plus'}
            onPress={enviar}
            cargando={enviando}
            desactivado={!correo || !contrasena}
          />
          {modo === 'entrar' && (
            <Pressable
              onPress={recuperar}
              disabled={recuperando}
              accessibilityRole="button"
              hitSlop={8}
              style={estilos.olvide}
            >
              <Text style={estilos.textoOlvide}>
                {recuperando ? 'Enviando correo…' : '¿Olvidaste tu contraseña?'}
              </Text>
            </Pressable>
          )}
        </Tarjeta>
      </PantallaCuidador>
    </View>
  );
}

const estilos = StyleSheet.create({
  fondo: { flex: 1, backgroundColor: colores.fondo },
  marca: { alignItems: 'center', gap: 6, paddingVertical: 24 },
  titulo: { fontSize: 28, fontWeight: '800', color: colores.texto },
  subtitulo: { fontSize: 15, color: colores.textoSuave, textAlign: 'center', maxWidth: 320 },
  aviso: { fontSize: 14, fontWeight: '600', color: colores.exito, lineHeight: 20 },
  olvide: { alignSelf: 'center', paddingVertical: 6 },
  textoOlvide: { fontSize: 15, fontWeight: '700', color: colores.primario },
});
````

### src/app/cuidador/medicamento/[id].tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useLocalSearchParams, useRouter } from 'expo-router';
import { useState } from 'react';
import { Pressable, StyleSheet, Switch, Text, View } from 'react-native';

import { Cargando } from '@/componentes/Cargando';
import { confirmar } from '@/componentes/cuidador/confirmar';
import { SelectorFoto } from '@/componentes/cuidador/SelectorFoto';
import {
  Boton,
  Campo,
  Chips,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { borrar, guardarMedicamento, rutas } from '@/datos/api';
import { useDocumento } from '@/datos/hooks';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import type { Medicamento } from '@/tipos';
import { aMinutos, horaAmigable, normalizarHora } from '@/utilidades/fechas';

const HORAS_COMUNES = ['08:00', '14:00', '20:00', '22:00'];

export default conPaciente(function EditarMedicamento({ pacienteId }) {
  const { id } = useLocalSearchParams<{ id: string }>();
  const nuevo = id === 'nuevo';
  const { datos, cargando } = useDocumento<Medicamento>(
    nuevo ? null : `${rutas.medicamentos(pacienteId)}/${id}`,
  );
  if (cargando) return <Cargando />;
  return <Formulario pacienteId={pacienteId} id={nuevo ? undefined : id} inicial={datos} />;
});

function Formulario({
  pacienteId,
  id,
  inicial,
}: {
  pacienteId: string;
  id?: string;
  inicial: Medicamento | null;
}) {
  const router = useRouter();
  const [foto, setFoto] = useState(inicial?.foto ?? null);
  const [nombre, setNombre] = useState(inicial?.nombre ?? '');
  const [dosis, setDosis] = useState(inicial?.dosis ?? '');
  const [horarios, setHorarios] = useState<string[]>(inicial?.horarios ?? []);
  const [horaNueva, setHoraNueva] = useState('');
  const [indicaciones, setIndicaciones] = useState(inicial?.indicaciones ?? '');
  const [activo, setActivo] = useState(inicial?.activo ?? true);
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const agregarHora = (texto: string) => {
    const hora = normalizarHora(texto);
    if (!hora) {
      setError('Escribe la hora como 08:00 o 20:30.');
      return;
    }
    setError(null);
    setHorarios((actuales) =>
      [...new Set([...actuales, hora])].sort((a, b) => aMinutos(a) - aMinutos(b)),
    );
    setHoraNueva('');
  };

  const guardar = async () => {
    if (!nombre.trim() || horarios.length === 0) {
      setError('Falta el nombre o al menos un horario.');
      return;
    }
    setGuardando(true);
    setError(null);
    try {
      await guardarMedicamento(
        pacienteId,
        {
          nombre: nombre.trim(),
          dosis: dosis.trim(),
          horarios,
          indicaciones: indicaciones.trim(),
          foto,
          activo,
        },
        id,
      );
      router.back();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar.');
      setGuardando(false);
    }
  };

  const eliminar = async () => {
    if (!id || !(await confirmar(`¿Borrar ${nombre}?`, 'Se quitarán sus recordatorios.'))) return;
    await borrar(`${rutas.medicamentos(pacienteId)}/${id}`);
    router.back();
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="FOTO DE LA PASTILLA O LA CAJA">
        <TextoSuave>Ayuda a que la persona reconozca cuál tomar.</TextoSuave>
        <SelectorFoto nombre={nombre} foto={foto} onCambiar={setFoto} />
      </Tarjeta>
      <Tarjeta titulo="MEDICAMENTO">
        <Campo etiqueta="Nombre" value={nombre} onChangeText={setNombre} placeholder="Donepezilo" />
        <Campo etiqueta="Dosis" value={dosis} onChangeText={setDosis} placeholder="1 tableta de 10 mg" />
        <Campo
          etiqueta="Indicaciones"
          value={indicaciones}
          onChangeText={setIndicaciones}
          placeholder="Con el desayuno"
        />
        <View style={estilos.fila}>
          <Text style={estilos.etiqueta}>Recordatorios activos</Text>
          <Switch value={activo} onValueChange={setActivo} />
        </View>
      </Tarjeta>
      <Tarjeta titulo="HORARIOS">
        {horarios.length === 0 && <TextoSuave>Agrega al menos una hora.</TextoSuave>}
        {horarios.map((hora) => (
          <View key={hora} style={estilos.fila}>
            <Text style={estilos.hora}>{horaAmigable(hora)}</Text>
            <Pressable
              onPress={() => setHorarios((actuales) => actuales.filter((h) => h !== hora))}
              accessibilityRole="button"
              accessibilityLabel={`Quitar ${hora}`}
              hitSlop={10}
            >
              <MaterialCommunityIcons name="close-circle" size={24} color={colores.peligro} />
            </Pressable>
          </View>
        ))}
        <Chips
          opciones={HORAS_COMUNES.map((h) => ({ valor: h, texto: h }))}
          valor={null}
          onCambiar={agregarHora}
        />
        <View style={estilos.fila}>
          <View style={estilos.flex}>
            <Campo
              etiqueta="Otra hora"
              value={horaNueva}
              onChangeText={setHoraNueva}
              placeholder="20:30"
              keyboardType="numbers-and-punctuation"
              maxLength={5}
            />
          </View>
          <Boton texto="Agregar" compacto variante="secundario" onPress={() => agregarHora(horaNueva)} />
        </View>
      </Tarjeta>
      <MensajeError texto={error} />
      <Boton texto="Guardar" icono="content-save" onPress={guardar} cargando={guardando} />
      {id && <Boton texto="Borrar" icono="delete" variante="peligro" onPress={eliminar} />}
    </PantallaCuidador>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', alignItems: 'flex-end', justifyContent: 'space-between', gap: 10 },
  flex: { flex: 1 },
  etiqueta: { fontSize: 15, fontWeight: '700', color: colores.texto, alignSelf: 'center' },
  hora: { fontSize: 17, fontWeight: '700', color: colores.texto },
});
````

### src/app/cuidador/paciente-datos.tsx

````tsx
import { useRouter } from 'expo-router';
import { useState } from 'react';

import { SelectorFoto } from '@/componentes/cuidador/SelectorFoto';
import {
  Boton,
  Campo,
  MensajeError,
  PantallaCuidador,
  Tarjeta,
  TextoSuave,
} from '@/componentes/cuidador/ui';
import { NUMERO_EMERGENCIA } from '@/config';
import { actualizarPaciente } from '@/datos/api';
import { conPaciente } from '@/datos/sesion-cuidador';

export default conPaciente(function DatosPaciente({ paciente, pacienteId }) {
  const router = useRouter();
  const [foto, setFoto] = useState(paciente.foto ?? null);
  const [nombre, setNombre] = useState(paciente.nombre);
  const [telefono, setTelefono] = useState(paciente.telefono ?? '');
  const [contactoNombre, setContactoNombre] = useState(paciente.contactoPrincipal?.nombre ?? '');
  const [contactoTelefono, setContactoTelefono] = useState(paciente.contactoPrincipal?.telefono ?? '');
  const [emergencia, setEmergencia] = useState(paciente.numeroEmergencia ?? NUMERO_EMERGENCIA);
  const [guardando, setGuardando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const guardar = async () => {
    if (!nombre.trim()) {
      setError('Escribe el nombre.');
      return;
    }
    setGuardando(true);
    try {
      await actualizarPaciente(pacienteId, {
        foto,
        nombre: nombre.trim(),
        telefono: telefono.trim(),
        contactoPrincipal:
          contactoNombre.trim() && contactoTelefono.trim()
            ? { nombre: contactoNombre.trim(), telefono: contactoTelefono.trim() }
            : null,
        numeroEmergencia: emergencia.trim() || NUMERO_EMERGENCIA,
      });
      router.back();
    } catch (e) {
      setError(e instanceof Error ? e.message : 'No se pudo guardar.');
      setGuardando(false);
    }
  };

  return (
    <PantallaCuidador>
      <Tarjeta titulo="PERSONA">
        <SelectorFoto nombre={nombre} foto={foto} onCambiar={setFoto} />
        <Campo etiqueta="Nombre (como le gusta que le digan)" value={nombre} onChangeText={setNombre} />
        <Campo
          etiqueta="Su teléfono"
          value={telefono}
          onChangeText={setTelefono}
          keyboardType="phone-pad"
          placeholder="Con lada, ej. +52 55 1234 5678"
        />
      </Tarjeta>
      <Tarjeta titulo="CONTACTO PRINCIPAL">
        <TextoSuave>
          Es a quien llama el botón verde de su pantalla de inicio y quien recibe la llamada al
          presionar “Necesito ayuda”.
        </TextoSuave>
        <Campo etiqueta="Nombre" value={contactoNombre} onChangeText={setContactoNombre} placeholder="Ana" />
        <Campo
          etiqueta="Teléfono"
          value={contactoTelefono}
          onChangeText={setContactoTelefono}
          keyboardType="phone-pad"
        />
      </Tarjeta>
      <Tarjeta titulo="NÚMERO DE EMERGENCIAS">
        <Campo etiqueta="Número" value={emergencia} onChangeText={setEmergencia} keyboardType="phone-pad" />
      </Tarjeta>
      <MensajeError texto={error} />
      <Boton texto="Guardar" icono="content-save" onPress={guardar} cargando={guardando} />
    </PantallaCuidador>
  );
});
````

### src/app/cuidador/vincular-celular.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { useCallback, useEffect, useState } from 'react';
import { StyleSheet, Text, View } from 'react-native';

import { CodigoQR } from '@/componentes/CodigoQR';
import { confirmar } from '@/componentes/cuidador/confirmar';
import { Boton, MensajeError, PantallaCuidador, Tarjeta, TextoSuave } from '@/componentes/cuidador/ui';
import { HORAS_VIGENCIA_CODIGO } from '@/config';
import { actualizarPaciente, crearCodigo } from '@/datos/api';
import { conPaciente } from '@/datos/sesion-cuidador';
import { cuidador as colores } from '@/tema';
import { qrDeVinculo } from '@/utilidades/qr';

export default conPaciente(function VincularCelular({ paciente, pacienteId }) {
  const [codigo, setCodigo] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const vinculado = !!paciente.dispositivoUid;

  const generar = useCallback(() => {
    setError(null);
    crearCodigo(pacienteId, paciente.nombre, 'dispositivo')
      .then(setCodigo)
      .catch((e) => setError(e instanceof Error ? e.message : 'No se pudo crear el código.'));
  }, [pacienteId, paciente.nombre]);

  useEffect(() => {
    if (!vinculado) generar();
  }, [vinculado, generar]);

  const desvincular = async () => {
    if (!(await confirmar('¿Desvincular su celular?', 'Dejarás de ver su ubicación.', 'Desvincular'))) {
      return;
    }
    await actualizarPaciente(pacienteId, { dispositivoUid: null });
  };

  return (
    <PantallaCuidador>
      {vinculado && (
        <Tarjeta fondo={colores.exitoSuave}>
          <View style={estilos.fila}>
            <MaterialCommunityIcons name="cellphone-check" size={32} color={colores.exito} />
            <Text style={estilos.ok}>El celular de {paciente.nombre} está vinculado.</Text>
          </View>
          <Boton texto="Vincular otro celular" variante="secundario" compacto onPress={generar} />
          <Boton texto="Desvincular" variante="peligro" compacto onPress={desvincular} />
        </Tarjeta>
      )}

      {codigo && (
        <>
          <Tarjeta titulo="PASOS">
            <TextoSuave>1. Instala la app “Memoria” en el celular de {paciente.nombre}.</TextoSuave>
            <TextoSuave>2. Ábrela: te pedirá escanear un código.</TextoSuave>
            <TextoSuave>3. Escanea este código o escribe las 6 letras.</TextoSuave>
            <TextoSuave>
              4. Acepta los permisos de ubicación (elige “Todo el tiempo”) y de notificaciones.
            </TextoSuave>
          </Tarjeta>
          <Tarjeta>
            <View style={estilos.centro}>
              <CodigoQR valor={qrDeVinculo(codigo)} tamano={230} />
              <Text style={estilos.codigo}>{codigo}</Text>
              <TextoSuave>Vence en {HORAS_VIGENCIA_CODIGO} horas.</TextoSuave>
            </View>
          </Tarjeta>
        </>
      )}
      <MensajeError texto={error} />
    </PantallaCuidador>
  );
});

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', alignItems: 'center', gap: 10 },
  ok: { flex: 1, fontSize: 16, fontWeight: '700', color: colores.exito },
  centro: { alignItems: 'center', gap: 8 },
  codigo: { fontSize: 34, fontWeight: '900', letterSpacing: 6, color: colores.texto },
});
````

### src/app/cuidador/_layout.tsx

````tsx
import { Stack } from 'expo-router';
import { useEffect } from 'react';

import { Cargando } from '@/componentes/Cargando';
import { VigilanteAlertas } from '@/componentes/cuidador/VigilanteAlertas';
import { SesionCuidadorProvider, useSesionCuidador } from '@/datos/sesion-cuidador';
import { prepararNotificaciones } from '@/servicios/notificaciones';
import { cuidador as colores } from '@/tema';

export default function LayoutCuidador() {
  return (
    <SesionCuidadorProvider>
      <NavegacionCuidador />
    </SesionCuidadorProvider>
  );
}

function NavegacionCuidador() {
  const { cargando, uid, paciente } = useSesionCuidador();

  useEffect(() => {
    prepararNotificaciones().catch((error) => console.warn('Notificaciones no disponibles:', error));
  }, []);

  if (cargando) return <Cargando fondo={colores.fondo} />;

  const conSesion = !!uid;
  const conPaciente = conSesion && !!paciente;
  return (
    <>
      <Stack
        screenOptions={{
          headerTintColor: colores.primario,
          headerTitleStyle: { color: colores.texto },
          contentStyle: { backgroundColor: colores.fondo },
          headerBackButtonDisplayMode: 'minimal',
        }}
      >
        {/* Sin sesión → login; con sesión pero sin paciente → bienvenida; si no, las pestañas. */}
        <Stack.Protected guard={conPaciente}>
          <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
          <Stack.Screen name="familiar/[id]" options={{ title: 'Familiar' }} />
          <Stack.Screen name="familiar-qr/[id]" options={{ title: 'Código QR' }} />
          <Stack.Screen name="medicamento/[id]" options={{ title: 'Medicamento' }} />
          <Stack.Screen name="evento/[id]" options={{ title: 'Actividad' }} />
          <Stack.Screen name="vincular-celular" options={{ title: 'Celular del paciente' }} />
          <Stack.Screen name="invitar" options={{ title: 'Invitar al equipo' }} />
          <Stack.Screen name="paciente-datos" options={{ title: 'Datos del paciente' }} />
          <Stack.Screen name="bitacora" options={{ title: 'Bitácora' }} />
        </Stack.Protected>
        <Stack.Protected guard={conSesion}>
          <Stack.Screen name="bienvenida" options={{ title: 'Agregar paciente' }} />
        </Stack.Protected>
        <Stack.Protected guard={!conSesion}>
          <Stack.Screen name="login" options={{ headerShown: false }} />
        </Stack.Protected>
      </Stack>
      {conPaciente && <VigilanteAlertas />}
    </>
  );
}
````

### src/componentes/cuidador/confirmar.ts

````ts
import { Alert, Platform } from 'react-native';

/** Pregunta antes de una acción que no se puede deshacer, como borrar. */
export function confirmar(titulo: string, mensaje: string, accion = 'Borrar'): Promise<boolean> {
  if (Platform.OS === 'web') return Promise.resolve(window.confirm(`${titulo}\n\n${mensaje}`));
  return new Promise((resolver) =>
    Alert.alert(titulo, mensaje, [
      { text: 'Cancelar', style: 'cancel', onPress: () => resolver(false) },
      { text: accion, style: 'destructive', onPress: () => resolver(true) },
    ]),
  );
}
````

### src/componentes/cuidador/EstadoDosis.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import { StyleSheet, Text, View } from 'react-native';

import { cuidador as colores, type NombreIcono } from '@/tema';
import type { EstadoDosis } from '@/utilidades/fechas';

const ESTILO: Record<EstadoDosis, { texto: string; icono: NombreIcono; color: string; fondo: string }> = {
  tomada: { texto: 'Tomada', icono: 'check-circle', color: colores.exito, fondo: colores.exitoSuave },
  pendiente: { texto: 'Más tarde', icono: 'clock-outline', color: colores.textoSuave, fondo: colores.fondo },
  toca: { texto: 'Le toca ahora', icono: 'bell-ring', color: colores.aviso, fondo: colores.avisoSuave },
  olvidada: { texto: 'No confirmada', icono: 'alert-circle', color: colores.peligro, fondo: colores.peligroSuave },
};

export function EtiquetaDosis({ estado }: { estado: EstadoDosis }) {
  const { texto, icono, color, fondo } = ESTILO[estado];
  return (
    <View style={[estilos.etiqueta, { backgroundColor: fondo }]}>
      <MaterialCommunityIcons name={icono} size={16} color={color} />
      <Text style={[estilos.texto, { color }]}>{texto}</Text>
    </View>
  );
}

const estilos = StyleSheet.create({
  etiqueta: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
  },
  texto: { fontSize: 13, fontWeight: '700' },
});
````

### src/componentes/cuidador/SelectorFoto.tsx

````tsx
import { Alert, StyleSheet, View } from 'react-native';

import { Avatar } from '@/componentes/Avatar';
import { elegirFoto } from '@/servicios/fotos';

import { Boton } from './ui';

interface Props {
  nombre: string;
  foto: string | null;
  onCambiar: (foto: string | null) => void;
}

export function SelectorFoto({ nombre, foto, onCambiar }: Props) {
  const tomar = async (origen: 'camara' | 'galeria') => {
    try {
      const nueva = await elegirFoto(origen);
      if (nueva) onCambiar(nueva);
    } catch (error) {
      Alert.alert('Foto', error instanceof Error ? error.message : 'No se pudo cargar la foto.');
    }
  };

  return (
    <View style={estilos.fila}>
      <Avatar nombre={nombre || '?'} foto={foto} tamano={96} cuadrado />
      <View style={estilos.botones}>
        <Boton texto="Tomar foto" icono="camera" variante="secundario" compacto onPress={() => tomar('camara')} />
        <Boton texto="Elegir de galería" icono="image" variante="secundario" compacto onPress={() => tomar('galeria')} />
        {foto && <Boton texto="Quitar" icono="close" variante="peligro" compacto onPress={() => onCambiar(null)} />}
      </View>
    </View>
  );
}

const estilos = StyleSheet.create({
  fila: { flexDirection: 'row', alignItems: 'center', gap: 14 },
  botones: { flex: 1, gap: 8 },
});
````

### src/componentes/cuidador/ui.tsx

````tsx
import MaterialCommunityIcons from '@expo/vector-icons/MaterialCommunityIcons';
import type { ReactNode } from 'react';
import {
  ActivityIndicator,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
  type TextInputProps,
} from 'react-native';

import { cuidador as colores, type NombreIcono } from '@/tema';

export function PantallaCuidador({ children }: { children: ReactNode }) {
  return (
    <ScrollView
      style={estilos.pantalla}
      contentContainerStyle={estilos.contenido}
      keyboardShouldPersistTaps="handled"
    >
      {children}
    </ScrollView>
  );
}

export function Tarjeta({
  children,
  titulo,
  fondo,
}: {
  children: ReactNode;
  titulo?: string;
  fondo?: string;
}) {
  return (
    <View style={[estilos.tarjeta, fondo ? { backgroundColor: fondo, borderColor: fondo } : null]}>
      {titulo && <Text style={estilos.tituloTarjeta}>{titulo}</Text>}
      {children}
    </View>
  );
}

type Variante = 'primario' | 'secundario' | 'peligro' | 'exito';

const COLOR_VARIANTE: Record<Variante, { fondo: string; texto: string; borde: string }> = {
  primario: { fondo: colores.primario, texto: '#FFFFFF', borde: colores.primario },
  secundario: { fondo: colores.tarjeta, texto: colores.primario, borde: colores.borde },
  peligro: { fondo: colores.tarjeta, texto: colores.peligro, borde: colores.peligro },
  exito: { fondo: colores.exito, texto: '#FFFFFF', borde: colores.exito },
};

export function Boton({
  texto,
  icono,
  onPress,
  variante = 'primario',
  cargando = false,
  desactivado = false,
  compacto = false,
}: {
  texto: string;
  icono?: NombreIcono;
  onPress: () => void;
  variante?: Variante;
  cargando?: boolean;
  desactivado?: boolean;
  compacto?: boolean;
}) {
  const color = COLOR_VARIANTE[variante];
  const inactivo = desactivado || cargando;
  return (
    <Pressable
      onPress={onPress}
      disabled={inactivo}
      accessibilityRole="button"
      accessibilityState={{ disabled: inactivo, busy: cargando }}
      style={({ pressed }) => [
        estilos.boton,
        compacto && estilos.botonCompacto,
        { backgroundColor: color.fondo, borderColor: color.borde },
        (pressed || inactivo) && estilos.presionado,
      ]}
    >
      {cargando ? (
        <ActivityIndicator color={color.texto} />
      ) : (
        icono && <MaterialCommunityIcons name={icono} size={compacto ? 18 : 22} color={color.texto} />
      )}
      <Text style={[estilos.textoBoton, compacto && estilos.textoCompacto, { color: color.texto }]}>
        {texto}
      </Text>
    </Pressable>
  );
}

export function Campo({ etiqueta, ...props }: { etiqueta: string } & TextInputProps) {
  return (
    <View style={estilos.campo}>
      <Text style={estilos.etiqueta}>{etiqueta}</Text>
      <TextInput
        placeholderTextColor="#9AA5AE"
        {...props}
        style={[estilos.entrada, props.multiline && estilos.entradaMultilinea]}
        accessibilityLabel={etiqueta}
      />
    </View>
  );
}

export function Chips<T extends string>({
  opciones,
  valor,
  onCambiar,
}: {
  opciones: { valor: T; texto: string; icono?: NombreIcono }[];
  valor: T | null;
  onCambiar: (valor: T) => void;
}) {
  return (
    <View style={estilos.chips}>
      {opciones.map((opcion) => {
        const activo = opcion.valor === valor;
        return (
          <Pressable
            key={opcion.valor}
            onPress={() => onCambiar(opcion.valor)}
            accessibilityRole="button"
            accessibilityState={{ selected: activo }}
            style={[estilos.chip, activo && estilos.chipActivo]}
          >
            {opcion.icono && (
              <MaterialCommunityIcons
                name={opcion.icono}
                size={16}
                color={activo ? '#FFFFFF' : colores.texto}
              />
            )}
            <Text style={[estilos.textoChip, activo && estilos.textoChipActivo]}>{opcion.texto}</Text>
          </Pressable>
        );
      })}
    </View>
  );
}

export function Fila({
  izquierda,
  titulo,
  subtitulo,
  derecha,
  onPress,
}: {
  izquierda?: ReactNode;
  titulo: string;
  subtitulo?: string;
  derecha?: ReactNode;
  onPress?: () => void;
}) {
  // `derecha` va fuera del Pressable: suele ser otro botón, y un botón dentro de otro
  // no se puede tocar bien (y en la versión web ni siquiera es válido).
  return (
    <View style={estilos.fila}>
      <Pressable
        onPress={onPress}
        disabled={!onPress}
        accessibilityRole={onPress ? 'button' : undefined}
        style={({ pressed }) => [estilos.filaPrincipal, pressed && estilos.presionado]}
      >
        {izquierda}
        <View style={estilos.textosFila}>
          <Text style={estilos.tituloFila}>{titulo}</Text>
          {!!subtitulo && <Text style={estilos.subtituloFila}>{subtitulo}</Text>}
        </View>
        {!derecha && onPress && (
          <MaterialCommunityIcons name="chevron-right" size={24} color={colores.textoSuave} />
        )}
      </Pressable>
      {derecha}
    </View>
  );
}

export function Vacio({ icono, texto }: { icono: NombreIcono; texto: string }) {
  return (
    <View style={estilos.vacio}>
      <MaterialCommunityIcons name={icono} size={40} color={colores.textoSuave} />
      <Text style={estilos.textoVacio}>{texto}</Text>
    </View>
  );
}

export function TextoSuave({ children }: { children: ReactNode }) {
  return <Text style={estilos.textoSuave}>{children}</Text>;
}

export function MensajeError({ texto }: { texto: string | null }) {
  if (!texto) return null;
  return <Text style={estilos.error}>{texto}</Text>;
}

export const estilosComunes = StyleSheet.create({
  filaBotones: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  titulo: { fontSize: 22, fontWeight: '800', color: colores.texto },
});

const estilos = StyleSheet.create({
  pantalla: { flex: 1, backgroundColor: colores.fondo },
  contenido: { padding: 16, gap: 14, paddingBottom: 40 },
  tarjeta: {
    backgroundColor: colores.tarjeta,
    borderRadius: 14,
    borderWidth: 1,
    borderColor: colores.borde,
    padding: 16,
    gap: 10,
  },
  tituloTarjeta: { fontSize: 13, fontWeight: '800', color: colores.textoSuave, letterSpacing: 0.6 },
  boton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    minHeight: 48,
    paddingHorizontal: 16,
    borderRadius: 12,
    borderWidth: 1.5,
  },
  botonCompacto: { minHeight: 38, paddingHorizontal: 12, borderRadius: 10 },
  presionado: { opacity: 0.6 },
  textoBoton: { fontSize: 16, fontWeight: '700' },
  textoCompacto: { fontSize: 14 },
  campo: { gap: 6 },
  etiqueta: { fontSize: 14, fontWeight: '700', color: colores.texto },
  entrada: {
    borderWidth: 1,
    borderColor: colores.borde,
    borderRadius: 10,
    paddingHorizontal: 12,
    paddingVertical: 10,
    fontSize: 16,
    color: colores.texto,
    backgroundColor: '#FFFFFF',
  },
  entradaMultilinea: { minHeight: 90, textAlignVertical: 'top' },
  chips: { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
  chip: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: 20,
    borderWidth: 1,
    borderColor: colores.borde,
    backgroundColor: '#FFFFFF',
  },
  chipActivo: { backgroundColor: colores.primario, borderColor: colores.primario },
  textoChip: { fontSize: 14, color: colores.texto, fontWeight: '600' },
  textoChipActivo: { color: '#FFFFFF' },
  fila: { flexDirection: 'row', alignItems: 'center', gap: 12, paddingVertical: 8 },
  filaPrincipal: { flex: 1, flexDirection: 'row', alignItems: 'center', gap: 12 },
  textosFila: { flex: 1 },
  tituloFila: { fontSize: 16, fontWeight: '700', color: colores.texto },
  subtituloFila: { fontSize: 14, color: colores.textoSuave },
  vacio: { alignItems: 'center', gap: 8, paddingVertical: 20 },
  textoVacio: { fontSize: 15, color: colores.textoSuave, textAlign: 'center' },
  textoSuave: { fontSize: 14, color: colores.textoSuave, lineHeight: 20 },
  error: { fontSize: 14, fontWeight: '700', color: colores.peligro },
});
````

### src/componentes/cuidador/VigilanteAlertas.tsx

````tsx
import * as Haptics from 'expo-haptics';
import { useRouter } from 'expo-router';
import { useEffect, useRef, useState } from 'react';
import { Alert, AppState, Platform } from 'react-native';

import { rutas } from '@/datos/api';
import { useColeccion } from '@/datos/hooks';
import { useSesionCuidador } from '@/datos/sesion-cuidador';
import { llamar } from '@/servicios/llamadas';
import { avisoInmediato } from '@/servicios/notificaciones';
import type { Alerta } from '@/tipos';

/**
 * Mientras la app del cuidador está abierta, escucha las emergencias del paciente y avisa
 * al instante. Con la app cerrada el aviso llega por notificación push.
 */
export function VigilanteAlertas() {
  const router = useRouter();
  const { paciente } = useSesionCuidador();
  const { datos: alertas } = useColeccion<Alerta>(paciente ? rutas.alertas(paciente.id) : null, {
    ordenarPor: 'ts',
    descendente: true,
    limite: 5,
  });
  // Solo se avisan alertas nuevas, no las que ya estaban antes de abrir la app.
  const [desde] = useState(() => Date.now() - 60000);
  const avisadas = useRef(new Set<string>());

  useEffect(() => {
    if (!paciente) return;
    for (const alerta of alertas) {
      if (alerta.atendida || alerta.ts < desde || avisadas.current.has(alerta.id)) continue;
      avisadas.current.add(alerta.id);
      const titulo = `🚨 ${paciente.nombre} necesita ayuda`;
      Haptics.notificationAsync(Haptics.NotificationFeedbackType.Error).catch(() => {});
      if (AppState.currentState !== 'active') {
        avisoInmediato(titulo, 'Presionó el botón de emergencia.');
      }
      const verMapa = () => router.push('/cuidador/mapa');
      if (Platform.OS === 'web') {
        verMapa();
        continue;
      }
      Alert.alert(titulo, 'Presionó el botón de emergencia.', [
        { text: 'Ver en el mapa', onPress: verMapa },
        ...(paciente.telefono
          ? [{ text: `Llamar a ${paciente.nombre}`, onPress: () => llamar(paciente.telefono!) }]
          : []),
        { text: 'Cerrar', style: 'cancel' as const },
      ]);
    }
  }, [alertas, paciente, router, desde]);

  return null;
}
````

