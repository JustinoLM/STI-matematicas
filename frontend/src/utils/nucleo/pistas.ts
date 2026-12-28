/**
 * Pistas de un problema del núcleo (fase 8d): qué nivel sigue. Los niveles van en orden y se saltan
 * los que el profesor apagó; el backend exige lo mismo.
 */

import type { PistaVista } from '@/types/nucleo';

export const NIVELES_PISTA = [1, 2, 3] as const;
/** Con esta pista el problema ya no cuenta como acierto para dominar la lección */
export const NIVEL_QUE_NO_CUENTA = 3;

/** Lo que un nivel sin configurar vale para el backend: habilitado */
const habilitado = (habilitadas: Record<string, boolean> | null | undefined, nivel: number) =>
  !!habilitadas && habilitadas[String(nivel)] !== false;

/** El nivel que muestra el próximo toque, o null si ya no quedan */
export function siguienteNivel(habilitadas: Record<string, boolean> | null | undefined, vistas: PistaVista[]): number | null {
  return NIVELES_PISTA.find(n => habilitado(habilitadas, n) && !vistas.some(v => v.nivel === n)) ?? null;
}

/** El botón aparece si hay algo que pedir o algo ya visto; nunca en el diagnóstico (todo apagado) */
export const hayPistas = (habilitadas: Record<string, boolean> | null | undefined, vistas: PistaVista[]) =>
  vistas.length > 0 || siguienteNivel(habilitadas, vistas) !== null;

/** Agrega la pista en su lugar; si ya estaba, no se repite */
export function agregarPista(vistas: PistaVista[], nueva: PistaVista): PistaVista[] {
  return [...vistas.filter(v => v.nivel !== nueva.nivel), { nivel: nueva.nivel, texto: nueva.texto }]
    .sort((a, b) => a.nivel - b.nivel);
}

/** Aviso antes de la pista 3: dice qué pasa, sin regañar */
export const textoAviso = (costo: number) =>
  'Esta pista ayuda mucho. Si la ves, este problema no cuenta para dominar la lección.'
  + `${costo > 0 ? ` Cuesta ${costo} ${costo === 1 ? 'punto' : 'puntos'}.` : ''} ¿Quieres verla?`;
