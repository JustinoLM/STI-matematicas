/**
 * Geometría de los bloques de base diez (fase 8a): placas de 100, barras de 10 y cubos sueltos.
 *
 * Todo está a escala: una placa mide lo mismo que 10 barras juntas y una barra lo mismo que 10 cubos.
 * De izquierda a derecha van centenas, decenas y unidades, como se escribe el número. Las placas van
 * en filas de 3 (de 5 cuando son solo un apoyo, para que ocupen menos alto), las barras se separan de 5 en 5 y los cubos en columnas de 5, para contarlos de un
 * vistazo.
 */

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

export function geometriaBloques(cantidad: number, placasPorFila = 3): GeometriaBloques {
  const n = Math.max(0, Math.floor(cantidad));
  const c = Math.floor(n / 100);
  const d = Math.floor(n / 10) % 10;
  const u = n % 10;
  let x = BORDE;
  const placas = Array.from({ length: c }, (_, i) => ({
    x: BORDE + (i % placasPorFila) * (PLACA + SEPARACION),
    y: BORDE + Math.floor(i / placasPorFila) * (PLACA + SEPARACION),
  }));
  if (c) x += Math.min(c, placasPorFila) * (PLACA + SEPARACION) - SEPARACION + ENTRE_LUGARES;
  const barras = Array.from({ length: d }, (_, i) => ({ x: x + i * (CUBO + 6) + (i >= 5 ? 8 : 0), y: BORDE }));
  if (d) x = barras[d - 1].x + CUBO + ENTRE_LUGARES;
  const cubos = Array.from({ length: u }, (_, i) => ({
    x: x + Math.floor(i / 5) * (2 * CUBO),
    y: BORDE + (i % 5) * (2 * CUBO + 2),
  }));
  if (u) x = cubos[u - 1].x + CUBO + ENTRE_LUGARES;
  const filas = Math.max(1, Math.ceil(c / placasPorFila));
  const ancho = Math.max(x - ENTRE_LUGARES + BORDE, 2 * BORDE + CUBO);
  const alto = filas * (PLACA + SEPARACION) - SEPARACION + 2 * BORDE;
  const escala = { 1: 1.7, 2: 1.4 }[filas] ?? 1;
  const partes = [
    c > 0 && contar(c, 'placa de 100', 'placas de 100'),
    d > 0 && contar(d, 'barra de 10', 'barras de 10'),
    u > 0 && contar(u, 'cubo', 'cubos'),
  ].filter(Boolean) as string[];
  const descripcion = partes.length > 1 ? `${partes.slice(0, -1).join(', ')} y ${partes[partes.length - 1]}` : partes[0] ?? 'Sin bloques';
  return { ancho, alto, placas, barras, cubos, anchoPantalla: Math.round(ancho * escala), descripcion };
}
