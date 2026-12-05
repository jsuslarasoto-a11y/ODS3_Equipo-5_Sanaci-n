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
