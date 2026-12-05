import { onAuthStateChanged } from 'firebase/auth';
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ComponentType,
  type ReactNode,
} from 'react';

import { MODO_DEMO } from '@/config';
import { obtenerTokenPush } from '@/servicios/notificaciones';
import type { Paciente, PerfilCuidador, Rol } from '@/tipos';

import { pacienteElegido, recordarPacienteElegido } from './almacen';
import { guardarMiembro } from './api';
import { auth } from './firebase';
import { useColeccion, useDocumento } from './hooks';
import { UID_CUIDADOR_DEMO } from './semilla-demo';

interface SesionCuidador {
  cargando: boolean;
  uid: string | null;
  perfil: PerfilCuidador | null;
  pacientes: Paciente[];
  pacienteId: string | null;
  paciente: Paciente | null;
  rol: Rol | null;
  /** Los vecinos y amigos solo pueden ver; familiares y médicos pueden editar. */
  puedeEditar: boolean;
  elegirPaciente: (id: string) => void;
}

const Contexto = createContext<SesionCuidador | null>(null);

export function useSesionCuidador(): SesionCuidador {
  const valor = useContext(Contexto);
  if (!valor) throw new Error('useSesionCuidador debe usarse dentro de SesionCuidadorProvider');
  return valor;
}

export type SesionConPaciente = Omit<SesionCuidador, 'paciente' | 'pacienteId' | 'uid'> & {
  paciente: Paciente;
  pacienteId: string;
  uid: string;
};

/**
 * Envuelve una pantalla que necesita un paciente elegido y le pasa la sesión ya sin nulos.
 * Si el paciente desaparece (por ejemplo, al cerrar sesión) no muestra nada mientras
 * la navegación cambia de pantalla.
 */
export function conPaciente(Pantalla: ComponentType<SesionConPaciente>) {
  return function PantallaConPaciente() {
    const sesion = useSesionCuidador();
    if (!sesion.paciente || !sesion.uid) return null;
    return (
      <Pantalla
        {...sesion}
        paciente={sesion.paciente}
        pacienteId={sesion.paciente.id}
        uid={sesion.uid}
      />
    );
  };
}

export function SesionCuidadorProvider({ children }: { children: ReactNode }) {
  const [cuenta, setCuenta] = useState<{ uid: string | null } | null>(
    MODO_DEMO ? { uid: UID_CUIDADOR_DEMO } : null,
  );
  const uid = cuenta?.uid ?? null;

  useEffect(() => {
    if (MODO_DEMO) return;
    return onAuthStateChanged(auth(), (usuario) =>
      setCuenta({ uid: usuario && !usuario.isAnonymous ? usuario.uid : null }),
    );
  }, []);

  const { datos: perfil, cargando: cargandoPerfil } = useDocumento<PerfilCuidador>(
    uid ? `cuidadores/${uid}` : null,
  );
  const { datos: pacientes, cargando: cargandoPacientes } = useColeccion<Paciente>(
    uid ? 'pacientes' : null,
    uid ? { contiene: { campo: 'cuidadores', valor: uid } } : undefined,
  );

  const [elegido, setElegido] = useState<{ id: string | null } | null>(null);
  useEffect(() => {
    pacienteElegido()
      .then((id) => setElegido({ id }))
      .catch(() => setElegido({ id: null }));
  }, []);

  const elegirPaciente = useCallback((id: string) => {
    setElegido({ id });
    recordarPacienteElegido(id);
  }, []);

  const paciente = pacientes.find((p) => p.id === elegido?.id) ?? pacientes[0] ?? null;
  const rol = paciente && uid ? (paciente.roles?.[uid] ?? null) : null;

  // Guarda el token push de este celular para que el paciente pueda avisarle en una emergencia.
  const pacienteId = paciente?.id ?? null;
  useEffect(() => {
    if (MODO_DEMO || !uid || !pacienteId) return;
    obtenerTokenPush().then((token) => {
      if (token) guardarMiembro(pacienteId, uid, { pushToken: token });
    });
  }, [uid, pacienteId]);

  const valor = useMemo<SesionCuidador>(
    () => ({
      cargando: !cuenta || !elegido || (!!uid && (cargandoPerfil || cargandoPacientes)),
      uid,
      perfil,
      pacientes,
      pacienteId,
      paciente,
      rol,
      puedeEditar: !!rol && rol !== 'vecino',
      elegirPaciente,
    }),
    [cuenta, elegido, uid, cargandoPerfil, cargandoPacientes, perfil, pacientes, pacienteId, paciente, rol, elegirPaciente],
  );

  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}
