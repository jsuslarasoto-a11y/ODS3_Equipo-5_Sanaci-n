import { diaISO, idToma, inicioDelDia } from '@/utilidades/fechas';

export const ID_PACIENTE_DEMO = 'demo';
export const UID_CUIDADOR_DEMO = 'demo-cuidador';

type Poner = (ruta: string, datos: Record<string, unknown>) => void;

/** Datos de ejemplo del modo demostración: María, su familia, medicinas y su día. */
export function sembrarDemo(poner: Poner) {
  const ahora = Date.now();
  const hoy = diaISO();
  const base = `pacientes/${ID_PACIENTE_DEMO}`;
  const casa = { lat: 19.4326, lng: -99.1332 };
  const minutos = (m: number) => m * 60000;

  // Un paseo de ida y vuelta durante las últimas tres horas.
  const recorrido = Array.from({ length: 13 }, (_, i) => {
    const avance = Math.sin((i / 12) * Math.PI);
    return {
      lat: casa.lat + avance * 0.004,
      lng: casa.lng + avance * 0.003 + (i > 6 ? 0.0008 : 0),
      ts: ahora - minutos(180 - i * 14),
    };
  });
  recorrido.forEach((punto, i) => poner(`${base}/recorrido/p${i}`, punto));
  const ultimo = recorrido[recorrido.length - 1];

  poner(`cuidadores/${UID_CUIDADOR_DEMO}`, { nombre: 'Ana López', telefono: '5551234567' });

  poner(base, {
    nombre: 'María',
    foto: null,
    telefono: '5559876543',
    contactoPrincipal: { nombre: 'Ana', telefono: '5551234567' },
    numeroEmergencia: '911',
    cuidadores: [UID_CUIDADOR_DEMO],
    roles: { [UID_CUIDADOR_DEMO]: 'familiar' },
    dispositivoUid: 'demo-dispositivo',
    ubicacion: { lat: ultimo.lat, lng: ultimo.lng, precision: 15, ts: ultimo.ts },
    bateria: 0.64,
    creado: ahora,
  });

  poner(`${base}/equipo/${UID_CUIDADOR_DEMO}`, {
    nombre: 'Ana López',
    telefono: '5551234567',
    rol: 'familiar',
  });
  poner(`${base}/equipo/dr-ramirez`, { nombre: 'Dr. Ramírez', telefono: '5550001111', rol: 'medico' });
  poner(`${base}/equipo/don-luis`, { nombre: 'Don Luis (vecino)', telefono: '5550002222', rol: 'vecino' });

  poner(`${base}/familiares/ana`, {
    nombre: 'Ana',
    parentesco: 'Hija',
    edad: 45,
    telefono: '5551234567',
    notas: 'Vive cerca y te visita los domingos. Le encanta cocinar contigo.',
    foto: null,
  });
  poner(`${base}/familiares/carlos`, {
    nombre: 'Carlos',
    parentesco: 'Nieto',
    edad: 17,
    telefono: '',
    notas: 'Es hijo de Ana. Estudia la preparatoria y juega fútbol.',
    foto: null,
  });
  poner(`${base}/familiares/roberto`, {
    nombre: 'Roberto',
    parentesco: 'Hermano',
    edad: 72,
    telefono: '5550003333',
    notas: 'Tu hermano menor. Le gusta platicar de cuando eran niños en el rancho.',
    foto: null,
  });

  poner(`${base}/medicamentos/donepezilo`, {
    nombre: 'Donepezilo',
    dosis: '1 tableta de 10 mg',
    horarios: ['08:00'],
    indicaciones: 'Con el desayuno.',
    foto: null,
    activo: true,
  });
  poner(`${base}/medicamentos/memantina`, {
    nombre: 'Memantina',
    dosis: '1 tableta de 10 mg',
    horarios: ['08:00', '20:00'],
    indicaciones: '',
    foto: null,
    activo: true,
  });
  poner(`${base}/medicamentos/vitamina-d`, {
    nombre: 'Vitamina D',
    dosis: '1 cápsula',
    horarios: ['14:00'],
    indicaciones: 'Con la comida.',
    foto: null,
    activo: true,
  });

  // Las pastillas de la mañana ya se tomaron (si ya pasó la mañana).
  const ochoYCinco = inicioDelDia() + minutos(8 * 60 + 5);
  if (ahora > ochoYCinco) {
    for (const medicamentoId of ['donepezilo', 'memantina']) {
      poner(`${base}/tomas/${idToma(hoy, medicamentoId, '08:00')}`, {
        medicamentoId,
        fecha: hoy,
        hora: '08:00',
        tomadaEn: ochoYCinco,
      });
    }
  }

  const eventos = [
    { id: 'desayuno', titulo: 'Desayuno', hora: '08:30', icono: 'comida' },
    { id: 'caminata', titulo: 'Caminata por el parque', hora: '10:00', icono: 'paseo' },
    { id: 'comida', titulo: 'Comida', hora: '14:00', icono: 'comida' },
    { id: 'visita', titulo: 'Visita de Ana', hora: '17:00', icono: 'visita', fecha: hoy },
    { id: 'cena', titulo: 'Cena', hora: '19:30', icono: 'comida' },
    { id: 'dormir', titulo: 'Hora de dormir', hora: '21:30', icono: 'dormir' },
  ];
  for (const { id, fecha, ...evento } of eventos) {
    poner(`${base}/agenda/${id}`, {
      ...evento,
      repetir: fecha ? 'unaVez' : 'diario',
      fecha: fecha ?? null,
      notas: '',
    });
  }

  poner(`${base}/bitacora/n1`, {
    texto: 'Durmió bien y desayunó completo. Preguntó por Roberto.',
    autor: 'Ana López',
    autorUid: UID_CUIDADOR_DEMO,
    ts: inicioDelDia() + minutos(9 * 60),
  });
}
