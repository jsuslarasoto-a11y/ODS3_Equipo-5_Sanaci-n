import type { Backend, Consulta, Documento } from './backend';
import { sembrarDemo } from './semilla-demo';

// Almacén en memoria para el modo demostración: se pierde al cerrar la app.
const documentos = new Map<string, Record<string, unknown>>();
const oyentes = new Set<() => void>();

sembrarDemo((ruta, datos) => documentos.set(ruta, datos));

const padreDe = (ruta: string) => ruta.slice(0, ruta.lastIndexOf('/'));
const idDe = (ruta: string) => ruta.slice(ruta.lastIndexOf('/') + 1);

function leer(ruta: string): Documento | null {
  const datos = documentos.get(ruta);
  return datos ? { id: idDe(ruta), ...datos } : null;
}

function consultar(ruta: string, consulta?: Consulta): Documento[] {
  let lista: Documento[] = [];
  for (const [rutaDoc, datos] of documentos) {
    if (padreDe(rutaDoc) === ruta) lista.push({ id: idDe(rutaDoc), ...datos });
  }
  const { contiene, desde, ordenarPor, descendente, limite } = consulta ?? {};
  if (contiene) {
    lista = lista.filter((d) => {
      const valor = d[contiene.campo];
      return Array.isArray(valor) && valor.includes(contiene.valor);
    });
  }
  if (desde) lista = lista.filter((d) => Number(d[desde.campo]) >= desde.valor);
  if (ordenarPor) {
    const signo = descendente ? -1 : 1;
    lista.sort((a, b) => {
      const x = a[ordenarPor];
      const y = b[ordenarPor];
      const orden =
        typeof x === 'string' && typeof y === 'string' ? x.localeCompare(y) : Number(x) - Number(y);
      return orden * signo;
    });
  }
  return limite ? lista.slice(0, limite) : lista;
}

function avisar() {
  oyentes.forEach((oyente) => oyente());
}

function escuchar(oyente: () => void) {
  oyentes.add(oyente);
  oyente();
  return () => {
    oyentes.delete(oyente);
  };
}

export const backendDemo: Backend = {
  escucharDoc: (ruta, cb) => escuchar(() => cb(leer(ruta))),
  escucharColeccion: (ruta, consulta, cb) => escuchar(() => cb(consultar(ruta, consulta))),
  leerDoc: async (ruta) => leer(ruta),
  leerColeccion: async (ruta, consulta) => consultar(ruta, consulta),

  async guardar(ruta, datos, opciones) {
    const previo = opciones?.combinar ? documentos.get(ruta) : undefined;
    documentos.set(ruta, { ...previo, ...datos });
    avisar();
  },

  async agregar(rutaColeccion, datos) {
    const id = Math.random().toString(36).slice(2, 12);
    documentos.set(`${rutaColeccion}/${id}`, { ...datos });
    avisar();
    return id;
  },

  async borrar(ruta) {
    documentos.delete(ruta);
    avisar();
  },
};
