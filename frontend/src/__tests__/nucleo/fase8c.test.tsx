/**
 * Fase 8c (2.º): multiplicación. Grupos en recipientes, arreglos, tira de pedazos iguales, saltos iguales,
 * huecos rotulados, par o impar, enunciados y voz. El orden es siempre "en cada grupo × grupos".
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import { Arreglo } from '@/components/nucleo/Arreglo';
import { EntreProblemas } from '@/components/nucleo/EntreProblemas';
import { Grupos } from '@/components/nucleo/Grupos';
import { ProblemaNucleo, type EnviarRespuesta } from '@/components/nucleo/ProblemaNucleo';
import { Tira } from '@/components/nucleo/Tira';
import type { Hueco, PresentacionSemirrecta, ProblemaExpresion, ResultadoRespuesta, Segmento } from '@/types/nucleo';
import { geometriaArreglo, geometriaGrupos, geometriaTira } from '@/utils/nucleo/grupos';
import { instruccion, textoParaLeer } from '@/utils/nucleo/lectura';
import { textoEnunciado, vocabularioDelTema, VOCABULARIO_POR_TEMA } from '@/utils/nucleo/plantillas';
import { geometriaSemirrecta } from '@/utils/nucleo/semirrecta';
import { sumaBanco } from './fixtures';

const num = (valor: number): Segmento => ({ tipo: 'numero', valor: String(valor) });
const sim = (simbolo: string): Segmento => ({ tipo: 'simbolo', simbolo });
const txt = (texto: string): Segmento => ({ tipo: 'texto', texto });
const hueco = (hueco_id: string): Segmento => ({ tipo: 'hueco', hueco_id });
const banco = (id: string, ...valores: number[]): Hueco => ({ id, tipo: 'numero', banco: valores.map(v => ({ valor: String(v) })) });
const ROTULOS = { en_cada: 'en cada grupo', grupos: 'grupos', resultado: 'en total' };

const producto = (a: number, b: number, extra: Partial<ProblemaExpresion> = {}): ProblemaExpresion => ({
  ...sumaBanco, leccion_id: 'g2-u07-l01', iconos: null,
  segmentos: [num(a), sim('×'), num(b), sim('='), hueco('resultado')],
  huecos: [banco('resultado', a * b, a + b, a * (b + 1))],
  enunciado: { situacion: 'grupos_iguales', variante: 0, cantidades: [a, b] },
  presentacion: { tipo: 'grupos', en_cada: a, grupos: b }, ...extra,
});
const planteo: ProblemaExpresion = {
  ...producto(8, 3), leccion_id: 'g2-u05-l01',
  segmentos: [hueco('en_cada'), sim('×'), hueco('grupos'), sim('='), hueco('resultado')],
  huecos: [banco('en_cada', 8, 3, 7), banco('grupos', 3, 8, 4), banco('resultado', 24, 11, 16)],
  enunciado: { situacion: 'grupos_plantear', variante: 0, cantidades: [] },
  presentacion: { tipo: 'grupos', en_cada: 8, grupos: 3, rotulos: ROTULOS },
};
const paridad: ProblemaExpresion = {
  ...sumaBanco, leccion_id: 'g2-u05-l02', iconos: null,
  segmentos: [num(26), txt('es'), hueco('paridad')],
  huecos: [{ id: 'paridad', tipo: 'opcion', opciones: [{ id: 'par', texto: 'par' }, { id: 'impar', texto: 'impar' }] }],
  enunciado: { situacion: 'pares', variante: 0, cantidades: [26] },
};
const longitud = producto(4, 3, {
  segmentos: [num(4), txt('cm'), sim('×'), num(3), sim('='), hueco('resultado'), txt('cm')],
  enunciado: { situacion: 'veces_longitud', variante: 0, cantidades: [4, 3] },
  presentacion: { tipo: 'tira', medida: 4, unidad: 'cm', veces: 3 },
});

const resultado = (extra: Partial<ResultadoRespuesta> = {}): ResultadoRespuesta => ({
  correcto: true, huecos: {}, intentos_restantes: 0, problema_terminado: true, solucion: null,
  experiencia_ganada: 3, saldo_ganado: 3, evento_dominio: null, sesion_completada: false, ...extra,
});
function montar(problema: ProblemaExpresion, tema = 'tema-princesas') {
  const enviar = vi.fn<Parameters<EnviarRespuesta>, ReturnType<EnviarRespuesta>>().mockResolvedValue(resultado());
  let ahora = 0;
  render(
    <ProblemaNucleo sesionId={5} icono="💎" tema={tema} enviar={enviar} onTerminado={vi.fn()} reloj={() => (ahora += 100)}
      turno={{ sesion_completada: false, problema_sesion_id: 9, orden: 0, problema, intentos_restantes: 3 }} />,
  );
  return enviar;
}
/** Hueco que queda debajo de la ficha al soltarla (jsdom no tiene medidas) */
let destino = '';
async function arrastrar(valor: string, hueco = 'resultado') {
  destino = `hueco-${hueco}`;
  const ficha = screen.getByTestId(`ficha-${valor}`);
  ficha.focus();
  await act(async () => { fireEvent.keyDown(ficha, { code: 'Space', key: ' ' }); });
  await act(async () => { fireEvent.keyDown(ficha, { code: 'Space', key: ' ' }); });
}
const solucion = (problema: ProblemaExpresion, s: Record<string, unknown>) =>
  render(<EntreProblemas problema={problema} onSiguiente={vi.fn()} resultado={resultado({ correcto: false, solucion: s })} />);

const rectOriginal = Element.prototype.getBoundingClientRect;
beforeEach(() => {
  Element.prototype.getBoundingClientRect = function (this: Element) {
    const id = this.getAttribute?.('data-testid') ?? '';
    const r = id === destino ? { x: 0, y: 0, width: 1000, height: 1000 } : id.startsWith('hueco-') ? { x: 5000, y: 5000, width: 10, height: 10 } : { x: 10, y: 10, width: 50, height: 50 };
    return { ...r, top: r.y, left: r.x, right: r.x + r.width, bottom: r.y + r.height, toJSON() { return r; } } as DOMRect;
  };
});
afterEach(() => { Element.prototype.getBoundingClientRect = rectOriginal; });

describe('grupos en recipientes', () => {
  const dibujar = (en_cada: number, grupos: number, tema = 'tema-princesas') =>
    render(<Grupos presentacion={{ tipo: 'grupos', en_cada, grupos }} icono="💎" vocabulario={vocabularioDelTema(tema)} />);

  it('un recipiente por grupo, con los objetos del tema', () => {
    dibujar(8, 3);
    expect(screen.getAllByTestId('recipiente')).toHaveLength(3);
    expect(screen.getAllByTestId('objeto')).toHaveLength(24);
    expect(screen.getByRole('img', { name: '3 cofres con 8 gemas cada uno' })).toBeInTheDocument();
  });

  it('todo lo que cabe en el límite queda dentro del dibujo y sin encimarse', () => {
    for (let a = 0; a <= 10; a++) {
      for (let b = 1; b <= (a === 0 ? 10 : 6); b++) {
        if (a * b > 30) continue;
        const g = geometriaGrupos({ tipo: 'grupos', en_cada: a, grupos: b });
        expect(g.grupos).toHaveLength(b);
        expect(g.objetos).toHaveLength(a);
        expect(g.ancho).toBeLessThanOrEqual(540);
        expect(g.alto).toBeLessThanOrEqual(230);
        for (const c of g.grupos) {
          expect(c.x).toBeGreaterThanOrEqual(0);
          expect(c.x + g.anchoGrupo).toBeLessThanOrEqual(g.ancho);
          expect(c.y + g.altoGrupo).toBeLessThanOrEqual(g.alto);
        }
        expect(new Set(g.grupos.map(c => `${c.x},${c.y}`)).size).toBe(b);
        expect(new Set(g.objetos.map(o => `${o.x},${o.y}`)).size).toBe(a);
        g.objetos.forEach(o => expect(o.x > 12 && o.x < g.anchoGrupo - 12 && o.y < g.altoGrupo - 12).toBe(true));
      }
    }
  });

  it('con 0 en cada grupo se ven vacíos; con 0 grupos, dice que no hay ninguno', () => {
    dibujar(0, 3);
    expect(screen.getAllByTestId('recipiente')).toHaveLength(3);
    expect(screen.queryByTestId('objeto')).toBeNull();
    dibujar(3, 0);
    expect(screen.getByTestId('sin-grupos')).toHaveTextContent('Ningún cofre');
    dibujar(3, 0, 'tema-default');
    expect(screen.getAllByTestId('sin-grupos')[1]).toHaveTextContent('Ninguna canasta');
  });
});

describe('arreglo y tira', () => {
  it('cada columna es un grupo, hasta 10 × 10', () => {
    render(<Arreglo presentacion={{ tipo: 'arreglo', partes: [{ en_cada: 10, grupos: 10 }] }} />);
    expect(screen.getAllByTestId('columna')).toHaveLength(10);
    expect(screen.getAllByTestId('punto')).toHaveLength(100);
    expect(geometriaArreglo({ tipo: 'arreglo', partes: [{ en_cada: 4, grupos: 6 }] }).descripcion).toBe('Arreglo: 6 columnas de 4.');
  });

  it('las dos partes van juntas, sobre la misma base', () => {
    const g = geometriaArreglo({ tipo: 'arreglo', partes: [{ en_cada: 2, grupos: 3 }, { en_cada: 4, grupos: 5 }] });
    const base = g.partes.map(p => p.y + p.filas * 24);
    expect(base[0]).toBe(base[1]);
    expect(g.partes[1].x).toBe(g.partes[0].x + 3 * 24);
  });

  it('la tira tiene un pedazo por vez, y el total solo en la solución', () => {
    const p = { tipo: 'tira' as const, medida: 4, unidad: 'cm', veces: 3 };
    const { rerender } = render(<Tira presentacion={p} />);
    expect(screen.getAllByTestId('pedazo')).toHaveLength(3);
    expect(screen.getByTestId('tira-total')).toHaveTextContent('?');
    rerender(<Tira presentacion={p} completa />);
    expect(screen.getByTestId('tira-total')).toHaveTextContent('12 cm');
    expect(geometriaTira({ ...p, veces: 10 }).pedazos[9].x).toBeLessThan(480);
  });
});

describe('saltos iguales', () => {
  const p: PresentacionSemirrecta = {
    tipo: 'semirrecta', desde: 0, hasta: 50, marcas_cada: 1, etiquetas_cada: 10, inicio: 0, salto: 5, saltos: 9,
    sentido: 'derecha', conteo: 'saltos',
  };
  it('sobre cada salto va cuántos van: el resultado no se lee en el dibujo', () => {
    expect(geometriaSemirrecta(p).arcos.map(a => a.conteo)).toEqual(['1', '2', '3', '4', '5', '6', '7', '8', '9']);
    expect(geometriaSemirrecta(p).llegada).toBeNull();
    // Los de suma y resta siguen contando lo avanzado
    expect(geometriaSemirrecta({ ...p, conteo: undefined }).arcos[1].conteo).toBe('10');
  });
  it('de 2 en 2 y hasta 100 también caben los números', () => {
    expect(geometriaSemirrecta({ ...p, salto: 2, saltos: 10, hasta: 30 }).arcos.every(a => a.conteo)).toBe(true);
    expect(geometriaSemirrecta({ ...p, salto: 10, saltos: 10, hasta: 100 }).arcos.map(a => a.conteo)[9]).toBe('10');
  });
});

describe('en la pantalla', () => {
  it('plantear: los huecos llevan su rótulo y se envían por separado', async () => {
    const enviar = montar(planteo);
    expect(screen.getByTestId('rotulo-en_cada')).toHaveTextContent('en cada grupo');
    expect(screen.getByTestId('rotulo-grupos')).toHaveTextContent('grupos');
    expect(screen.getAllByTestId('recipiente')).toHaveLength(3);
    await arrastrar('8', 'en_cada');
    await arrastrar('3', 'grupos');
    await arrastrar('24');
    await act(async () => { fireEvent.click(screen.getByTestId('comprobar')); });
    expect(enviar.mock.calls[0][2].respuestas).toEqual({ en_cada: '8', grupos: '3', resultado: '24' });
  });

  it('un producto corriente no lleva rótulos', () => {
    montar(producto(6, 4));
    expect(screen.queryByTestId(/^rotulo-/)).toBeNull();
  });

  it('par o impar: dos palabras para arrastrar', async () => {
    const enviar = montar(paridad);
    expect(screen.getByTestId('instruccion')).toHaveTextContent('Arrastra la palabra: par o impar.');
    await arrastrar('par', 'paridad');
    await act(async () => { fireEvent.click(screen.getByTestId('comprobar')); });
    expect(enviar.mock.calls[0][2].respuestas).toEqual({ paridad: 'par' });
  });

  it('la solución muestra el dibujo', () => {
    solucion(producto(6, 4), { resultado: '24' });
    expect(screen.getAllByTestId('recipiente')).toHaveLength(4);
    solucion(longitud, { resultado: '12' });
    expect(screen.getByTestId('tira-total')).toHaveTextContent('12 cm');
    solucion(producto(4, 6, { presentacion: { tipo: 'arreglo', partes: [{ en_cada: 4, grupos: 6 }] } }), { resultado: '24' });
    expect(screen.getAllByTestId('columna')).toHaveLength(6);
  });
});

describe('enunciados e instrucciones', () => {
  const de = (situacion: string, cantidades: number[], tema = 'tema-princesas', variante = 0) =>
    textoEnunciado(producto(1, 1, { enunciado: { situacion, variante, cantidades } }), tema);

  it('concuerda con el recipiente y el objeto', () => {
    expect(de('grupos_iguales', [8, 3])).toBe('Hay 3 cofres con 8 gemas cada uno. ¿Cuántas gemas hay en total?');
    expect(de('grupos_iguales', [8, 3], 'tema-piratas')).toBe(
      'Hay 3 bolsas con 8 monedas de oro cada una. ¿Cuántas monedas de oro hay en total?');
    expect(de('grupos_iguales', [1, 6], 'tema-vaqueros')).toBe('Hay 6 corrales con 1 caballo cada uno. ¿Cuántos caballos hay en total?');
    expect(de('grupos_iguales', [8, 3], 'tema-default', 1)).toBe(
      'Ana pone 8 manzanas en cada canasta y usa 3 canastas. ¿Cuántas manzanas hay en total?');
  });

  it('con 0 y con 1', () => {
    expect(de('grupos_iguales', [0, 3])).toBe('Hay 3 cofres vacíos. ¿Cuántas gemas hay en total?');
    expect(de('grupos_iguales', [0, 1], 'tema-default')).toBe('Hay 1 canasta vacía. ¿Cuántas manzanas hay en total?');
    expect(de('grupos_iguales', [3, 0], 'tema-default')).toBe(
      'En cada canasta caben 3 manzanas, pero no hay ninguna canasta. ¿Cuántas manzanas hay en total?');
    expect(de('grupos_iguales', [8, 1])).toBe('Hay 1 cofre con 8 gemas. ¿Cuántas gemas hay en total?');
  });

  it('un grupo más o menos, veces y longitudes', () => {
    expect(de('un_grupo_mas', [8, 5])).toBe(
      'Había 5 cofres con 8 gemas cada uno. La princesa Ana agregó otro cofre igual. ¿Cuántas gemas hay ahora?');
    expect(de('un_grupo_menos', [9, 5], 'tema-default')).toBe(
      'Había 5 canastas con 9 manzanas cada una. Ana quitó una canasta. ¿Cuántas manzanas quedan?');
    expect(de('veces_3', [4], 'tema-default')).toBe('Ana tiene 4 manzanas y Tomás tiene el triple. ¿Cuántas tiene Tomás?');
    expect(de('veces_longitud', [4, 3], 'tema-default')).toBe(
      'Ana une 3 pedazos de cinta de 4 cm cada uno. ¿Cuántos centímetros miden juntos?');
  });

  it('las formas que se cuentan en el dibujo no dicen los números', () => {
    for (const tema of Object.keys(VOCABULARIO_POR_TEMA)) {
      for (const s of ['grupos_mirar', 'grupos_plantear', 'suma_a_producto']) expect(de(s, [], tema)).not.toMatch(/\d/);
    }
  });

  it('con el signo oculto, la historia termina con el resultado', () => {
    const oculto = producto(6, 7, {
      modos: { ...sumaBanco.modos, mostrar_signo: false }, presentacion: null,
      segmentos: [num(6), hueco('operador'), num(7), sim('='), num(42)],
      huecos: [{ id: 'operador', tipo: 'opcion', opciones: [
        { id: 'suma', texto: '+' }, { id: 'resta', texto: '−' }, { id: 'por', texto: '×' }] }],
    });
    expect(textoEnunciado(oculto, 'tema-default')).toBe('Hay 7 canastas con 6 manzanas cada una. En total hay 42.');
    expect(instruccion(oculto)).toBe('Arrastra el signo que va en el espacio.');
  });

  it('la voz lee × como "por" y los rótulos de los huecos', () => {
    expect(textoParaLeer({ ...producto(6, 7), enunciado: null })).toBe('Arrastra el número que falta. 6 por 7 es igual a ¿cuánto?');
    expect(textoParaLeer({ ...planteo, enunciado: null })).toBe(
      'Arrastra cuántos hay en cada grupo, cuántos grupos son y el total. '
      + '¿cuántos en cada grupo? por ¿cuántos grupos? es igual a ¿cuántos en total?');
    expect(textoParaLeer({ ...longitud, enunciado: null })).toContain('4 centímetros por 3 es igual a ¿cuántos centímetros?');
    expect(textoParaLeer({ ...paridad, enunciado: null })).toContain('26 es ¿par o impar?');
  });

  it('un grupo más no dice "forma 10"', () => {
    const p = producto(8, 6, {
      segmentos: [num(8), sim('×'), num(6), sim('='), num(8), sim('×'), num(5), sim('+'), hueco('paso'), sim('='), hueco('resultado')],
      huecos: [banco('paso', 8, 1, 6), banco('resultado', 48, 40, 41)], presentacion: null,
    });
    expect(instruccion(p)).toBe('Usa el producto que ya está. Arrastra los números que faltan.');
  });
});
