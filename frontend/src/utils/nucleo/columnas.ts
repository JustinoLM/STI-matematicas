/** Forma en columnas (fase 8a): cifras alineadas y llevadas. Funciones puras. */

import type { Lugar } from '@/types/nucleo';

export const NOMBRE_LUGAR: Record<Lugar, string> = { C: 'centenas', D: 'decenas', U: 'unidades' };

/** Cifras de un número en sus columnas, de izquierda a derecha; '' donde no hay cifra.
 * null si el número tiene más cifras que columnas (715 en D y U). */
export function cifrasEnColumnas(valor: string | number, columnas: number): string[] | null {
  const cifras = String(valor).split('');
  if (cifras.length > columnas) return null;
  return [...Array<string>(columnas - cifras.length).fill(''), ...cifras];
}

/** Columnas que reciben una llevada al sumar: 48 + 75 → D y C. Para mostrar la solución. */
export function llevadasDeLaSuma(numeros: number[], columnas: Lugar[]): Partial<Record<Lugar, boolean>> {
  const salida: Partial<Record<Lugar, boolean>> = {};
  let llevada = 0;
  for (let i = 0; i < columnas.length; i++) {
    const lugar = columnas[columnas.length - 1 - i];
    if (llevada) salida[lugar] = true;
    const suma = numeros.reduce((s, n) => s + (Math.floor(n / 10 ** i) % 10), llevada);
    llevada = Math.floor(suma / 10);
  }
  return salida;
}
