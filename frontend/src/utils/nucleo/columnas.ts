/** Forma en columnas: cifras alineadas, llevadas (fase 8a) y préstamos (fase 8b). Funciones puras. */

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

// ─── Préstamos (fase 8b) ─────────────────────────────────────────────────────

/** Columnas que ya prestaron 1 a la de su derecha */
export type Prestamos = Partial<Record<Lugar, boolean>>;

/** Cambio que produjo un toque: la cifra nueva de la columna, o null si se deshizo */
export interface CambioPrestamo {
  columna: Lugar;
  valor: number | null;
}

/** Cuánto vale cada columna del número de arriba con los préstamos anotados: en 52, si las decenas
 * prestan, [4, 12]; en 305, si prestan las centenas y luego las decenas, [2, 9, 15]. */
export function valoresConPrestamos(numero: number, columnas: Lugar[], prestamos: Prestamos): number[] {
  const cifras = (cifrasEnColumnas(numero, columnas.length) ?? []).map(Number);
  return cifras.map((c, i) => c + (i > 0 && prestamos[columnas[i - 1]] ? 10 : 0) - (prestamos[columnas[i]] ? 1 : 0));
}

/**
 * Tocar una cifra de arriba: presta 1, o deshace el préstamo si ya había prestado. Una columna que
 * tiene 0 no puede prestar (null) hasta que le preste la de su izquierda; por eso, al deshacer ese
 * préstamo se deshace también el que dependía de él.
 */
export function tocarPrestamo(numero: number, columnas: Lugar[], prestamos: Prestamos, lugar: Lugar):
{ prestamos: Prestamos; cambios: CambioPrestamo[] } | null {
  const i = columnas.indexOf(lugar);
  if (i < 0 || i === columnas.length - 1) return null;
  const nuevos = { ...prestamos };
  if (!prestamos[lugar]) {
    if (valoresConPrestamos(numero, columnas, prestamos)[i] < 1) return null;
    nuevos[lugar] = true;
    return { prestamos: nuevos, cambios: [{ columna: lugar, valor: valoresConPrestamos(numero, columnas, nuevos)[i] }] };
  }
  delete nuevos[lugar];
  const cambios: CambioPrestamo[] = [{ columna: lugar, valor: null }];
  for (let k = i + 1; k < columnas.length - 1; k++) {
    if (!nuevos[columnas[k]] || valoresConPrestamos(numero, columnas, nuevos)[k] >= 0) break;
    delete nuevos[columnas[k]];
    cambios.push({ columna: columnas[k], valor: null });
  }
  return { prestamos: nuevos, cambios };
}

/** Columnas que prestan al restar bien: 462 − 179 → C y D; 305 − 128 → C y D. Para la solución. */
export function prestamosDeLaResta(numeros: number[], columnas: Lugar[]): Prestamos {
  const [a, b] = numeros;
  const salida: Prestamos = {};
  let debe = 0;
  for (let i = 0; i < columnas.length - 1; i++) {
    const arriba = (Math.floor(a / 10 ** i) % 10) - debe;
    debe = arriba < Math.floor(b / 10 ** i) % 10 ? 1 : 0;
    if (debe) salida[columnas[columnas.length - 2 - i]] = true;
  }
  return salida;
}
