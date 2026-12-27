/**
 * Fase 8a (2.º): forma en columnas con llevadas, bloques de base diez, semirrecta con marcas de 10 y
 * de 100, plantillas de enunciado hasta 999, voz y puntos para la tienda.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen, within } from '@testing-library/react';
import { Bloques } from '@/components/nucleo/Bloques';
import { EntreProblemas } from '@/components/nucleo/EntreProblemas';
import { Iconos } from '@/components/nucleo/Iconos';
import { ProblemaNucleo, type EnviarRespuesta } from '@/components/nucleo/ProblemaNucleo';
import { ResumenSesion } from '@/components/nucleo/ResumenSesion';
import type { Lugar, PresentacionSemirrectaPuntos, Problema, ProblemaExpresion, ResultadoRespuesta, Segmento } from '@/types/nucleo';
import { CUBO, geometriaBloques, PLACA } from '@/utils/nucleo/bloques';
import { cifrasEnColumnas, llevadasDeLaSuma } from '@/utils/nucleo/columnas';
import { instruccion, textoParaLeer } from '@/utils/nucleo/lectura';
import { textoEnunciado, VOCABULARIO_POR_TEMA } from '@/utils/nucleo/plantillas';
import { geometriaPuntos } from '@/utils/nucleo/semirrecta';
import { sumaBanco } from './fixtures';

const CDU: Lugar[] = ['C', 'D', 'U'];
const num = (valor: number | string): Segmento => ({ tipo: 'numero', valor: String(valor) });
const sim = (simbolo: string): Segmento => ({ tipo: 'simbolo', simbolo });
const hueco = (hueco_id: string): Segmento => ({ tipo: 'hueco', hueco_id });

/** 47 + 38 en columnas, con el banco de errores de llevar */
const enColumnas: ProblemaExpresion = {
  ...sumaBanco, leccion_id: 'g2-u02-l01', iconos: null,
  segmentos: [num(47), sim('+'), num(38), sim('='), hueco('resultado')],
  huecos: [{ id: 'resultado', tipo: 'numero', banco: [{ valor: '75' }, { valor: '85' }, { valor: '715' }] }],
  presentacion: { tipo: 'columnas', numeros: [47, 38], signo: '+', columnas: CDU, llevadas: ['C', 'D'] },
};
/** 45 − 23 en columnas, 1.º: D y U, sin recuadros */
const restaPrimero: ProblemaExpresion = {
  ...enColumnas, leccion_id: 'g1-u07-l02',
  segmentos: [num(45), sim('−'), num(23), sim('='), hueco('resultado')],
  huecos: [{ id: 'resultado', tipo: 'numero', banco: [{ valor: '22' }, { valor: '68' }, { valor: '715' }] }],
  presentacion: { tipo: 'columnas', numeros: [45, 23], signo: '−', columnas: ['D', 'U'], llevadas: [] },
};
const contarBloques: ProblemaExpresion = {
  ...sumaBanco, leccion_id: 'g2-u01-l02', iconos: null,
  segmentos: [{ tipo: 'texto', texto: 'Hay' }, hueco('resultado')],
  huecos: [{ id: 'resultado', tipo: 'numero', banco: [{ valor: '305' }, { valor: '35' }, { valor: '3005' }] }],
  enunciado: { situacion: 'bloques', variante: 0, cantidades: [] },
  presentacion: { tipo: 'bloques', cantidades: [305] },
};
/** 29 + (8 + 2) = 29 + _ = _ */
const asociativa: ProblemaExpresion = {
  ...sumaBanco, leccion_id: 'g2-u02-l02', iconos: null,
  segmentos: [num(29), sim('+'), sim('('), num(8), sim('+'), num(2), sim(')'), sim('='), num(29), sim('+'),
    hueco('paso'), sim('='), hueco('resultado')],
  huecos: [{ id: 'paso', tipo: 'numero', banco: [{ valor: '10' }, { valor: '8' }, { valor: '6' }] },
    { id: 'resultado', tipo: 'numero', banco: [{ valor: '39' }, { valor: '37' }, { valor: '31' }] }],
};

const resultado = (extra: Partial<ResultadoRespuesta> = {}): ResultadoRespuesta => ({
  correcto: true, huecos: {}, intentos_restantes: 0, problema_terminado: true, solucion: { resultado: '85' },
  experiencia_ganada: 3, saldo_ganado: 3, evento_dominio: null, sesion_completada: false, ...extra,
});

function montar(problema: Problema) {
  const enviar = vi.fn<Parameters<EnviarRespuesta>, ReturnType<EnviarRespuesta>>().mockResolvedValue(resultado());
  let ahora = 0;
  render(
    <ProblemaNucleo sesionId={5} icono="🪙" tema="tema-piratas" enviar={enviar} onTerminado={vi.fn()}
      reloj={() => (ahora += 100)}
      turno={{ sesion_completada: false, problema_sesion_id: 9, orden: 0, problema, intentos_restantes: 3 }} />,
  );
  return enviar;
}

async function arrastrar(valor: string) {
  const ficha = screen.getByTestId(`ficha-${valor}`);
  ficha.focus();
  await act(async () => { fireEvent.keyDown(ficha, { code: 'Space', key: ' ' }); });
  await act(async () => { fireEvent.keyDown(ficha, { code: 'Space', key: ' ' }); });
}

const rectOriginal = Element.prototype.getBoundingClientRect;
beforeEach(() => {
  Element.prototype.getBoundingClientRect = function (this: Element) {
    const id = this.getAttribute?.('data-testid') ?? '';
    const r = id.startsWith('hueco-') ? { x: 0, y: 0, width: 1000, height: 1000 } : { x: 10, y: 10, width: 50, height: 50 };
    return { ...r, top: r.y, left: r.x, right: r.x + r.width, bottom: r.y + r.height, toJSON() { return r; } } as DOMRect;
  };
});
afterEach(() => { Element.prototype.getBoundingClientRect = rectOriginal; });

describe('forma en columnas', () => {
  it('alinea las cifras a la derecha y calcula las llevadas de la solución', () => {
    expect(cifrasEnColumnas(8, 3)).toEqual(['', '', '8']);
    expect(cifrasEnColumnas('305', 3)).toEqual(['3', '0', '5']);
    expect(cifrasEnColumnas('8517', 3)).toBeNull();
    expect(llevadasDeLaSuma([47, 38], CDU)).toEqual({ D: true });
    expect(llevadasDeLaSuma([48, 75], CDU)).toEqual({ D: true, C: true });
    expect(llevadasDeLaSuma([382, 246], CDU)).toEqual({ C: true });
    expect(llevadasDeLaSuma([23, 45], CDU)).toEqual({});
  });

  it('muestra encabezados, sumandos con el signo a la izquierda del último y un solo hueco', () => {
    montar(enColumnas);
    const cols = screen.getByTestId('columnas');
    expect(CDU.map(c => within(cols).getByTestId(`encabezado-${c}`).textContent)).toEqual(CDU);
    expect(screen.getByTestId('sumando-0')).toHaveTextContent('47');
    expect(screen.getByTestId('sumando-0')).not.toHaveTextContent('+');
    expect(screen.getByTestId('sumando-1')).toHaveTextContent('+38');
    expect(within(cols).getAllByTestId(/^hueco-/)).toHaveLength(1);
    expect(screen.queryByTestId('llevada-U')).toBeNull();
  });

  it('las opciones son números completos, y las llevadas van en los eventos pero no en la respuesta', async () => {
    const enviar = montar(enColumnas);
    const caja = screen.getByTestId('llevada-D');
    expect(caja).toHaveTextContent('');
    fireEvent.click(caja);
    expect(caja).toHaveTextContent('1');
    expect(caja).toHaveAttribute('aria-pressed', 'true');
    fireEvent.click(screen.getByTestId('llevada-C'));
    fireEvent.click(screen.getByTestId('llevada-C'));
    expect(screen.getByTestId('llevada-C')).toHaveTextContent('');
    await arrastrar('85');
    expect(screen.getByTestId('hueco-resultado')).toHaveTextContent('85');
    await act(async () => { fireEvent.click(screen.getByTestId('comprobar')); });
    const envio = enviar.mock.calls[0][2];
    expect(envio.respuestas).toEqual({ resultado: '85' });
    expect(envio.eventos.filter(e => e.tipo === 'llevada').map(e => e.valor)).toEqual([
      { columna: 'D', valor: 1 }, { columna: 'C', valor: 1 }, { columna: 'C', valor: null },
    ]);
  });

  it('las llevadas son opcionales: se puede comprobar sin tocarlas', async () => {
    const enviar = montar(enColumnas);
    await arrastrar('75');
    await act(async () => { fireEvent.click(screen.getByTestId('comprobar')); });
    expect(enviar.mock.calls[0][2].eventos.some(e => e.tipo === 'llevada')).toBe(false);
  });

  it('en 1.º van D y U sin recuadros; una opción de 3 cifras cabe entera', async () => {
    montar(restaPrimero);
    expect(screen.queryByTestId('encabezado-C')).toBeNull();
    expect(screen.queryByTestId('llevada-D')).toBeNull();
    expect(screen.getByTestId('sumando-1')).toHaveTextContent('−23');
    await arrastrar('715');
    expect(screen.getByTestId('hueco-resultado')).toHaveTextContent('715');
  });

  it('en columnas no se dibujan íconos, aunque la lección los tenga', () => {
    montar({ ...enColumnas, iconos: [47, 38] });
    expect(screen.queryByTestId('iconos')).toBeNull();
    expect(screen.getByTestId('columnas')).toBeInTheDocument();
  });

  it('la solución muestra las llevadas correctas, sin poder tocarlas', () => {
    render(<EntreProblemas problema={enColumnas} onSiguiente={vi.fn()} resultado={resultado({ correcto: false })} />);
    expect(screen.getByTestId('hueco-resultado')).toHaveTextContent('85');
    expect(screen.getByTestId('llevada-D')).toHaveTextContent('1');
    expect(screen.getByTestId('llevada-D')).toBeDisabled();
    expect(screen.getByTestId('llevada-C')).toHaveTextContent('');
  });

  it('la voz lee la operación de forma natural', () => {
    expect(textoParaLeer(enColumnas)).toBe(
      'Empieza por las unidades. Si llevas 1, toca el recuadro de arriba. Arrastra el resultado. 47 más 38 es igual a ¿cuánto?');
    expect(textoParaLeer(restaPrimero)).toBe(
      'Empieza por las unidades. Arrastra el resultado. 45 menos 23 es igual a ¿cuánto?');
  });
});

describe('bloques de base diez', () => {
  it('dibuja una placa por centena, una barra por decena y un cubo por unidad', () => {
    render(<Bloques cantidad={352} />);
    expect(screen.getAllByTestId('placa')).toHaveLength(3);
    expect(screen.getAllByTestId('barra')).toHaveLength(5);
    expect(screen.getAllByTestId('cubo')).toHaveLength(2);
    expect(screen.getByRole('img')).toHaveAccessibleName('3 placas de 100, 5 barras de 10 y 2 cubos');
  });

  it('está a escala y nada se encima ni se sale, de 1 a 999', () => {
    expect(PLACA).toBe(10 * CUBO);
    for (let n = 1; n < 1000; n++) {
      const g = geometriaBloques(n);
      expect(g.placas.length * 100 + g.barras.length * 10 + g.cubos.length).toBe(n);
      const cajas = [...g.placas.map(p => ({ ...p, w: PLACA, h: PLACA })), ...g.barras.map(p => ({ ...p, w: CUBO, h: PLACA })),
        ...g.cubos.map(p => ({ ...p, w: CUBO, h: CUBO }))];
      const fuera = cajas.some(c => c.x < 0 || c.y < 0 || c.x + c.w > g.ancho || c.y + c.h > g.alto);
      const encima = cajas.some((a, i) => cajas.slice(i + 1).some(b =>
        a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h));
      if (fuera || encima) throw new Error(`Bloques mal colocados con ${n}`);
    }
  });

  it('contar bloques: se ven en el problema y en la solución', () => {
    montar(contarBloques);
    expect(screen.getAllByTestId('placa')).toHaveLength(3);
    expect(instruccion(contarBloques)).toBe('Cuenta las placas de 100, las barras de 10 y los cubos. Arrastra el número.');
  });

  it('desde 100, los íconos del tema se cambian por bloques en todas las cantidades', () => {
    render(<Iconos cantidades={[234, 59]} icono="🪙" />);
    expect(screen.getAllByTestId('bloques')).toHaveLength(2);
    expect(screen.queryByText('🪙')).toBeNull();
  });
});

describe('semirrecta con 3 cifras', () => {
  const pres = (marcas_cada: number, etiquetas_cada: number, desde: number, hasta: number, valor: number) => ({
    tipo: 'semirrecta', ejercicio: 'leer', desde, hasta, marcas_cada, etiquetas_cada, ocultas: [],
    flechas: [{ valor }],
  }) as unknown as PresentacionSemirrectaPuntos;

  it('marcas de 10 en 10 con números cada 100: solo las de 50 y 100 son largas', () => {
    const g = geometriaPuntos(pres(10, 100, 200, 500, 270));
    expect(g.marcas).toHaveLength(31);
    expect(g.marcas.filter(m => m.etiqueta).map(m => m.valor)).toEqual([200, 300, 400, 500]);
    expect(g.marcas.filter(m => m.larga).map(m => m.valor)).toEqual([200, 250, 300, 350, 400, 450, 500]);
    expect(g.flechas[0].x).toBe(g.marcas[7].x);
  });

  it('marcas de 1 en 1: largas las decenas, como en 1.º', () => {
    const g = geometriaPuntos(pres(1, 10, 180, 210, 187));
    expect(g.marcas.filter(m => m.larga).map(m => m.valor)).toEqual([180, 190, 200, 210]);
  });
});

describe('enunciados y voz de 2.º', () => {
  const con = (situacion: string, cantidades: number[], variante = 0) =>
    ({ ...sumaBanco, enunciado: { situacion, variante, cantidades } }) as ProblemaExpresion;

  it('concuerda el recipiente grande, el pequeño y los sueltos', () => {
    expect(textoEnunciado(con('componer_centenas', [1, 2, 1]), 'tema-piratas')).toBe(
      'La capitana Coral tiene 1 barril de 100 monedas de oro, 2 bolsas de 10 y 1 suelta. ¿Cuántas monedas de oro tiene?');
    expect(textoEnunciado(con('centenas_decenas_unidades', [305]), 'tema-vaqueros')).toBe(
      'La vaquera Rosa guarda 305 caballos en praderas de 100 y corrales de 10. '
      + '¿Cuántas praderas, cuántos corrales y cuántos sueltos hay?');
  });

  it('las partes en 0 no se nombran', () => {
    expect(textoEnunciado(con('componer_centenas', [3, 0, 5]), 'tema-default')).toBe(
      'Ana tiene 3 cajones de 100 manzanas y 5 sueltas. ¿Cuántas manzanas tiene?');
    expect(textoEnunciado(con('formar_partes', [300, 0, 5]), 'tema-caballeros')).toBe(
      'El caballero Andrés tiene 300 escudos en salas y 5 sueltos. ¿Cuántos escudos tiene en total?');
  });

  it('sumar 0, de los dos lados', () => {
    expect(textoEnunciado(con('sumar_cero', [0, 34]), 'tema-vaqueros')).toBe(
      'En el valle no había ningún caballo. La vaquera Rosa trajo 34. ¿Cuántos hay ahora?');
    expect(textoEnunciado(con('sumar_cero', [34, 0]), 'tema-piratas')).toBe(
      'En la bodega del barco había 34 monedas de oro. Hoy no trajeron ninguna más. ¿Cuántas hay ahora?');
  });

  it('cada tema tiene recipiente grande distinto del pequeño', () => {
    for (const v of Object.values(VOCABULARIO_POR_TEMA)) {
      expect(v.grupoGrande.singular).not.toBe(v.grupo.singular);
      expect(v.lugarGrande).toMatch(/^(el|la) /);
    }
  });

  it('los paréntesis se leen con palabras y van pegados a sus números', () => {
    expect(textoParaLeer(asociativa)).toBe(
      'Suma primero lo que está entre paréntesis. Arrastra los números que faltan. '
      + '29 más, entre paréntesis, 8 más 2, es igual a 29 más ¿cuánto? es igual a ¿cuánto?');
  });
});

describe('puntos para la tienda', () => {
  it('se muestran al terminar el problema, también si no acertó', () => {
    const { rerender } = render(<EntreProblemas problema={enColumnas} onSiguiente={vi.fn()} resultado={resultado()} />);
    expect(screen.getByTestId('puntos-tienda')).toHaveTextContent('+3 puntos para la tienda');
    rerender(<EntreProblemas problema={enColumnas} onSiguiente={vi.fn()}
      resultado={resultado({ correcto: false, saldo_ganado: 1 })} />);
    expect(screen.getByTestId('puntos-tienda')).toHaveTextContent('+1 punto para la tienda');
    rerender(<EntreProblemas problema={enColumnas} onSiguiente={vi.fn()} resultado={resultado({ saldo_ganado: undefined })} />);
    expect(screen.queryByTestId('puntos-tienda')).toBeNull();
  });

  it('el resumen de la sesión los suma', () => {
    render(<ResumenSesion resultados={[
      { correcto: true, experiencia: 3, saldo: 3 }, { correcto: false, experiencia: 1, saldo: 1 }, { correcto: true, experiencia: 53, saldo: 3 },
    ]} onInicio={vi.fn()} onOtra={vi.fn()} />);
    expect(screen.getByTestId('puntos-tienda')).toHaveTextContent('+7 puntos para la tienda');
  });
});
