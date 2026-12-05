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
