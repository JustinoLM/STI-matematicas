/**
 * Gráfica de cinta (2.º, U4 L4, fase 8b): el total encima, con una llave de lado a lado, y los dos
 * pedazos debajo. Lo que falta lleva "?"; en la solución (`completa`) se escribe y se resalta.
 * No dice si hay que sumar o restar: eso lo decide el estudiante.
 */

import type { PresentacionCinta } from '@/types/nucleo';
import { ALTO_CINTA, ANCHO_CINTA, geometriaCinta, MARGEN_CINTA } from '@/utils/nucleo/cinta';

const Y_BARRA = 66;
const ALTO_BARRA = 56;
const RELLENO = ['fill-sky-200', 'fill-amber-200'];

export function Cinta({ presentacion, completa }: { presentacion: PresentacionCinta; completa?: boolean }) {
  const g = geometriaCinta(presentacion);
  const numero = (valor: number | null, completo: number) => (valor ?? (completa ? completo : '?'));
  const clase = (valor: number | null) =>
    `font-bold ${valor !== null ? 'fill-slate-900' : completa ? 'fill-green-700' : 'fill-rose-600'}`;
  const [izq, der, medio] = [MARGEN_CINTA, ANCHO_CINTA - MARGEN_CINTA, ANCHO_CINTA / 2];
  return (
    <svg viewBox={`0 0 ${ANCHO_CINTA} ${ALTO_CINTA}`} role="img" aria-label={g.descripcion} data-testid="cinta"
      className="h-auto w-full max-w-[30rem] select-none">
      <text x={medio} y={32} textAnchor="middle" fontSize={34} className={clase(g.total.valor)} data-testid="cinta-total">
        {numero(g.total.valor, g.total.completo)}
      </text>
      <path d={`M${izq},60 V48 H${der} V60 M${medio},48 V40`} fill="none" strokeWidth={3} strokeLinecap="round"
        className="stroke-slate-500" />
      {g.pedazos.map((p, i) => (
        <g key={i} data-testid={`cinta-parte-${i + 1}`}>
          <rect x={p.x} y={Y_BARRA} width={p.ancho} height={ALTO_BARRA} rx={4} strokeWidth={3}
            strokeDasharray={p.valor === null && !completa ? '8 6' : undefined}
            className={`stroke-slate-600 ${p.valor === null && !completa ? 'fill-white' : RELLENO[i]}`} />
          <text x={p.x + p.ancho / 2} y={Y_BARRA + 40} textAnchor="middle" fontSize={34} className={clase(p.valor)}>
            {numero(p.valor, p.completo)}
          </text>
        </g>
      ))}
    </svg>
  );
}
