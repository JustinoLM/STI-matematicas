/**
 * Práctica del núcleo (fase 4): pantalla genérica para 1.º y 2.º, en computadora y en tablet.
 * Va en paralelo a la práctica de decimales (PracticePage.tsx).
 *
 * Flujo:
 * 1. Al entrar consulta /nucleo/estado. Si hay una sesión a medias, pregunta si continuar o
 *    empezar de nuevo (descarta la anterior). Si llega desde "Continuar" del dashboard
 *    (state.retomar), continúa directamente. Al empezar o retomar, la página marca su entrada del
 *    historial con state.retomar: así, recargar en plena práctica la retoma sin preguntar
 *    (fase 5b); el aviso queda para cuando se entra con una sesión abierta.
 * 2. Problema → (intentos) → pantalla entre problemas → siguiente problema.
 * 3. Al final, el resumen. Salir a mitad deja la sesión activa para retomarla.
 *
 * Diagnóstico inicial (fase 7a): si /estado dice diagnostico_pendiente, primero un mensaje amable
 * (o "Seguimos donde quedamos" si quedó a medias; no se puede descartar). Usa la misma pantalla de
 * problema, pero con un solo intento, sin pistas y sin corrección: entre problemas solo "¡Gracias!",
 * y una barra de avance sin conteos. Al terminar, "¡Listo! Ya sé por dónde empezar" y a practicar.
 */

import { useCallback, useEffect, useRef, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { X } from 'lucide-react';
import { AvisoSesionAMedias } from '@/components/nucleo/AvisoSesionAMedias';
import { EntreProblemas } from '@/components/nucleo/EntreProblemas';
import { ProblemaNucleo } from '@/components/nucleo/ProblemaNucleo';
import { ResumenSesion, type ResultadoProblema } from '@/components/nucleo/ResumenSesion';
import { BarraAvance, EntreDiagnostico, FinDiagnostico, IntroDiagnostico } from '@/components/nucleo/Diagnostico';
import { getErrorMessage } from '@/services/api';
import { CLAVE_ESTADO_NUCLEO, CLAVE_MEDALLAS_NUCLEO, CLAVE_PROGRESO_NUCLEO, nucleoService } from '@/services/nucleoService';
import { useThemeStore } from '@/store/themeStore';
import type { Celebracion, Problema, ProblemaTurno, ResultadoRespuesta, SesionActivaNucleo } from '@/types/nucleo';
import { iconoDelTema } from '@/utils/nucleo/iconos';

type Fase =
  | { tipo: 'cargando' }
  | { tipo: 'aviso'; sesion: SesionActivaNucleo }
  | { tipo: 'intro-diagnostico'; retomando: boolean }
  | { tipo: 'entre-diagnostico'; resultado: ResultadoRespuesta }
  | { tipo: 'fin-diagnostico' }
  | { tipo: 'sin-lecciones' }
  | { tipo: 'problema'; turno: ProblemaTurno & { problema: Problema; problema_sesion_id: number } }
  | { tipo: 'entre'; resultado: ResultadoRespuesta; problema: Problema }
  | { tipo: 'resumen' }
  | { tipo: 'error'; mensaje: string };

export function NucleoPracticePage() {
  const navigate = useNavigate();
  const location = useLocation();
  const queryClient = useQueryClient();
  const temaActivoId = useThemeStore(s => s.temaActivoId);
  const retomar = (location.state as { retomar?: boolean } | null)?.retomar === true;

  const [fase, setFase] = useState<Fase>({ tipo: 'cargando' });
  const [sesion, setSesion] = useState<{ id: number; cantidad: number; progreso: number; diagnostico: boolean } | null>(null);
  const [avance, setAvance] = useState(0);
  const [celebraciones, setCelebraciones] = useState<Celebracion[]>([]);
  const [nivel, setNivel] = useState<ResultadoRespuesta['nivel']>(null);
  const [resultados, setResultados] = useState<ResultadoProblema[]>([]);
  const [ocupado, setOcupado] = useState(false);
  const iniciado = useRef(false);
  const esDiagnostico = useRef(false);

  const fallar = (e: unknown) => setFase({ tipo: 'error', mensaje: getErrorMessage(e) });

  const cargarSiguiente = useCallback(async (sesionId: number) => {
    setFase({ tipo: 'cargando' });
    try {
      const turno = await nucleoService.siguiente(sesionId);
      if (turno.sesion_completada || !turno.problema || turno.problema_sesion_id == null) {
        setFase({ tipo: esDiagnostico.current ? 'fin-diagnostico' : 'resumen' });
        return;
      }
      if (turno.diagnostico && turno.avance != null) setAvance(turno.avance);
      setSesion(s => (s ? { ...s, progreso: turno.orden ?? s.progreso } : s));
      setFase({ tipo: 'problema', turno: turno as ProblemaTurno & { problema: Problema; problema_sesion_id: number } });
    } catch (e) {
      fallar(e);
    }
  }, []);

  const ruta = location.pathname;
  const empezar = useCallback(async () => {
    setFase({ tipo: 'cargando' });
    try {
      const s = await nucleoService.iniciar();
      esDiagnostico.current = s.tipo === 'diagnostico';
      setSesion({ id: s.sesion_id, cantidad: s.cantidad_problemas, progreso: s.progreso, diagnostico: esDiagnostico.current });
      setAvance(0);
      setResultados([]);
      setCelebraciones([]);
      setNivel(null);
      queryClient.invalidateQueries({ queryKey: CLAVE_ESTADO_NUCLEO });
      // Si se recarga la página, se retoma esta sesión sin preguntar
      navigate(ruta, { replace: true, state: { retomar: true } });
      await cargarSiguiente(s.sesion_id);
    } catch (e) {
      fallar(e);
    }
  }, [cargarSiguiente, queryClient, navigate, ruta]);

  useEffect(() => {
    if (iniciado.current) return; // StrictMode monta dos veces
    iniciado.current = true;
    (async () => {
      if (retomar) return empezar();
      try {
        const estado = await nucleoService.estado();
        if (estado.sesion_activa?.tipo === 'diagnostico') setFase({ tipo: 'intro-diagnostico', retomando: true });
        else if (estado.sesion_activa) setFase({ tipo: 'aviso', sesion: estado.sesion_activa });
        else if (estado.disponible && estado.diagnostico_pendiente) setFase({ tipo: 'intro-diagnostico', retomando: false });
        else if (!estado.disponible) setFase({ tipo: 'sin-lecciones' });
        else await empezar();
      } catch (e) {
        fallar(e);
      }
    })();
  }, [retomar, empezar]);

  const descartarYEmpezar = async (sesionId: number) => {
    setOcupado(true);
    try {
      await nucleoService.descartar(sesionId);
      await empezar();
    } catch (e) {
      fallar(e);
    } finally {
      setOcupado(false);
    }
  };

  const alTerminarProblema = (resultado: ResultadoRespuesta, problema: Problema) => {
    if (sesion?.diagnostico) {
      if (resultado.diagnostico) setAvance(resultado.diagnostico.avance);
      if (resultado.sesion_completada) {
        queryClient.invalidateQueries({ queryKey: CLAVE_ESTADO_NUCLEO });
        setFase({ tipo: 'fin-diagnostico' });
      } else {
        setFase({ tipo: 'entre-diagnostico', resultado });
      }
      return;
    }
    setResultados(r => [...r, { correcto: resultado.correcto === true, experiencia: resultado.experiencia_ganada, saldo: resultado.saldo_ganado }]);
    if (resultado.celebraciones?.length) setCelebraciones(c => [...c, ...resultado.celebraciones!]);
    if (resultado.nivel) setNivel(resultado.nivel);
    setFase({ tipo: 'entre', resultado, problema });
  };

  const alSiguiente = (resultado: ResultadoRespuesta) => {
    if (resultado.sesion_completada || !sesion) {
      queryClient.invalidateQueries({ queryKey: CLAVE_ESTADO_NUCLEO });
      queryClient.invalidateQueries({ queryKey: CLAVE_PROGRESO_NUCLEO });
      queryClient.invalidateQueries({ queryKey: CLAVE_MEDALLAS_NUCLEO });
      queryClient.invalidateQueries({ queryKey: ['saldo-estudiante'] });
      setFase({ tipo: 'resumen' });
    } else {
      cargarSiguiente(sesion.id);
    }
  };

  const salir = () => {
    queryClient.invalidateQueries({ queryKey: CLAVE_ESTADO_NUCLEO });
    queryClient.invalidateQueries({ queryKey: CLAVE_PROGRESO_NUCLEO });
    queryClient.invalidateQueries({ queryKey: CLAVE_MEDALLAS_NUCLEO });
    queryClient.invalidateQueries({ queryKey: ['saldo-estudiante'] });
    navigate('/student/dashboard');
  };

  const enPractica = fase.tipo === 'problema' || fase.tipo === 'entre';
  const enDiagnostico = !!sesion?.diagnostico && (fase.tipo === 'problema' || fase.tipo === 'entre-diagnostico');

  return (
    <div className="mx-auto flex min-h-[calc(100vh-6rem)] w-full max-w-4xl flex-col px-4 py-3 md:landscape:max-w-6xl">
      <div className="mb-3 flex items-center justify-between">
        <button
          type="button"
          onClick={salir}
          aria-label="Salir de la práctica"
          data-testid="salir"
          className="flex h-14 w-14 items-center justify-center rounded-2xl border-2 border-slate-300 bg-white text-slate-600"
        >
          <X className="h-9 w-9" />
        </button>
        {enDiagnostico && <BarraAvance avance={avance} />}
        {enPractica && sesion && !sesion.diagnostico && (
          <span className="rounded-full bg-white/80 px-5 py-2 text-xl font-semibold text-slate-600" data-testid="contador">
            {Math.min(sesion.progreso + 1, sesion.cantidad)} de {sesion.cantidad}
          </span>
        )}
      </div>

      <div className="flex flex-1 flex-col justify-center rounded-[2rem] bg-white/90 p-4 shadow-sm md:landscape:p-6">
        {fase.tipo === 'cargando' && <p className="text-center text-2xl text-slate-500">Cargando…</p>}

        {fase.tipo === 'aviso' && (
          <AvisoSesionAMedias
            sesion={fase.sesion}
            ocupado={ocupado}
            textoDescartar="Empezar de nuevo"
            onContinuar={empezar}
            onDescartar={() => descartarYEmpezar(fase.sesion.sesion_id)}
          />
        )}

        {fase.tipo === 'intro-diagnostico' && (
          <IntroDiagnostico retomando={fase.retomando} onEmpezar={empezar} />
        )}

        {fase.tipo === 'entre-diagnostico' && sesion && (
          <EntreDiagnostico onSiguiente={() => cargarSiguiente(sesion.id)} />
        )}

        {fase.tipo === 'fin-diagnostico' && <FinDiagnostico onPracticar={empezar} onInicio={salir} />}

        {fase.tipo === 'sin-lecciones' && (
          <p className="text-center text-2xl text-slate-700">
            Tu profesor todavía no habilitó lecciones para practicar.
          </p>
        )}

        {fase.tipo === 'problema' && sesion && (
          <ProblemaNucleo
            key={fase.turno.problema_sesion_id}
            sesionId={sesion.id}
            turno={fase.turno}
            icono={iconoDelTema(temaActivoId)}
            tema={temaActivoId}
            onTerminado={alTerminarProblema}
          />
        )}

        {fase.tipo === 'entre' && (
          <EntreProblemas resultado={fase.resultado} problema={fase.problema} onSiguiente={() => alSiguiente(fase.resultado)} />
        )}

        {fase.tipo === 'resumen' && (
          <ResumenSesion resultados={resultados} celebraciones={celebraciones} nivel={nivel} onInicio={salir} onOtra={empezar} />
        )}

        {fase.tipo === 'error' && (
          <div className="flex flex-col items-center gap-6 text-center">
            <p className="text-2xl text-red-700">{fase.mensaje}</p>
            <button type="button" onClick={salir} className="min-h-[4.5rem] rounded-2xl bg-primary px-8 text-2xl font-bold text-primary-foreground">
              Volver al inicio
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
