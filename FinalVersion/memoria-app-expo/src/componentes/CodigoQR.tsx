import { useMemo } from 'react';
import Svg, { Path, Rect } from 'react-native-svg';

import { trazoQR } from '@/utilidades/qr';

const MARGEN = 2;

export function CodigoQR({ valor, tamano = 220 }: { valor: string; tamano?: number }) {
  const { tamano: modulos, d } = useMemo(() => trazoQR(valor), [valor]);
  const total = modulos + MARGEN * 2;
  return (
    <Svg
      width={tamano}
      height={tamano}
      viewBox={`${-MARGEN} ${-MARGEN} ${total} ${total}`}
      accessibilityLabel="Código QR"
    >
      <Rect x={-MARGEN} y={-MARGEN} width={total} height={total} fill="#FFFFFF" />
      <Path d={d} fill="#000000" />
    </Svg>
  );
}
