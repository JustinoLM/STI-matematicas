/**
 * Bloques de base diez (fase 8a): la cantidad con placas de 100, barras de 10 y cubos, en un SVG
 * propio. Se usan en lugar de los íconos del tema desde 100: con 3 cifras los íconos sueltos no caben,
 * y aquí se ve que una placa son 10 barras. La geometría sale de utils/nucleo/bloques.ts.
 */

import { CUBO, geometriaBloques, PLACA, type Punto } from '@/utils/nucleo/bloques';

const LINEAS = Array.from({ length: 9 }, (_, i) => (i + 1) * CUBO);

function Bloque({ x, y, ancho, alto, testid }: Punto & { ancho: number; alto: number; testid: string }) {
  const verticales = LINEAS.filter(k => k < ancho).map(k => `M${k},0V${alto}`);
  const horizontales = LINEAS.filter(k => k < alto).map(k => `M0,${k}H${ancho}`);
  return (
    <g transform={`translate(${x},${y})`} data-testid={testid}>
      <rect width={ancho} height={alto} rx={1.5} strokeWidth={1.6} className="fill-amber-200 stroke-amber-700" />
      <path d={[...verticales, ...horizontales].join('')} strokeWidth={0.6} className="stroke-amber-600" />
    </g>
  );
}

interface BloquesProps {
  cantidad: number;
  /** De apoyo junto a la expresión (no son el problema): todas las cantidades de la fila, para dibujarlas
   * más pequeñas y a la misma escala */
  apoyo?: number[];
  /** Sin juntar: 2 barras y 16 cubos en vez de 36 (fase 8b) */
  partes?: number[];
}

export function Bloques({ cantidad, apoyo, partes }: BloquesProps) {
  const g = geometriaBloques(cantidad, apoyo || (partes && partes[1] < 10) ? 5 : 3, partes);
  const mayor = Math.max(...(apoyo ?? []).map(n => geometriaBloques(n, 5).ancho));
  const parte = apoyo && apoyo.length > 1 ? 90 / apoyo.length : 100;         // % de la fila para el más ancho
  return (
    <svg viewBox={`0 0 ${g.ancho} ${g.alto}`} role="img" aria-label={g.descripcion} data-testid="bloques"
      className="h-auto max-w-full select-none" style={apoyo
        ? { width: `${(parte * g.ancho) / mayor}%`, maxWidth: g.ancho }
        : { width: g.anchoPantalla }}>
      {g.placas.map((p, i) => <Bloque key={`c${i}`} {...p} ancho={PLACA} alto={PLACA} testid="placa" />)}
      {g.barras.map((p, i) => <Bloque key={`d${i}`} {...p} ancho={CUBO} alto={PLACA} testid="barra" />)}
      {g.cubos.map((p, i) => <Bloque key={`u${i}`} {...p} ancho={CUBO} alto={CUBO} testid="cubo" />)}
    </svg>
  );
}
