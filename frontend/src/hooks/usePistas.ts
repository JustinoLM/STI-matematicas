/**
 * Estado de las pistas de un problema: las vistas (también las de antes de recargar), pedir la que
 * sigue, el aviso antes de la pista 3 y los errores.
 *
 * Volver a pedir una pista ya vista no cobra ni cuenta otra vez en el backend, así que si se cayó la
 * conexión se puede tocar de nuevo sin riesgo.
 */

import { useCallback, useEffect, useRef, useState } from 'react';
import axios from 'axios';
import { getErrorMessage } from '@/services/api';
import type { PistaVista, ProblemaTurno, ResultadoPista } from '@/types/nucleo';
import { agregarPista, hayPistas, NIVEL_QUE_NO_CUENTA, siguienteNivel } from '@/utils/nucleo/pistas';

export type PedirPista = (sesionId: number, problemaSesionId: number, nivel: number) => Promise<ResultadoPista>;
export type RecargarTurno = (sesionId: number) => Promise<ProblemaTurno>;

/** Tras mostrar una pista se ignoran los toques un momento: con la red rápida, un doble toque pediría dos */
export const PAUSA_MS = 700;

interface Opciones {
  sesionId: number;
  turno: ProblemaTurno & { problema_sesion_id: number };
  pedir: PedirPista;
  recargar: RecargarTurno;
}

export function usePistas({ sesionId, turno, pedir, recargar }: Opciones) {
  const [vistas, setVistas] = useState<PistaVista[]>(turno.pistas_vistas ?? []);
  const [habilitadas, setHabilitadas] = useState(turno.pistas_habilitadas);
  const [costo, setCosto] = useState(turno.costo_pista_3 ?? 0);
  const [elegida, setElegida] = useState<number | null>(turno.pistas_vistas?.at(-1)?.nivel ?? null);
  const [avisando, setAvisando] = useState(false);
  const [pidiendo, setPidiendo] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const ocupado = useRef(false);          // dos toques seguidos: el estado de React todavía no cambió
  const ultima = useRef(-Infinity);
  const montado = useRef(true);
  useEffect(() => {
    montado.current = true;
    return () => { montado.current = false; };
  }, []);

  const siguiente = siguienteNivel(habilitadas, vistas);

  const traer = useCallback(async (nivel: number) => {
    if (ocupado.current) return;
    ocupado.current = true;
    setPidiendo(true);
    setError(null);
    try {
      const pista = await pedir(sesionId, turno.problema_sesion_id, nivel);
      if (!montado.current) return;
      setVistas(v => agregarPista(v, pista));
      setElegida(pista.nivel);
      ultima.current = Date.now();
      setAvisando(false);
    } catch (e) {
      const estado = axios.isAxiosError(e) ? e.response?.status : undefined;
      // El profesor cambió las pistas mientras tanto (403), o se vio una en otra pestaña (409)
      if (estado === 403 || estado === 409) {
        try {
          const t = await recargar(sesionId);
          if (montado.current && t.problema_sesion_id === turno.problema_sesion_id) {
            setVistas(t.pistas_vistas ?? []);
            setHabilitadas(t.pistas_habilitadas);
            setCosto(t.costo_pista_3 ?? 0);
            setElegida(t.pistas_vistas?.at(-1)?.nivel ?? null);
          }
        } catch {
          // Se queda como estaba: el mensaje de abajo ya dice qué pasó
        }
      }
      if (!montado.current) return;
      setAvisando(false);
      setError(getErrorMessage(e));
    } finally {
      ocupado.current = false;
      if (montado.current) setPidiendo(false);
    }
  }, [pedir, recargar, sesionId, turno.problema_sesion_id]);

  /** Toque del botón: muestra la siguiente, o avisa primero si es la 3 */
  const pedirSiguiente = () => {
    if (siguiente === null || ocupado.current || Date.now() - ultima.current < PAUSA_MS) return;
    setError(null);
    if (siguiente === NIVEL_QUE_NO_CUENTA) setAvisando(true);
    else void traer(siguiente);
  };

  return {
    disponible: !turno.diagnostico && hayPistas(habilitadas, vistas),
    vistas, siguiente, elegida, avisando, pidiendo, error, costo,
    elegir: setElegida,
    pedirSiguiente,
    aceptarAviso: () => { if (siguiente !== null) void traer(siguiente); },
    rechazarAviso: () => setAvisando(false),
  };
}

export type EstadoPistas = ReturnType<typeof usePistas>;
