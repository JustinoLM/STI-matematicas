/**
 * Grupos iguales (2.º, fase 8c): recipientes con la misma cantidad del objeto del tema. Es el dibujo de
 * "en cada grupo × grupos". Con 0 en cada grupo se ven los recipientes vacíos; con 0 grupos, un hueco
 * punteado que dice que no hay ninguno.
 */

import type { PresentacionGrupos } from '@/types/nucleo';
import { geometriaGrupos } from '@/utils/nucleo/grupos';
import type { VocabularioTema } from '@/utils/nucleo/plantillas';

interface GruposProps {
  presentacion: PresentacionGrupos;
  icono: string;
  vocabulario: VocabularioTema;
}

export function Grupos({ presentacion, icono, vocabulario }: GruposProps) {
  const { grupo, objeto } = vocabulario;
  const { en_cada: n, grupos } = presentacion;
  if (grupos === 0) {
    return (
      <div className="flex min-h-[5rem] items-center justify-center rounded-2xl border-4 border-dashed border-slate-400 px-8 text-2xl font-semibold text-slate-600"
        data-testid="sin-grupos">
        {grupo.femenino ? 'Ninguna' : 'Ningún'} {grupo.singular}
      </div>
    );
  }
  const g = geometriaGrupos(presentacion);
  const descripcion = `${grupos} ${grupos === 1 ? grupo.singular : grupo.plural} con ${n} ${n === 1 ? objeto.singular : objeto.plural}`
    + (grupos === 1 ? '' : grupo.femenino ? ' cada una' : ' cada uno');
  return (
    <svg viewBox={`0 0 ${g.ancho} ${g.alto}`} role="img" aria-label={descripcion} data-testid="grupos"
      className="h-auto max-w-full select-none" style={{ width: g.ancho }}>
      {g.grupos.map((c, i) => (
        <g key={i} transform={`translate(${c.x},${c.y})`} data-testid="recipiente">
          {/* El recipiente: caja con el borde de abajo y los lados más gruesos, abierta arriba */}
          <rect width={g.anchoGrupo} height={g.altoGrupo} rx={12} className="fill-amber-50" />
          <path d={`M0,4 V${g.altoGrupo - 12} Q0,${g.altoGrupo} 12,${g.altoGrupo} H${g.anchoGrupo - 12} Q${g.anchoGrupo},${g.altoGrupo} ${g.anchoGrupo},${g.altoGrupo - 12} V4`}
            fill="none" strokeWidth={4} strokeLinecap="round" className="stroke-amber-700" />
          {g.objetos.map((o, k) => (
            <text key={k} x={o.x} y={o.y} textAnchor="middle" dominantBaseline="central" fontSize={23} aria-hidden
              data-testid="objeto">{icono}</text>
          ))}
        </g>
      ))}
    </svg>
  );
}
