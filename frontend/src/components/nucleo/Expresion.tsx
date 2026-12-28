/**
 * Expresión con huecos tipados: número, opción, fracción y cantidad con unidades.
 *
 * - Los huecos que se responden arrastrando (banco u opciones) son zonas donde se suelta una
 *   ficha; tocarlos solo elige qué banco se muestra, no coloca nada.
 * - Los campos de teclado se eligen tocándolos y se llenan con el teclado en pantalla.
 * - En columnas (fase 8a) la disposición la da Columnas.tsx; el hueco del resultado es el mismo.
 * - Sin animaciones: el resaltado al arrastrar encima y la marca de error son cambios de color.
 */

import { useDroppable } from '@dnd-kit/core';
import { cn } from '@/lib/utils';
import { tamanoExpresion } from '@/utils/nucleo/expresion';
import type { Hueco, Lugar, ProblemaExpresion, Respuestas, Segmento, ValorFraccion } from '@/types/nucleo';
import { cifrasEnColumnas, type Prestamos } from '@/utils/nucleo/columnas';
import { claveCampo, seArrastra, type Campo } from '@/utils/nucleo/respuestas';
import { Columnas } from './Columnas';

export const ID_ZONA = (huecoId: string) => `hueco:${huecoId}`;

interface ExpresionProps {
  problema: ProblemaExpresion;
  respuestas: Respuestas;
  /** Huecos marcados como incorrectos en el último intento */
  marcas?: Set<string>;
  /** Clave del campo de teclado activo (claveCampo) */
  campoActivo?: string | null;
  /** Hueco cuyo banco se muestra */
  huecoBancoActivo?: string | null;
  onElegirCampo?: (campo: Campo) => void;
  onElegirHuecoBanco?: (huecoId: string) => void;
  /** Solo lectura (solución entre problemas) */
  soloLectura?: boolean;
  /** Ficha que se arrastra ahora: resalta los huecos que la aceptan */
  huecoArrastrando?: string | null;
  /** Columnas: llevadas anotadas y qué hacer al tocar un recuadro */
  llevadas?: Partial<Record<Lugar, boolean>>;
  onLlevada?: (lugar: Lugar) => void;
  /** Columnas, al restar: préstamos anotados y qué hacer al tocar una cifra de arriba */
  prestamos?: Prestamos;
  onPrestamo?: (lugar: Lugar) => void;
}

const BASE_CAJA =
  'inline-flex items-center justify-center rounded-2xl border-4 font-bold select-none min-h-[5.5rem] min-w-[5.5rem] px-3';

function textoOpcion(h: Hueco, valor: string | undefined): string {
  if (valor === undefined) return '';
  if (h.tipo === 'opcion') return h.opciones.find(o => o.id === valor)?.texto ?? valor;
  return valor;
}

/** El número del hueco. En columnas, cada cifra bajo la suya; si tiene más cifras que columnas (715 en
 * D y U), va entero y más pequeño. */
function TextoHueco({ texto, columnas }: { texto: string; columnas?: number }) {
  if (!columnas || !texto) return <>{texto || '?'}</>;
  const cifras = cifrasEnColumnas(texto, columnas);
  if (!cifras) return <span className="text-4xl tabular-nums">{texto}</span>;
  return (
    <span className="grid w-full justify-items-center text-5xl tabular-nums" aria-hidden
      style={{ gridTemplateColumns: `repeat(${columnas}, 1fr)` }}>
      {cifras.map((c, i) => <span key={i}>{c}</span>)}
    </span>
  );
}

function ZonaArrastre({
  hueco, valor, marcado, activo, resaltar, soloLectura, onElegir, columnas,
}: {
  hueco: Hueco;
  valor: string | undefined;
  marcado: boolean;
  activo: boolean;
  resaltar: boolean;
  soloLectura?: boolean;
  onElegir?: () => void;
  columnas?: number;
}) {
  const { setNodeRef, isOver } = useDroppable({ id: ID_ZONA(hueco.id), data: { huecoId: hueco.id }, disabled: soloLectura });
  const texto = textoOpcion(hueco, valor);
  return (
    <button
      ref={setNodeRef}
      type="button"
      disabled={soloLectura}
      onClick={onElegir}
      aria-label={texto ? `Espacio con ${texto}` : 'Espacio vacío: arrastra aquí la respuesta'}
      data-testid={`hueco-${hueco.id}`}
      data-marcado={marcado || undefined}
      className={cn(
        BASE_CAJA,
        // Una cantidad completa ("13 cm 9 mm") va más pequeña y en una sola línea
        hueco.tipo === 'cantidad' ? 'min-w-[9rem] whitespace-nowrap text-4xl' : 'text-5xl',
        columnas && 'min-h-[4.75rem] w-full px-0',
        texto ? 'border-solid bg-white text-slate-900' : 'border-dashed bg-slate-50 text-slate-400',
        activo && !soloLectura && 'border-primary',
        !activo && !marcado && 'border-slate-400',
        resaltar && 'border-primary bg-primary/10',
        isOver && 'border-primary bg-primary/20',
        marcado && 'border-orange-500 bg-orange-50',
        soloLectura && 'border-green-600 bg-green-50 text-green-800',
      )}
    >
      <TextoHueco texto={texto} columnas={columnas} />
    </button>
  );
}

function CampoTeclado({
  campo, valor, activo, marcado, soloLectura, onElegir, ancho = 'min-w-[5.5rem]', etiqueta, columnas,
}: {
  campo: Campo;
  valor: string;
  activo: boolean;
  marcado: boolean;
  soloLectura?: boolean;
  onElegir?: (c: Campo) => void;
  ancho?: string;
  etiqueta: string;
  columnas?: number;
}) {
  return (
    <button
      type="button"
      disabled={soloLectura}
      onClick={() => onElegir?.(campo)}
      aria-label={etiqueta}
      aria-pressed={activo}
      data-testid={`campo-${claveCampo(campo)}`}
      className={cn(
        BASE_CAJA,
        ancho,
        'text-5xl',
        columnas && 'min-h-[4.75rem] w-full px-0',
        valor ? 'bg-white text-slate-900' : 'bg-slate-50 text-slate-400 border-dashed',
        activo && !soloLectura ? 'border-primary ring-4 ring-primary/30' : 'border-slate-400',
        marcado && 'border-orange-500 bg-orange-50',
        soloLectura && 'border-green-600 bg-green-50 text-green-800',
      )}
    >
      <TextoHueco texto={valor} columnas={columnas} />
    </button>
  );
}

function FraccionFija({ numerador, denominador }: { numerador: number; denominador: number }) {
  return (
    <span className="inline-flex flex-col items-center text-4xl font-bold leading-none">
      <span>{numerador}</span>
      <span className="my-1 h-1 w-12 rounded bg-current" />
      <span>{denominador}</span>
    </span>
  );
}

export function Expresion({
  problema, respuestas, marcas, campoActivo, huecoBancoActivo, onElegirCampo, onElegirHuecoBanco,
  soloLectura, huecoArrastrando, llevadas, onLlevada, prestamos, onPrestamo,
}: ExpresionProps) {
  const huecos = new Map(problema.huecos.map(h => [h.id, h]));
  const enColumnas = problema.presentacion?.tipo === 'columnas' ? problema.presentacion : null;
  const columnas = enColumnas?.columnas.length;
  // Multiplicación: "en cada grupo" y "grupos" debajo de los huecos, para que el orden no se adivine
  const rotulos = problema.presentacion && 'rotulos' in problema.presentacion ? problema.presentacion.rotulos : undefined;

  const renderHueco = (h: Hueco) => {
    const marcado = !!marcas?.has(h.id);
    const v = respuestas[h.id];
    if (seArrastra(h)) {
      return (
        <ZonaArrastre
          hueco={h}
          valor={typeof v === 'string' ? v : undefined}
          marcado={marcado}
          activo={huecoBancoActivo === h.id}
          resaltar={huecoArrastrando === h.id}
          soloLectura={soloLectura}
          onElegir={() => onElegirHuecoBanco?.(h.id)}
          columnas={columnas}
        />
      );
    }
    if (h.tipo === 'numero') {
      const campo = { huecoId: h.id };
      return (
        <CampoTeclado campo={campo} valor={typeof v === 'string' ? v : ''} marcado={marcado}
          activo={campoActivo === claveCampo(campo)} soloLectura={soloLectura} onElegir={onElegirCampo}
          etiqueta="Espacio para escribir el número" columnas={columnas} />
      );
    }
    if (h.tipo === 'fraccion') {
      const f = (v && typeof v === 'object' ? v : {}) as Partial<ValorFraccion>;
      const num = { huecoId: h.id, parte: 'numerador' };
      const den = { huecoId: h.id, parte: 'denominador' };
      return (
        <span className="inline-flex flex-col items-center gap-1">
          <CampoTeclado campo={num} valor={f.numerador ?? ''} marcado={marcado} soloLectura={soloLectura}
            activo={campoActivo === claveCampo(num)} onElegir={onElegirCampo} etiqueta="Numerador" />
          <span className="h-1.5 w-full rounded bg-slate-700" />
          <CampoTeclado campo={den} valor={f.denominador ?? ''} marcado={marcado} soloLectura={soloLectura}
            activo={campoActivo === claveCampo(den)} onElegir={onElegirCampo} etiqueta="Denominador" />
        </span>
      );
    }
    if (h.tipo === 'cantidad') {
      const c = (v && typeof v === 'object' ? v : {}) as Record<string, string>;
      return (
        <span className="inline-flex flex-wrap items-center gap-2">
          {h.unidades.map(u => {
            const campo = { huecoId: h.id, parte: u };
            return (
              <span key={u} className="inline-flex items-center gap-2">
                <CampoTeclado campo={campo} valor={c[u] ?? ''} marcado={marcado} soloLectura={soloLectura}
                  activo={campoActivo === claveCampo(campo)} onElegir={onElegirCampo}
                  etiqueta={`Cantidad de ${u}`} />
                <span className="text-4xl font-semibold">{u}</span>
              </span>
            );
          })}
        </span>
      );
    }
    return null;
  };

  if (enColumnas) {
    return (
      <div data-testid="expresion" data-medida="columnas">
        <Columnas presentacion={enColumnas} resultado={renderHueco(problema.huecos[0])} soloLectura={soloLectura}
          llevadas={llevadas} onLlevada={onLlevada} prestamos={prestamos} onPrestamo={onPrestamo} />
      </div>
    );
  }

  // Expresiones largas (dos cifras, pasos de la estrategia, tres números) van algo más pequeñas
  // para que quepan en una línea en la columna izquierda de la tablet horizontal.
  const medida = tamanoExpresion(problema.segmentos);
  const tamano = { normal: 'text-6xl', larga: 'text-5xl', muy_larga: 'text-4xl' }[medida];

  const renderSegmento = (s: Segmento, i: number) => {
    switch (s.tipo) {
      case 'texto':
        // Cinta: el "?" de `? = _` es el mismo que se ve en la cinta
        if (s.texto === '?') return <span key={i} className={`${tamano} font-bold text-rose-600`}>?</span>;
        return (
          <span key={i} className={cn(medida === 'normal' ? 'text-4xl' : 'text-3xl', 'font-semibold',
            // La coma o el punto van pegados al número: 6, 8, _, 12. Cada vez…
            /^[,.;]/.test(s.texto) && { normal: '-ml-5', larga: '-ml-3', muy_larga: problema.segmentos[i - 1]?.tipo === 'hueco' ? '-ml-1' : '-ml-2' }[medida])}>
            {s.texto}
          </span>
        );
      case 'numero':
        return <span key={i} className={`${tamano} font-bold tabular-nums`}>{s.valor}</span>;
      case 'fraccion':
        return <FraccionFija key={i} numerador={s.numerador} denominador={s.denominador} />;
      case 'simbolo':
        // El paréntesis va pegado al número que encierra: (8 + 2)
        return <span key={i} className={cn(tamano, 'font-bold text-slate-600', s.simbolo === '(' && '-mr-1.5',
          s.simbolo === ')' && '-ml-1.5')} aria-label={s.simbolo}>{s.simbolo}</span>;
      case 'hueco': {
        const h = huecos.get(s.hueco_id);
        if (h && rotulos?.[h.id]) {
          return (
            <span key={i} className="relative inline-flex min-w-[6.5rem] justify-center md:landscape:min-w-[5.25rem]">
              {renderHueco(h)}
              <span className="absolute left-1/2 top-full -translate-x-1/2 whitespace-nowrap text-base font-semibold text-slate-600"
                data-testid={`rotulo-${h.id}`}>{rotulos[h.id]}</span>
            </span>
          );
        }
        return h ? <span key={i}>{renderHueco(h)}</span> : null;
      }
    }
  };

  // Un texto ("decenas y", ",") va pegado al número o hueco que lo precede: si la expresión no cabe
  // en una línea, se parte entre grupos ("4 decenas y | 1 unidad | = _"), nunca dentro de uno. También
  // van juntos una medida ("10 cm 5 mm"), el = con su hueco y la frase final de un patrón ("Cada vez _ _").
  const grupos: number[][] = [];
  const frase = problema.segmentos.findIndex((s, i) => i > 0 && s.tipo === 'texto' && /^[A-Z]/.test(s.texto));
  problema.segmentos.forEach((s, i) => {
    const anterior = problema.segmentos[i - 1];
    const esSimbolo = (x: Segmento | undefined, texto: string) => x?.tipo === 'simbolo' && x.simbolo === texto;
    const siguiente = problema.segmentos[i + 1];
    if (frase > 0 && i >= frase) {
      if (i === frase) grupos.push([i]);
      else grupos[grupos.length - 1].push(i);
    } else if ((s.tipo === 'texto' && anterior && anterior.tipo !== 'simbolo')
      || (s.tipo === 'hueco' && esSimbolo(anterior, '='))
      || (s.tipo === 'numero' && anterior?.tipo === 'texto' && siguiente?.tipo === 'texto' && siguiente.texto === 'mm')
      || esSimbolo(s, ')') || esSimbolo(anterior, '(')) grupos[grupos.length - 1].push(i);
    else grupos.push([i]);
  });
  const separacion = { normal: 'gap-x-5', larga: 'gap-x-3', muy_larga: 'gap-x-2' }[medida];

  return (
    <div className={cn('flex flex-wrap items-center justify-center', rotulos ? 'gap-y-8 pb-6' : 'gap-y-4', separacion,
      // Con 2 o 3 huecos se parte en varias líneas en horizontal: huecos algo más bajos para que quepan
      medida === 'muy_larga' && 'md:landscape:gap-y-2 md:landscape:[&_[data-testid^=hueco-]]:min-h-[4.75rem]',
      // Anotar la operación (_ _ _ = _) o plantear el producto (_ × _ = _, con rótulos): los huecos en una
      // línea, también con números de 3 cifras
      problema.huecos.length >= (rotulos ? 3 : 4) && 'md:landscape:gap-x-2 md:landscape:[&_[data-testid^=hueco-]]:min-w-[4.5rem] '
        + 'md:landscape:[&_[data-testid^=hueco-]]:px-1 md:landscape:[&_[data-testid^=hueco-]]:text-4xl')}
      data-testid="expresion" data-medida={medida}>
      {grupos.map(g => (
        <span key={g[0]} className={cn('inline-flex items-center whitespace-nowrap', separacion,
          rotulos && problema.huecos.length >= 3 && 'md:landscape:gap-x-2')}>
          {g.map(i => renderSegmento(problema.segmentos[i], i))}
        </span>
      ))}
    </div>
  );
}
