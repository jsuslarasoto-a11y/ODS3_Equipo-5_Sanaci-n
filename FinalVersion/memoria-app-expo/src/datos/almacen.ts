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
