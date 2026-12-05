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
