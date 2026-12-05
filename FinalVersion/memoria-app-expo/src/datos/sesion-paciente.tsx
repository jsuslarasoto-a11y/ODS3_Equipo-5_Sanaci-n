import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';

import { cancelarRecordatorios, programarRecordatorios } from '@/servicios/notificaciones';
import {
  detenerRastreo,
  iniciarRastreo,
  seguirEnPrimerPlano,
  type EstadoRastreo,
} from '@/servicios/ubicacion';
import type { Evento, Medicamento, Paciente } from '@/tipos';

import { pacienteDelDispositivo, recordarPacienteDelDispositivo } from './almacen';
import { asegurarSesionDispositivo, rutas, vincularDispositivo } from './api';
import { useColeccion, useDocumento } from './hooks';

interface SesionPaciente {
  cargando: boolean;
  pacienteId: string | null;
  paciente: Paciente | null;
  rastreo: EstadoRastreo;
  activarRastreo: () => Promise<void>;
  vincular: (codigo: string) => Promise<void>;
  desvincular: () => Promise<void>;
}

const Contexto = createContext<SesionPaciente | null>(null);

export function useSesionPaciente(): SesionPaciente {
  const valor = useContext(Contexto);
  if (!valor) throw new Error('useSesionPaciente debe usarse dentro de SesionPacienteProvider');
  return valor;
}

/** Sesión del celular del paciente: a quién está vinculado y los servicios que corren en él. */
export function SesionPacienteProvider({ children }: { children: ReactNode }) {
  const [inicio, setInicio] = useState<{ pacienteId: string | null } | null>(null);
  const pacienteId = inicio?.pacienteId ?? null;

  useEffect(() => {
    asegurarSesionDispositivo()
      .then(pacienteDelDispositivo)
      .then((id) => setInicio({ pacienteId: id }))
      .catch((error) => {
        console.warn('No se pudo iniciar la sesión del dispositivo:', error);
        setInicio({ pacienteId: null });
      });
  }, []);

  const { datos: paciente, cargando: cargandoPaciente } = useDocumento<Paciente>(
    pacienteId ? rutas.paciente(pacienteId) : null,
  );

  // Ubicación: en segundo plano si el celular lo permite; si no, mientras la app está abierta.
  const [rastreo, setRastreo] = useState<EstadoRastreo>('inactivo');
  const activarRastreo = useCallback(async () => setRastreo(await iniciarRastreo()), []);

  useEffect(() => {
    if (!pacienteId) return;
    let vigente = true;
    iniciarRastreo().then((estado) => {
      if (vigente) setRastreo(estado);
    });
    return () => {
      vigente = false;
    };
  }, [pacienteId]);

  useEffect(() => {
    if (rastreo !== 'primer-plano') return;
    let cancelado = false;
    let suscripcion: { remove: () => void } | undefined;
    seguirEnPrimerPlano()
      .then((s) => (cancelado ? s.remove() : (suscripcion = s)))
      .catch((error) => console.warn('No se pudo seguir la ubicación:', error));
    return () => {
      cancelado = true;
      suscripcion?.remove();
    };
  }, [rastreo]);

  // Recordatorios: se reprograman solo cuando cambian horarios o nombres, no con cada lectura.
  const { datos: medicamentos, cargando: cargandoMedicamentos } = useColeccion<Medicamento>(
    pacienteId ? rutas.medicamentos(pacienteId) : null,
  );
  const { datos: eventos, cargando: cargandoEventos } = useColeccion<Evento>(
    pacienteId ? rutas.agenda(pacienteId) : null,
  );
  const claveRecordatorios = JSON.stringify([
    medicamentos.map((m) => [m.id, m.nombre, m.dosis, m.horarios, m.activo]),
    eventos.map((e) => [e.id, e.titulo, e.hora, e.repetir, e.fecha]),
  ]);

  useEffect(() => {
    if (!pacienteId || cargandoMedicamentos || cargandoEventos) return;
    programarRecordatorios(medicamentos, eventos).catch((error) =>
      console.warn('No se pudieron programar los recordatorios:', error),
    );
    // medicamentos y eventos están representados por claveRecordatorios.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [pacienteId, cargandoMedicamentos, cargandoEventos, claveRecordatorios]);

  const vincular = useCallback(async (codigo: string) => {
    const id = await vincularDispositivo(codigo);
    await recordarPacienteDelDispositivo(id);
    setInicio({ pacienteId: id });
  }, []);

  const desvincular = useCallback(async () => {
    await detenerRastreo();
    await cancelarRecordatorios();
    await recordarPacienteDelDispositivo(null);
    setRastreo('inactivo');
    setInicio({ pacienteId: null });
  }, []);

  const valor = useMemo<SesionPaciente>(
    () => ({
      cargando: !inicio || cargandoPaciente,
      pacienteId,
      paciente,
      rastreo,
      activarRastreo,
      vincular,
      desvincular,
    }),
    [inicio, cargandoPaciente, pacienteId, paciente, rastreo, activarRastreo, vincular, desvincular],
  );

  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}
