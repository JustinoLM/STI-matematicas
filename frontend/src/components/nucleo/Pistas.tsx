/**
 * Pistas del problema (fase 8d): el botón, que va junto a "Comprobar", y la franja donde se leen.
 *
 * La franja va dentro de la página, nunca encima: no tapa el problema, el dibujo ni el teclado. Se
 * lee una pista a la vez y las demás quedan a un toque, en los números, para que los problemas altos
 * (columnas, bloques) sigan cabiendo en la tablet acostada. Ahí la franja sube al espacio libre entre
 * la "X" de salir y el contador de la página (de ahí el margen negativo).
 */

import { useEffect, useRef } from 'react';
import { Lightbulb, Volume2 } from 'lucide-react';
import type { EstadoPistas } from '@/hooks/usePistas';
import { cn } from '@/lib/utils';
import { textoAviso } from '@/utils/nucleo/pistas';

interface BotonPistaProps {
  pistas: EstadoPistas;
  onPedir: () => void;
  deshabilitado: boolean;
  /** Para devolver el foco al cerrar el aviso */
  refBoton: React.RefObject<HTMLButtonElement>;
}

export function BotonPista({ pistas, onPedir, deshabilitado, refBoton }: BotonPistaProps) {
  const agotadas = pistas.siguiente === null;
  // aria-disabled en vez de disabled: así el foco del teclado no se pierde al ver la última pista
  const inactivo = agotadas || deshabilitado || pistas.pidiendo || pistas.avisando;
  return (
    <button
      ref={refBoton}
      type="button"
      onClick={() => { if (!inactivo) onPedir(); }}
      aria-disabled={inactivo}
      aria-busy={pistas.pidiendo}
      data-testid="boton-pista"
      className={cn(
        'flex min-h-[4.5rem] w-20 shrink-0 flex-col items-center justify-center rounded-3xl border-4 bg-white px-1 text-base font-bold leading-tight sm:w-32 sm:text-xl',
        agotadas ? 'border-slate-300 text-slate-600' : 'border-amber-500 text-amber-900',
        inactivo && !agotadas && 'opacity-60',
      )}
    >
      {agotadas ? 'No hay más pistas' : <><Lightbulb className="h-7 w-7" aria-hidden />Pista</>}
    </button>
  );
}

interface FranjaPistasProps {
  pistas: EstadoPistas;
  vozDisponible: boolean;
  onEscuchar: (texto: string) => void;
  onAceptar: () => void;
  onRechazar: () => void;
}

/** Trae la franja a la vista si quedó fuera de la pantalla (teléfono). Sin animación: durante el
 * problema no hay ninguna, y así también se respeta "reducir movimiento". */
function useALaVista(...cambios: unknown[]) {
  const ref = useRef<HTMLDivElement>(null);
  const primera = useRef(true);
  useEffect(() => {
    if (primera.current) { primera.current = false; return; }      // al retomar no se mueve la página
    ref.current?.scrollIntoView?.({ block: 'nearest', behavior: 'auto' });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, cambios);
  return ref;
}

export function FranjaPistas({ pistas, vozDisponible, onEscuchar, onAceptar, onRechazar }: FranjaPistasProps) {
  const { vistas, avisando, pidiendo, error, costo } = pistas;
  const ref = useALaVista(vistas.length, avisando, error);
  const refAviso = useRef<HTMLParagraphElement>(null);
  useEffect(() => { if (avisando) refAviso.current?.focus({ preventScroll: true }); }, [avisando]);

  const actual = vistas.find(v => v.nivel === pistas.elegida) ?? vistas.at(-1);
  const texto = avisando ? textoAviso(costo) : actual?.texto;
  const vacia = !texto && !error;

  // El contenedor vivo existe siempre: si naciera con el texto, el lector de pantalla no lo diría
  return (
    <div ref={ref} aria-live="polite" data-testid="franja-pistas"
      className={cn(vacia ? 'sr-only'      // fuera del flujo: sin pistas no ocupa ni un renglón
        : 'order-2 w-full scroll-mb-32 scroll-mt-2 rounded-2xl border-2 border-amber-300 bg-amber-50 px-3 py-2 md:landscape:order-first md:landscape:col-span-2 md:landscape:-mb-4 md:landscape:-mt-24 md:landscape:ml-14 md:landscape:mr-28 md:landscape:w-auto')}>
      {/* Horizontal: el texto y los números en una sola fila, para no empujar el problema */}
      {texto && (
        <div className={cn('flex flex-col gap-2', !avisando && 'md:landscape:flex-row md:landscape:items-center md:landscape:gap-4')}>
          <div className="flex flex-1 items-center gap-3">
            <Lightbulb className="hidden h-7 w-7 shrink-0 text-amber-700 sm:block" aria-hidden />
            <p ref={refAviso} tabIndex={avisando ? -1 : undefined}
              data-testid={avisando ? 'aviso-pista' : 'texto-pista'}
              className="flex-1 text-lg font-semibold leading-snug text-slate-800 outline-none sm:text-xl sm:leading-snug">
              {!avisando && <span className="sr-only">Pista {vistas.indexOf(actual!) + 1}: </span>}
              {texto}
            </p>
            {vozDisponible && (
              <button type="button" onClick={() => onEscuchar(texto)}
                aria-label={avisando ? 'Escuchar el aviso' : 'Escuchar la pista'} data-testid="voz-pista"
                className="flex h-14 w-14 shrink-0 items-center justify-center rounded-full border-4 border-primary bg-white text-primary">
                <Volume2 className="h-8 w-8" />
              </button>
            )}
          </div>

          {avisando && (
            <div className="flex shrink-0 justify-center gap-3">
              <button type="button" onClick={onRechazar} disabled={pidiendo} data-testid="aviso-no"
                className="min-h-[3.5rem] rounded-2xl border-4 border-slate-400 bg-white px-3 text-lg font-bold text-slate-700 sm:px-5 sm:text-xl">
                Ahora no
              </button>
              <button type="button" onClick={onAceptar} disabled={pidiendo} data-testid="aviso-si"
                className="min-h-[3.5rem] rounded-2xl border-4 border-amber-500 bg-white px-3 text-lg font-bold text-amber-900 disabled:opacity-60 sm:px-5 sm:text-xl">
                Ver la pista
              </button>
            </div>
          )}

          {!avisando && vistas.length > 1 && (
            <div role="group" aria-label="Volver a leer una pista" className="flex shrink-0 justify-center gap-3">
              {vistas.map((v, i) => (
                <button key={v.nivel} type="button" onClick={() => pistas.elegir(v.nivel)}
                  aria-pressed={v.nivel === actual?.nivel} aria-label={`Leer la pista ${i + 1}`} data-testid={`ver-pista-${v.nivel}`}
                  className={cn('h-12 min-w-[3rem] rounded-xl border-2 border-amber-600 px-3 text-xl font-bold',
                    v.nivel === actual?.nivel ? 'bg-amber-700 text-white' : 'bg-white text-amber-900')}>
                  {i + 1}
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      {error && <p className="text-center text-lg font-semibold text-orange-800" data-testid="error-pista">{error}</p>}
    </div>
  );
}
