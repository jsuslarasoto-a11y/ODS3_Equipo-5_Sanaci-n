import { useEffect, useState } from 'react';

import { backend, type Consulta } from './backend';

const VACIO: never[] = [];

/** Documento en tiempo real. Con ruta null no escucha nada. */
export function useDocumento<T>(ruta: string | null): { datos: T | null; cargando: boolean } {
  const [estado, setEstado] = useState<{ ruta: string; datos: T | null } | null>(null);

  useEffect(() => {
    if (!ruta) return;
    return backend.escucharDoc(ruta, (doc) => setEstado({ ruta, datos: doc as T | null }));
  }, [ruta]);

  // Mientras llega la nueva ruta no se muestran datos de la anterior.
  const listo = !!ruta && estado?.ruta === ruta;
  return { datos: listo ? estado.datos : null, cargando: !!ruta && !listo };
}

/** Colección en tiempo real. Con ruta null devuelve una lista vacía. */
export function useColeccion<T>(
  ruta: string | null,
  consulta?: Consulta,
): { datos: T[]; cargando: boolean } {
  const claveConsulta = JSON.stringify(consulta ?? null);
  const clave = `${ruta}|${claveConsulta}`;
  const [estado, setEstado] = useState<{ clave: string; datos: T[] } | null>(null);

  useEffect(() => {
    if (!ruta) return;
    const parametros = (JSON.parse(claveConsulta) as Consulta | null) ?? undefined;
    return backend.escucharColeccion(ruta, parametros, (docs) =>
      setEstado({ clave: `${ruta}|${claveConsulta}`, datos: docs as unknown as T[] }),
    );
  }, [ruta, claveConsulta]);

  const listo = !!ruta && estado?.clave === clave;
  return { datos: listo ? estado.datos : VACIO, cargando: !!ruta && !listo };
}

/** Fecha actual que se renueva cada cierto tiempo, para relojes y estados que dependen de la hora. */
export function useAhora(cadaMs = 30000): Date {
  const [ahora, setAhora] = useState(() => new Date());
  useEffect(() => {
    const id = setInterval(() => setAhora(new Date()), cadaMs);
    return () => clearInterval(id);
  }, [cadaMs]);
  return ahora;
}
