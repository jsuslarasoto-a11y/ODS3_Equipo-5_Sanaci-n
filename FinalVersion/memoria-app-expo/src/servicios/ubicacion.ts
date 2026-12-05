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
