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
