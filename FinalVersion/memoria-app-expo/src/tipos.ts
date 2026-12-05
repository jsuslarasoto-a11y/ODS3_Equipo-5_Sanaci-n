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
