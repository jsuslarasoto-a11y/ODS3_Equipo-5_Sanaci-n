import QRCode from 'qrcode';

/** Contenido del QR de un familiar. Solo lleva el identificador: los datos viven en la base protegida. */
export const qrDeFamiliar = (familiarId: string) => `memoria://paciente/familia/${familiarId}`;

/** Contenido del QR para vincular el celular del paciente. */
export const qrDeVinculo = (codigo: string) => `MEMORIA-VINCULAR:${codigo}`;

/** Lee un QR escaneado y devuelve el familiar o el código de vínculo que contiene. */
export function leerQR(
  contenido: string,
): { tipo: 'familiar'; id: string } | { tipo: 'vinculo'; codigo: string } | null {
  const familiar = contenido.match(/^memoria:\/\/paciente\/familia\/([\w-]+)$/);
  if (familiar) return { tipo: 'familiar', id: familiar[1] };
  const vinculo = contenido.match(/^MEMORIA-VINCULAR:([A-Z0-9]+)$/);
  if (vinculo) return { tipo: 'vinculo', codigo: vinculo[1] };
  return null;
}

/** Trazo SVG del QR: un cuadrito de 1×1 por cada módulo oscuro. */
export function trazoQR(contenido: string): { tamano: number; d: string } {
  const { size, data } = QRCode.create(contenido, { errorCorrectionLevel: 'M' }).modules;
  let d = '';
  for (let fila = 0; fila < size; fila++) {
    for (let col = 0; col < size; col++) {
      if (data[fila * size + col]) d += `M${col} ${fila}h1v1h-1z`;
    }
  }
  return { tamano: size, d };
}

/** El QR como texto SVG, para insertarlo en la hoja que se imprime. */
export function svgQR(contenido: string, pixeles: number): string {
  const { tamano, d } = trazoQR(contenido);
  const margen = 2;
  const total = tamano + margen * 2;
  return (
    `<svg xmlns="http://www.w3.org/2000/svg" width="${pixeles}" height="${pixeles}" ` +
    `viewBox="${-margen} ${-margen} ${total} ${total}" shape-rendering="crispEdges">` +
    `<rect x="${-margen}" y="${-margen}" width="${total}" height="${total}" fill="#fff"/>` +
    `<path d="${d}" fill="#000"/></svg>`
  );
}
