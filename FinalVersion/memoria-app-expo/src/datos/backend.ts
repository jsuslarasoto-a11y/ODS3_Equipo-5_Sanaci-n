import { MODO_DEMO } from '@/config';

import { backendDemo } from './backend-demo';
import { backendFirebase } from './backend-firebase';

export interface Consulta {
  ordenarPor?: string;
  descendente?: boolean;
  limite?: number;
  /** Solo documentos cuyo campo numérico sea mayor o igual al valor. */
  desde?: { campo: string; valor: number };
  /** Solo documentos cuyo arreglo contiene el valor. */
  contiene?: { campo: string; valor: string };
}

export type Documento = { id: string } & Record<string, unknown>;

/**
 * Operaciones mínimas sobre documentos identificados por su ruta ("pacientes/abc/familiares/x").
 * Hay dos implementaciones: Firestore y una en memoria para el modo demostración.
 */
export interface Backend {
  escucharDoc(ruta: string, cb: (doc: Documento | null) => void): () => void;
  escucharColeccion(
    ruta: string,
    consulta: Consulta | undefined,
    cb: (docs: Documento[]) => void,
  ): () => void;
  leerDoc(ruta: string): Promise<Documento | null>;
  leerColeccion(ruta: string, consulta?: Consulta): Promise<Documento[]>;
  guardar(ruta: string, datos: object, opciones?: { combinar?: boolean }): Promise<void>;
  agregar(rutaColeccion: string, datos: object): Promise<string>;
  borrar(ruta: string): Promise<void>;
}

export const backend: Backend = MODO_DEMO ? backendDemo : backendFirebase;
