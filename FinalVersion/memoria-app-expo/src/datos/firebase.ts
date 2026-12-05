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
