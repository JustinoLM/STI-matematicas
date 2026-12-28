/**
 * Geometría de los dibujos de la multiplicación (2.º, fase 8c): recipientes con la misma cantidad
 * (Grupos.tsx), arreglo de filas y columnas (Arreglo.tsx) y tira de pedazos iguales (Tira.tsx).
 *
 * El orden es siempre "en cada grupo × grupos": en el arreglo, cada columna es un grupo. Los límites los
 * pone el backend (formas_multiplicacion.py): 6 recipientes, 10 en cada uno y 30 en total (vacíos, hasta
 * 10), y arreglos hasta 10 × 10.
 */

import type { PresentacionArreglo, PresentacionGrupos, PresentacionTira } from '@/types/nucleo';

export interface Punto { x: number; y: number }

const CELDA = 30;
const MARGEN = 10;
const SEPARACION = 14;
/** Ancho máximo de una fila de recipientes; si no caben, pasan a otra fila */
const ANCHO_FILA = 520;

export interface GeometriaGrupos {
  ancho: number;
  alto: number;
  anchoGrupo: number;
  altoGrupo: number;
  /** Esquina de cada recipiente */
  grupos: Punto[];
  /** Centro de cada objeto dentro de su recipiente */
  objetos: Punto[];
}

/** Objetos por fila dentro de un recipiente: 4 en 2 × 2, 6 en 3 × 2, 10 en 5 × 2 */
function porFila(n: number): number {
  if (n <= 1) return 1;
  if (n <= 4) return 2;
  return n <= 6 ? 3 : n <= 8 ? 4 : 5;
}

export function geometriaGrupos(p: PresentacionGrupos): GeometriaGrupos {
  const columnas = porFila(p.en_cada);
  const filas = Math.max(1, Math.ceil(p.en_cada / columnas));
  // Un recipiente vacío o con 1 no queda más angosto que alto
  const anchoGrupo = Math.max(2, columnas) * CELDA + 2 * MARGEN;
  const altoGrupo = filas * CELDA + 2 * MARGEN;
  const objetos = Array.from({ length: p.en_cada }, (_, i) => {
    const fila = Math.floor(i / columnas);
    const enFila = Math.min(columnas, p.en_cada - fila * columnas);
    return {
      x: anchoGrupo / 2 + ((i % columnas) - (enFila - 1) / 2) * CELDA,
      y: MARGEN + (fila + 0.5) * CELDA,
    };
  });
  const caben = Math.max(1, Math.floor((ANCHO_FILA + SEPARACION) / (anchoGrupo + SEPARACION)));
  const filasGrupos = Math.max(1, Math.ceil(p.grupos / caben));
  const gruposPorFila = Math.max(1, Math.ceil(p.grupos / filasGrupos));        // 4 van 2 + 2, no 3 + 1
  const paso = { x: anchoGrupo + SEPARACION, y: altoGrupo + SEPARACION };
  const ancho = gruposPorFila * paso.x - SEPARACION + 4;
  return {
    ancho,
    alto: filasGrupos * paso.y - SEPARACION + 4,
    anchoGrupo,
    altoGrupo,
    objetos,
    grupos: Array.from({ length: p.grupos }, (_, i) => {
      const fila = Math.floor(i / gruposPorFila);
      const enFila = Math.min(gruposPorFila, p.grupos - fila * gruposPorFila);
      const sangria = ((gruposPorFila - enFila) * paso.x) / 2;
      return { x: 2 + sangria + (i % gruposPorFila) * paso.x, y: 2 + fila * paso.y };
    }),
  };
}

export const CELDA_ARREGLO = 24;

export interface ParteArreglo {
  x: number;
  y: number;
  filas: number;
  columnas: number;
}

export interface GeometriaArreglo {
  ancho: number;
  alto: number;
  partes: ParteArreglo[];
  descripcion: string;
}

/** Las partes van una al lado de la otra, apoyadas en la misma base */
export function geometriaArreglo(p: PresentacionArreglo): GeometriaArreglo {
  const filas = Math.max(...p.partes.map(x => x.en_cada));
  let columna = 0;
  const partes = p.partes.map(x => {
    const parte = {
      x: 2 + columna * CELDA_ARREGLO, y: 2 + (filas - x.en_cada) * CELDA_ARREGLO, filas: x.en_cada, columnas: x.grupos,
    };
    columna += x.grupos;
    return parte;
  });
  const texto = p.partes.map(x => `${x.grupos} ${x.grupos === 1 ? 'columna' : 'columnas'} de ${x.en_cada}`);
  return {
    ancho: columna * CELDA_ARREGLO + 4,
    alto: filas * CELDA_ARREGLO + 4,
    partes,
    descripcion: `Arreglo: ${texto.join(' y ')}.`,
  };
}

export const ANCHO_TIRA = 480;
export const ALTO_TIRA = 96;

export interface GeometriaTira {
  pedazos: { x: number; ancho: number }[];
  total: number;
  descripcion: string;
}

export function geometriaTira(p: PresentacionTira): GeometriaTira {
  const ancho = (ANCHO_TIRA - 8) / p.veces;
  return {
    pedazos: Array.from({ length: p.veces }, (_, i) => ({ x: 4 + i * ancho, ancho })),
    total: p.medida * p.veces,
    descripcion: `Tira con ${p.veces} pedazos iguales. Un pedazo mide ${p.medida} ${p.unidad}.`,
  };
}
