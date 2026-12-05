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
