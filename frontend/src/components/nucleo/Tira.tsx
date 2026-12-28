/**
 * Una longitud repetida (2.º, U7 L2, fase 8c): pedazos iguales, uno al lado del otro. El primero lleva su
 * medida; el total, encima, es lo que se pregunta (en la solución se escribe).
 */

import type { PresentacionTira } from '@/types/nucleo';
import { ALTO_TIRA, ANCHO_TIRA, geometriaTira } from '@/utils/nucleo/grupos';

export function Tira({ presentacion, completa }: { presentacion: PresentacionTira; completa?: boolean }) {
  const g = geometriaTira(presentacion);
  const medida = `${presentacion.medida} ${presentacion.unidad}`;
  const angosto = g.pedazos[0].ancho < 60;
  return (
    <svg viewBox={`0 0 ${ANCHO_TIRA} ${ALTO_TIRA}`} role="img" aria-label={g.descripcion} data-testid="tira"
      className="h-auto w-full max-w-[30rem] select-none">
      <text x={ANCHO_TIRA / 2} y={22} textAnchor="middle" fontSize={24}
        className={`font-bold ${completa ? 'fill-green-700' : 'fill-rose-600'}`} data-testid="tira-total">
        {completa ? `${g.total} ${presentacion.unidad}` : '?'}
      </text>
      <path d={`M4,42 V32 H${ANCHO_TIRA - 4} V42`} fill="none" strokeWidth={3} strokeLinecap="round" className="stroke-slate-500" />
      {g.pedazos.map((p, i) => (
        <rect key={i} x={p.x} y={48} width={p.ancho} height={44} rx={3} strokeWidth={3} data-testid="pedazo"
          className={`stroke-slate-600 ${i === 0 ? 'fill-amber-300' : 'fill-amber-100'}`} />
      ))}
      <text x={g.pedazos[0].x + g.pedazos[0].ancho / 2} y={angosto ? 76 : 78} textAnchor="middle" fontSize={angosto ? 15 : 22}
        className="fill-slate-900 font-bold">{medida}</text>
    </svg>
  );
}
