/**
 * Arreglo de filas y columnas (2.º, fase 8c), hasta 10 × 10. Cada columna es un grupo, como en el libro: por
 * eso las columnas alternan el fondo. Con dos partes, cada una lleva su color. El alto tiene un máximo, para
 * que con 10 filas se sigan viendo las fichas y "Comprobar" en tablet.
 */

import type { PresentacionArreglo } from '@/types/nucleo';
import { CELDA_ARREGLO as C, geometriaArreglo } from '@/utils/nucleo/grupos';

const COLORES = [
  { columnas: ['fill-sky-200', 'fill-sky-50'], borde: 'stroke-sky-700', punto: 'fill-sky-700' },
  { columnas: ['fill-orange-200', 'fill-orange-50'], borde: 'stroke-orange-700', punto: 'fill-orange-700' },
];

export function Arreglo({ presentacion }: { presentacion: PresentacionArreglo }) {
  const g = geometriaArreglo(presentacion);
  return (
    <svg viewBox={`0 0 ${g.ancho} ${g.alto}`} role="img" aria-label={g.descripcion} data-testid="arreglo"
      className="h-auto max-h-[10.5rem] max-w-full select-none" style={{ width: g.ancho }}>
      {g.partes.map((p, i) => (
        <g key={i} transform={`translate(${p.x},${p.y})`} data-testid="parte-arreglo">
          {Array.from({ length: p.columnas }, (_, c) => (
            <g key={c} data-testid="columna">
              <rect x={c * C} width={C} height={p.filas * C} className={COLORES[i].columnas[c % 2]} />
              {Array.from({ length: p.filas }, (_, f) => (
                <circle key={f} cx={(c + 0.5) * C} cy={(f + 0.5) * C} r={8} className={COLORES[i].punto} data-testid="punto" />
              ))}
            </g>
          ))}
          <rect width={p.columnas * C} height={p.filas * C} rx={4} fill="none" strokeWidth={2.5} className={COLORES[i].borde} />
        </g>
      ))}
    </svg>
  );
}
