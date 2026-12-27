/**
 * Suma o resta en columnas (fase 8a): los números alineados bajo C, D y U, el signo a la izquierda, la
 * raya y un solo hueco para el resultado, que se llena con el banco como en cualquier problema (el
 * hueco lo dibuja Expresion y llega como `resultado`).
 *
 * Encima de las columnas que pueden recibir una llevada hay un recuadro opcional: se toca para anotar
 * el 1 y se vuelve a tocar para quitarlo. No se califica; cada toque queda en los eventos. Al sumar dos
 * números la llevada siempre es 1, así que tocar basta, y no se confunde con arrastrar la respuesta.
 *
 * En la solución (soloLectura) los recuadros muestran las llevadas correctas.
 */

import type { ReactNode } from 'react';
import { cn } from '@/lib/utils';
import type { Lugar, PresentacionColumnas } from '@/types/nucleo';
import { cifrasEnColumnas, llevadasDeLaSuma, NOMBRE_LUGAR } from '@/utils/nucleo/columnas';

interface ColumnasProps {
  presentacion: PresentacionColumnas;
  resultado: ReactNode;
  llevadas?: Partial<Record<Lugar, boolean>>;
  onLlevada?: (lugar: Lugar) => void;
  soloLectura?: boolean;
}

export function Columnas({ presentacion, resultado, llevadas = {}, onLlevada, soloLectura }: ColumnasProps) {
  const { numeros, signo, columnas } = presentacion;
  const anotadas = soloLectura ? llevadasDeLaSuma(numeros, columnas) : llevadas;
  const conLlevadas = presentacion.llevadas.length > 0;
  return (
    <div
      className="inline-grid items-center justify-items-center"
      style={{ gridTemplateColumns: `3.5rem repeat(${columnas.length}, 4rem)` }}
      data-testid="columnas"
    >
      <span />
      {columnas.map(c => (
        <abbr key={c} title={NOMBRE_LUGAR[c]} className="text-lg font-bold leading-5 text-slate-500 no-underline"
          data-testid={`encabezado-${c}`}>
          {c}
        </abbr>
      ))}

      {conLlevadas && (
        <>
          <span />
          {columnas.map(c => presentacion.llevadas.includes(c) ? (
            <button
              key={c}
              type="button"
              disabled={soloLectura}
              onClick={() => onLlevada?.(c)}
              aria-pressed={!!anotadas[c]}
              aria-label={`Llevada a las ${NOMBRE_LUGAR[c]}`}
              data-testid={`llevada-${c}`}
              className={cn(
                'flex h-10 w-12 items-center justify-center rounded-xl border-[3px] text-2xl font-bold',
                anotadas[c] ? 'border-violet-600 bg-violet-100 text-violet-800' : 'border-dashed border-slate-300 bg-white',
              )}
            >
              {anotadas[c] ? '1' : ''}
            </button>
          ) : <span key={c} />)}
        </>
      )}

      {numeros.map((n, fila) => (
        <div key={fila} className="contents" data-testid={`sumando-${fila}`}>
          <span className="text-4xl font-bold text-slate-600" aria-label={fila === numeros.length - 1 ? signo : undefined}>
            {fila === numeros.length - 1 ? signo : ''}
          </span>
          {(cifrasEnColumnas(n, columnas.length) ?? []).map((cifra, i) => (
            <span key={i} className="text-5xl font-bold leading-[1.1] tabular-nums text-slate-900">{cifra}</span>
          ))}
        </div>
      ))}

      <span className="my-1.5 h-1 w-full rounded bg-slate-700" style={{ gridColumn: '1 / -1' }} aria-hidden />
      <span />
      <div style={{ gridColumn: '2 / -1' }} className="w-full">{resultado}</div>
    </div>
  );
}
