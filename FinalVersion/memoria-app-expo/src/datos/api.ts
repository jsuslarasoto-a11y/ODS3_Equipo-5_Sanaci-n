import {
  createUserWithEmailAndPassword,
  sendPasswordResetEmail,
  signInAnonymously,
  signInWithEmailAndPassword,
  signOut,
} from 'firebase/auth';
import { arrayUnion, doc, updateDoc } from 'firebase/firestore';

import { HORAS_VIGENCIA_CODIGO, MODO_DEMO, NUMERO_EMERGENCIA } from '@/config';
import type {
  Evento,
  Familiar,
  Medicamento,
  Miembro,
  Paciente,
  PerfilCuidador,
  Rol,
  Ubicacion,
} from '@/tipos';
import { diaISO, idToma } from '@/utilidades/fechas';
import { distanciaMetros } from '@/utilidades/geo';

import { backend } from './backend';
import { auth, db } from './firebase';

export const rutas = {
  paciente: (pid: string) => `pacientes/${pid}`,
  familiares: (pid: string) => `pacientes/${pid}/familiares`,
  medicamentos: (pid: string) => `pacientes/${pid}/medicamentos`,
  tomas: (pid: string) => `pacientes/${pid}/tomas`,
  agenda: (pid: string) => `pacientes/${pid}/agenda`,
  alertas: (pid: string) => `pacientes/${pid}/alertas`,
  recorrido: (pid: string) => `pacientes/${pid}/recorrido`,
  equipo: (pid: string) => `pacientes/${pid}/equipo`,
  bitacora: (pid: string) => `pacientes/${pid}/bitacora`,
};

// ---------- Cuentas de cuidadores ----------

export async function registrarCuidador(perfil: PerfilCuidador, correo: string, contrasena: string) {
  const { user } = await createUserWithEmailAndPassword(auth(), correo.trim(), contrasena);
  await backend.guardar(`cuidadores/${user.uid}`, perfil);
}

export async function iniciarSesion(correo: string, contrasena: string) {
  await signInWithEmailAndPassword(auth(), correo.trim(), contrasena);
}

/** Firebase manda al correo un enlace para crear una contraseña nueva. */
export async function recuperarContrasena(correo: string) {
  const sesion = auth();
  sesion.languageCode = 'es';
  await sendPasswordResetEmail(sesion, correo.trim());
}

export async function cerrarSesion() {
  if (!MODO_DEMO) await signOut(auth());
}

/** El celular del paciente entra con una cuenta anónima: la persona no escribe correo ni contraseña. */
export async function asegurarSesionDispositivo(): Promise<string> {
  if (MODO_DEMO) return 'demo-dispositivo';
  const sesion = auth();
  await sesion.authStateReady();
  if (!sesion.currentUser) await signInAnonymously(sesion);
  return sesion.currentUser!.uid;
}

// ---------- Pacientes y equipo de cuidado ----------

export async function crearPaciente(
  uid: string,
  perfil: PerfilCuidador,
  datos: { nombre: string; telefono?: string },
): Promise<string> {
  const pacienteId = await backend.agregar('pacientes', {
    nombre: datos.nombre.trim(),
    telefono: datos.telefono?.trim() ?? '',
    foto: null,
    contactoPrincipal: perfil.telefono ? { nombre: perfil.nombre, telefono: perfil.telefono } : null,
    numeroEmergencia: NUMERO_EMERGENCIA,
    cuidadores: [uid],
    roles: { [uid]: 'familiar' },
    dispositivoUid: null,
    ubicacion: null,
    bateria: null,
    creado: Date.now(),
  } satisfies Omit<Paciente, 'id'>);
  await guardarMiembro(pacienteId, uid, {
    nombre: perfil.nombre,
    telefono: perfil.telefono ?? '',
    rol: 'familiar',
  });
  return pacienteId;
}

export async function actualizarPaciente(pid: string, datos: Partial<Omit<Paciente, 'id'>>) {
  await backend.guardar(rutas.paciente(pid), datos, { combinar: true });
}

export async function guardarMiembro(pid: string, uid: string, datos: Partial<Omit<Miembro, 'id'>>) {
  await backend.guardar(`${rutas.equipo(pid)}/${uid}`, datos, { combinar: true });
}

export async function leerEquipo(pid: string): Promise<Miembro[]> {
  return (await backend.leerColeccion(rutas.equipo(pid))) as unknown as Miembro[];
}

// ---------- Códigos para vincular el celular del paciente o sumar cuidadores ----------

// Sin 0/O ni 1/I para que no se confundan al dictarlos.
const LETRAS_CODIGO = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

function nuevoCodigo(): string {
  return Array.from(
    { length: 6 },
    () => LETRAS_CODIGO[Math.floor(Math.random() * LETRAS_CODIGO.length)],
  ).join('');
}

export async function crearCodigo(
  pid: string,
  nombrePaciente: string,
  tipo: 'dispositivo' | 'cuidador',
  rol: Rol = 'familiar',
): Promise<string> {
  const expiraMs = Date.now() + HORAS_VIGENCIA_CODIGO * 3600000;
  // Si el código ya existe, las reglas rechazan sobrescribirlo y se prueba con otro.
  for (let intento = 0; ; intento++) {
    const codigo = nuevoCodigo();
    try {
      await backend.guardar(`vinculos/${codigo}`, {
        tipo,
        pacienteId: pid,
        nombrePaciente,
        rol: tipo === 'cuidador' ? rol : null,
        expiraMs,
        // Las reglas de seguridad comparan contra una fecha de Firestore.
        expira: MODO_DEMO ? expiraMs : new Date(expiraMs),
      });
      return codigo;
    } catch (error) {
      if (intento >= 2) throw error;
    }
  }
}

async function leerCodigo(codigo: string, tipo: 'dispositivo' | 'cuidador') {
  const id = codigo.trim().toUpperCase();
  const vinculo = id ? await backend.leerDoc(`vinculos/${id}`) : null;
  if (!vinculo || vinculo.tipo !== tipo) {
    throw new Error('El código no es válido. Revisa que esté bien escrito.');
  }
  if (Number(vinculo.expiraMs) < Date.now()) {
    throw new Error('El código ya venció. Pide uno nuevo.');
  }
  return {
    id,
    pacienteId: String(vinculo.pacienteId),
    rol: (vinculo.rol as Rol | null) ?? 'familiar',
  };
}

export async function unirseComoCuidador(
  uid: string,
  perfil: PerfilCuidador,
  codigo: string,
): Promise<string> {
  const vinculo = await leerCodigo(codigo, 'cuidador');
  if (!MODO_DEMO) {
    await updateDoc(doc(db(), rutas.paciente(vinculo.pacienteId)), {
      cuidadores: arrayUnion(uid),
      [`roles.${uid}`]: vinculo.rol,
      codigoUsado: vinculo.id,
    });
  }
  await guardarMiembro(vinculo.pacienteId, uid, {
    nombre: perfil.nombre,
    telefono: perfil.telefono ?? '',
    rol: vinculo.rol,
  });
  return vinculo.pacienteId;
}

export async function vincularDispositivo(codigo: string): Promise<string> {
  const uid = await asegurarSesionDispositivo();
  const vinculo = await leerCodigo(codigo, 'dispositivo');
  if (!MODO_DEMO) {
    await updateDoc(doc(db(), rutas.paciente(vinculo.pacienteId)), {
      dispositivoUid: uid,
      codigoUsado: vinculo.id,
    });
  }
  return vinculo.pacienteId;
}

// ---------- Ubicación ----------

let ultimoPuntoGuardado: Ubicacion | null = null;

export async function reportarUbicacion(pid: string, ubicacion: Ubicacion, bateria: number | null) {
  await backend.guardar(rutas.paciente(pid), { ubicacion, bateria }, { combinar: true });
  // El recorrido guarda un punto si la persona se movió o pasó un rato, para no llenar la base.
  const anterior = ultimoPuntoGuardado;
  if (
    !anterior ||
    distanciaMetros(anterior, ubicacion) > 25 ||
    ubicacion.ts - anterior.ts > 10 * 60000
  ) {
    ultimoPuntoGuardado = ubicacion;
    await backend.agregar(rutas.recorrido(pid), {
      lat: ubicacion.lat,
      lng: ubicacion.lng,
      ts: ubicacion.ts,
    });
  }
}

// ---------- Pastillas, alertas y notas ----------

export async function registrarToma(pid: string, medicamentoId: string, hora: string) {
  const fecha = diaISO();
  await backend.guardar(`${rutas.tomas(pid)}/${idToma(fecha, medicamentoId, hora)}`, {
    medicamentoId,
    fecha,
    hora,
    tomadaEn: Date.now(),
  });
}

export async function crearAlerta(pid: string, ubicacion: Ubicacion | null): Promise<string> {
  return backend.agregar(rutas.alertas(pid), {
    tipo: 'emergencia',
    ts: Date.now(),
    ubicacion,
    atendida: false,
    atendidaPor: null,
  });
}

export async function marcarAlertaAtendida(pid: string, alertaId: string, quien: string) {
  await backend.guardar(
    `${rutas.alertas(pid)}/${alertaId}`,
    { atendida: true, atendidaPor: quien },
    { combinar: true },
  );
}

export async function agregarNota(pid: string, texto: string, autor: string, autorUid: string) {
  await backend.agregar(rutas.bitacora(pid), { texto: texto.trim(), autor, autorUid, ts: Date.now() });
}

// ---------- Familia, medicinas y agenda ----------

async function guardarElemento(coleccion: string, id: string | undefined, datos: object) {
  if (id) {
    await backend.guardar(`${coleccion}/${id}`, datos);
    return id;
  }
  return backend.agregar(coleccion, datos);
}

export const guardarFamiliar = (pid: string, datos: Omit<Familiar, 'id'>, id?: string) =>
  guardarElemento(rutas.familiares(pid), id, datos);

export const guardarMedicamento = (pid: string, datos: Omit<Medicamento, 'id'>, id?: string) =>
  guardarElemento(rutas.medicamentos(pid), id, datos);

export const guardarEvento = (pid: string, datos: Omit<Evento, 'id'>, id?: string) =>
  guardarElemento(rutas.agenda(pid), id, datos);

export const borrar = (ruta: string) => backend.borrar(ruta);
