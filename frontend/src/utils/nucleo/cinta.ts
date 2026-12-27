/**
 * Geometría de la gráfica de cinta (2.º, U4 L4, fase 8b): una barra partida en dos, con una llave encima
 * para el total. Los pedazos van a escala; si uno es muy corto se ensancha para que quepa su número.
 */

import type { PresentacionCinta } from '@/types/nucleo';

export const ANCHO_CINTA = 480;
export const ALTO_CINTA = 128;
export const MARGEN_CINTA = 6;
export const MIN_PEDAZO = 64;

export interface Pedazo {
  x: number;
  ancho: number;
  /** El número, o null si es lo que falta */
  valor: number | null;
  /** El número aunque falte: para la solución */
  completo: number;
}

export interface GeometriaCinta {
  total: { valor: number | null; completo: number };
  pedazos: Pedazo[];
  descripcion: string;
}

const leer = (n: number | null) => (n === null ? 'signo de pregunta' : String(n));

export function geometriaCinta(p: PresentacionCinta): GeometriaCinta {
  const [a, b] = p.partes;
  const total = p.total ?? (a ?? 0) + (b ?? 0);
  const completas = [a ?? total - (b ?? 0), b ?? total - (a ?? 0)];
  const util = ANCHO_CINTA - 2 * MARGEN_CINTA;
  const primero = Math.min(util - MIN_PEDAZO, Math.max(MIN_PEDAZO, (util * completas[0]) / total));
  return {
    total: { valor: p.total, completo: total },
    pedazos: [
      { x: MARGEN_CINTA, ancho: primero, valor: a, completo: completas[0] },
      { x: MARGEN_CINTA + primero, ancho: util - primero, valor: b, completo: completas[1] },
    ],
    descripcion: `Cinta partida en dos. El total es ${leer(p.total)}. Los pedazos son ${leer(a)} y ${leer(b)}.`,
  };
}
