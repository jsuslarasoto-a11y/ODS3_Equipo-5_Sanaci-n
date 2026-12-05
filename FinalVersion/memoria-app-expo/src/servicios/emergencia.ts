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
