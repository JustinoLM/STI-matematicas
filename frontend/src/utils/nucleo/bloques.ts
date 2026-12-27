/**
 * Geometría de los bloques de base diez (fase 8a): placas de 100, barras de 10 y cubos sueltos.
 *
 * Todo está a escala: una placa mide lo mismo que 10 barras juntas y una barra lo mismo que 10 cubos.
 * De izquierda a derecha van centenas, decenas y unidades, como se escribe el número. Las placas van
 * en filas de 3 (de 5 cuando son solo un apoyo, para que ocupen menos alto), las barras se separan de 5
 * en 5 y los cubos en columnas de 5, para contarlos de un vistazo. Con `partes` (fase 8b) se dibujan sin
 * juntar, 15 barras o 16 cubos, con más separación al llegar a 10: ahí está el grupo que se puede cambiar.
 */

import type { ProblemaExpresion } from '@/types/nucleo';

export const CUBO = 8;
export const PLACA = 10 * CUBO;
const SEPARACION = 6;
const ENTRE_LUGARES = 22;
const BORDE = 3;

export interface Punto {
  x: number;
  y: number;
}

export interface GeometriaBloques {
  ancho: number;
  alto: number;
  placas: Punto[];
  barras: Punto[];
  cubos: Punto[];
  /** Ancho en pantalla (px): más grande con pocos bloques; nunca más ancho que su columna */
  anchoPantalla: number;
  descripcion: string;
}

const contar = (n: number, uno: string, varios: string) => `${n} ${n === 1 ? uno : varios}`;

export function geometriaBloques(cantidad: number, placasPorFila = 3, partes?: number[]): GeometriaBloques {
  const n = Math.max(0, Math.floor(cantidad));
  const [c, d, u] = partes ?? [Math.floor(n / 100), Math.floor(n / 10) % 10, n % 10];
  let x = BORDE;
  const placas = Array.from({ length: c }, (_, i) => ({
    x: BORDE + (i % placasPorFila) * (PLACA + SEPARACION),
    y: BORDE + Math.floor(i / placasPorFila) * (PLACA + SEPARACION),
  }));
  if (c) x += Math.min(c, placasPorFila) * (PLACA + SEPARACION) - SEPARACION + ENTRE_LUGARES;
  const barras = Array.from({ length: d }, (_, i) => ({ x: x + i * (CUBO + 6) + Math.floor(i / 5) * 8 + Math.floor(i / 10) * 10, y: BORDE }));
  if (d) x = barras[d - 1].x + CUBO + ENTRE_LUGARES;
  const cubos = Array.from({ length: u }, (_, i) => ({
    x: x + Math.floor(i / 5) * (2 * CUBO) + Math.floor(i / 10) * 10,
    y: BORDE + (i % 5) * (2 * CUBO + 2),
  }));
  if (u) x = cubos[u - 1].x + CUBO + ENTRE_LUGARES;
  const filas = Math.max(1, Math.ceil(c / placasPorFila));
  const ancho = Math.max(x - ENTRE_LUGARES + BORDE, 2 * BORDE + CUBO);
  const alto = filas * (PLACA + SEPARACION) - SEPARACION + 2 * BORDE;
  const escala = { 1: partes ? 1.4 : 1.7, 2: 1.4 }[filas] ?? 1;
  const nombres = [
    c > 0 && contar(c, 'placa de 100', 'placas de 100'),
    d > 0 && contar(d, 'barra de 10', 'barras de 10'),
    u > 0 && contar(u, 'cubo', 'cubos'),
  ].filter(Boolean) as string[];
  const descripcion = nombres.length > 1 ? `${nombres.slice(0, -1).join(', ')} y ${nombres[nombres.length - 1]}` : nombres[0] ?? 'Sin bloques';
  return { ancho, alto, placas, barras, cubos, anchoPantalla: Math.round(ancho * escala), descripcion };
}

/** Los bloques de la solución: ya juntos (36 son 3 barras y 6 cubos) o, si se pregunta cuántas decenas o
 * unidades hay, todo en barras o en cubos (1 centena y 4 decenas son 14 barras). */
export function partesDeLaSolucion(p: ProblemaExpresion, cantidad: number): number[] | undefined {
  const ultimo = p.segmentos[p.segmentos.length - 1];
  if (p.presentacion?.tipo !== 'bloques' || !p.presentacion.partes) return undefined;
  if (ultimo?.tipo !== 'texto') return [Math.floor(cantidad / 100), Math.floor(cantidad / 10) % 10, cantidad % 10];
  return ultimo.texto === 'decenas' ? [0, cantidad / 10, 0] : [0, 0, cantidad];
}
