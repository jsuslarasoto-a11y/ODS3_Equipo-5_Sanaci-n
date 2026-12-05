import {
  addDoc,
  collection,
  deleteDoc,
  doc,
  getDoc,
  getDocs,
  limit,
  onSnapshot,
  orderBy,
  query,
  setDoc,
  where,
  type DocumentSnapshot,
  type QueryConstraint,
} from 'firebase/firestore';

import type { Backend, Consulta, Documento } from './backend';
import { db } from './firebase';

function restricciones(consulta?: Consulta): QueryConstraint[] {
  const lista: QueryConstraint[] = [];
  if (consulta?.contiene) {
    lista.push(where(consulta.contiene.campo, 'array-contains', consulta.contiene.valor));
  }
  if (consulta?.desde) lista.push(where(consulta.desde.campo, '>=', consulta.desde.valor));
  if (consulta?.ordenarPor) {
    lista.push(orderBy(consulta.ordenarPor, consulta.descendente ? 'desc' : 'asc'));
  }
  if (consulta?.limite) lista.push(limit(consulta.limite));
  return lista;
}

function aDocumento(snap: DocumentSnapshot): Documento {
  return { id: snap.id, ...snap.data() };
}

function consultaDe(ruta: string, consulta?: Consulta) {
  return query(collection(db(), ruta), ...restricciones(consulta));
}

export const backendFirebase: Backend = {
  escucharDoc(ruta, cb) {
    return onSnapshot(
      doc(db(), ruta),
      (snap) => cb(snap.exists() ? aDocumento(snap) : null),
      (error) => {
        console.warn(`No se pudo leer ${ruta}:`, error.message);
        cb(null);
      },
    );
  },

  escucharColeccion(ruta, consulta, cb) {
    return onSnapshot(
      consultaDe(ruta, consulta),
      (snap) => cb(snap.docs.map(aDocumento)),
      (error) => {
        console.warn(`No se pudo leer ${ruta}:`, error.message);
        cb([]);
      },
    );
  },

  async leerDoc(ruta) {
    const snap = await getDoc(doc(db(), ruta));
    return snap.exists() ? aDocumento(snap) : null;
  },

  async leerColeccion(ruta, consulta) {
    const snap = await getDocs(consultaDe(ruta, consulta));
    return snap.docs.map(aDocumento);
  },

  async guardar(ruta, datos, opciones) {
    await setDoc(doc(db(), ruta), datos, { merge: !!opciones?.combinar });
  },

  async agregar(rutaColeccion, datos) {
    const ref = await addDoc(collection(db(), rutaColeccion), datos);
    return ref.id;
  },

  async borrar(ruta) {
    await deleteDoc(doc(db(), ruta));
  },
};
