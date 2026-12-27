/**
 * Fase 8b (2.º): préstamos en las columnas, gráfica de cinta, cantidades con unidad en el banco,
 * bloques sin juntar, patrones, saltos con 3 cifras, y sus enunciados y voz.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { act, fireEvent, render, screen } from '@testing-library/react';
import { Bloques } from '@/components/nucleo/Bloques';
import { Cinta } from '@/components/nucleo/Cinta';
import { EntreProblemas } from '@/components/nucleo/EntreProblemas';
import { ProblemaNucleo, type EnviarRespuesta } from '@/components/nucleo/ProblemaNucleo';
import type { Lugar, PresentacionSemirrecta, Problema, ProblemaExpresion, ResultadoRespuesta, Segmento } from '@/types/nucleo';
import { geometriaBloques, partesDeLaSolucion } from '@/utils/nucleo/bloques';
import { ANCHO_CINTA, geometriaCinta, MIN_PEDAZO } from '@/utils/nucleo/cinta';
import { prestamosDeLaResta, tocarPrestamo, valoresConPrestamos } from '@/utils/nucleo/columnas';
import { instruccion, textoParaLeer } from '@/utils/nucleo/lectura';
import { textoEnunciado } from '@/utils/nucleo/plantillas';
import { fichasDeHueco, respuestasDesdeSolucion } from '@/utils/nucleo/respuestas';
import { geometriaSemirrecta } from '@/utils/nucleo/semirrecta';
import { sumaBanco } from './fixtures';

const CDU: Lugar[] = ['C', 'D', 'U'];
const num = (valor: number | string): Segmento => ({ tipo: 'numero', valor: String(valor) });
const sim = (simbolo: string): Segmento => ({ tipo: 'simbolo', simbolo });
const txt = (texto: string): Segmento => ({ tipo: 'texto', texto });
const hueco = (hueco_id: string): Segmento => ({ tipo: 'hueco', hueco_id });
const SIGNOS = { id: 'operador', tipo: 'opcion' as const, opciones: [{ id: 'suma', texto: '+' }, { id: 'resta', texto: '−' }] };

const resta = (a: number, b: number, opciones: string[]): ProblemaExpresion => ({
  ...sumaBanco, leccion_id: 'g2-u04-l03', iconos: null,
  segmentos: [num(a), sim('−'), num(b), sim('='), hueco('resultado')],
  huecos: [{ id: 'resultado', tipo: 'numero', banco: opciones.map(valor => ({ valor })) }],
  presentacion: { tipo: 'columnas', numeros: [a, b], signo: '−', columnas: CDU, llevadas: [], prestamos: ['C', 'D'] },
});
const conCero = resta(305, 128, ['177', '187', '227']);
const conCinta: ProblemaExpresion = {
  ...sumaBanco, leccion_id: 'g2-u04-l04', iconos: null,
  segmentos: [txt('?'), sim('='), hueco('resultado')],
  huecos: [{ id: 'resultado', tipo: 'numero', banco: [{ valor: '5' }, { valor: '23' }, { valor: '6' }] }],
  presentacion: { tipo: 'cinta', total: 14, partes: [9, null] },
};
const longitud: ProblemaExpresion = {
  ...sumaBanco, leccion_id: 'g2-u06-l02', iconos: null,
  segmentos: [num(10), txt('cm'), num(5), txt('mm'), sim('+'), num(3), txt('cm'), num(1), txt('mm'), sim('='), hueco('resultado')],
  huecos: [{ id: 'resultado', tipo: 'cantidad', unidades: ['cm', 'mm'],
    banco: [{ valor: ['13', '6'] }, { valor: ['7', '4'] }, { valor: ['11', '8'] }] }],
  enunciado: { situacion: 'longitud_unir', variante: 0, cantidades: [10, 5, 3, 1], medidas: ['10 cm 5 mm', '3 cm 1 mm'] },
};
const patron: ProblemaExpresion = {
  ...sumaBanco, leccion_id: 'g2-u09-l02', iconos: null,
  segmentos: [num(5), txt(','), num(9), txt(','), num(13), txt('.'), txt('Cada vez'), hueco('operador'), hueco('paso')],
  huecos: [SIGNOS, { id: 'paso', tipo: 'numero', banco: [{ valor: '4' }, { valor: '5' }, { valor: '8' }] }],
  enunciado: { situacion: 'patron_cuanto', variante: 0, cantidades: [] },
};
const reagrupar: ProblemaExpresion = {
  ...sumaBanco, leccion_id: 'g2-u01-l03', iconos: null,
  segmentos: [num(2), txt('decenas y'), num(16), txt('unidades'), sim('='), hueco('resultado')],
  huecos: [{ id: 'resultado', tipo: 'numero', banco: [{ valor: '36' }, { valor: '216' }, { valor: '26' }] }],
  enunciado: { situacion: 'reagrupar', variante: 0, cantidades: [0, 2, 16] },
  presentacion: { tipo: 'bloques', cantidades: [36], partes: [0, 2, 16] },
};

const resultado = (extra: Partial<ResultadoRespuesta> = {}): ResultadoRespuesta => ({
  correcto: true, huecos: {}, intentos_restantes: 0, problema_terminado: true, solucion: null,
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
const comprobar = () => act(async () => { fireEvent.click(screen.getByTestId('comprobar')); });
const solucion = (problema: Problema, s: Record<string, unknown>) =>
  render(<EntreProblemas problema={problema} onSiguiente={vi.fn()} resultado={resultado({ correcto: false, solucion: s })} />);

const rectOriginal = Element.prototype.getBoundingClientRect;
beforeEach(() => {
  Element.prototype.getBoundingClientRect = function (this: Element) {
    const id = this.getAttribute?.('data-testid') ?? '';
    const r = id.startsWith('hueco-') ? { x: 0, y: 0, width: 1000, height: 1000 } : { x: 10, y: 10, width: 50, height: 50 };
    return { ...r, top: r.y, left: r.x, right: r.x + r.width, bottom: r.y + r.height, toJSON() { return r; } } as DOMRect;
  };
});
afterEach(() => { Element.prototype.getBoundingClientRect = rectOriginal; });

describe('préstamos: cálculo', () => {
  it('la columna que presta queda con 1 menos y la de su derecha con 10 más', () => {
    expect(valoresConPrestamos(52, ['D', 'U'], {})).toEqual([5, 2]);
    expect(valoresConPrestamos(52, ['D', 'U'], { D: true })).toEqual([4, 12]);
    expect(valoresConPrestamos(462, CDU, { C: true, D: true })).toEqual([3, 15, 12]);
  });

  it('el 0 no presta hasta que las centenas le prestan; deshacer la centena deshace los dos', () => {
    expect(tocarPrestamo(305, CDU, {}, 'D')).toBeNull();
    const uno = tocarPrestamo(305, CDU, {}, 'C')!;
    expect(uno.cambios).toEqual([{ columna: 'C', valor: 2 }]);
    expect(valoresConPrestamos(305, CDU, uno.prestamos)).toEqual([2, 10, 5]);
    const dos = tocarPrestamo(305, CDU, uno.prestamos, 'D')!;
    expect(dos.cambios).toEqual([{ columna: 'D', valor: 9 }]);
    expect(valoresConPrestamos(305, CDU, dos.prestamos)).toEqual([2, 9, 15]);
    const nada = tocarPrestamo(305, CDU, dos.prestamos, 'C')!;
    expect(nada).toEqual({ prestamos: {}, cambios: [{ columna: 'C', valor: null }, { columna: 'D', valor: null }] });
    // En 462 la decena podía prestar sola: se queda
    expect(tocarPrestamo(462, CDU, { C: true, D: true }, 'C')!.prestamos).toEqual({ D: true });
    expect(tocarPrestamo(462, CDU, {}, 'U')).toBeNull();
  });

  it('los de la solución dan la resta correcta, columna por columna, en todas las de 3 cifras', () => {
    expect(prestamosDeLaResta([305, 128], CDU)).toEqual({ C: true, D: true });
    expect(prestamosDeLaResta([435, 104], CDU)).toEqual({});
    for (let a = 100; a < 1000; a += 7) {
      for (let b = 1; b <= a; b += 11) {
        const v = valoresConPrestamos(a, CDU, prestamosDeLaResta([a, b], CDU));
        const c = v.map((x, i) => x - (Math.floor(b / 10 ** (2 - i)) % 10));
        if (c.some(x => x < 0 || x > 9) || c[0] * 100 + c[1] * 10 + c[2] !== a - b) throw new Error(`${a} − ${b}`);
      }
    }
  });
});

describe('préstamos: pantalla', () => {
  it('tocar la cifra la tacha, muestra los valores nuevos y queda en los eventos, no en la respuesta', async () => {
    const enviar = montar(resta(462, 179, ['283', '317', '393']));
    expect(screen.queryByTestId('prestar-U')).toBeNull();
    fireEvent.click(screen.getByTestId('prestar-D'));
    expect(screen.getByTestId('prestamo-D')).toHaveTextContent('5');
    expect(screen.getByTestId('prestamo-U')).toHaveTextContent('12');
    expect(screen.getByTestId('prestar-D')).toHaveAttribute('data-tachada', 'true');
    fireEvent.click(screen.getByTestId('prestar-D'));
    expect(screen.getByTestId('prestamo-D')).toHaveTextContent('');
    expect(screen.getByTestId('prestar-D')).toHaveAttribute('aria-pressed', 'false');
    await arrastrar('283');
    await comprobar();
    const envio = enviar.mock.calls[0][2];
    expect(envio.respuestas).toEqual({ resultado: '283' });
    expect(envio.eventos.filter(e => e.tipo === 'prestamo').map(e => e.valor)).toEqual([
      { columna: 'D', valor: 5 }, { columna: 'D', valor: null }]);
  });

  it('con 0 en medio dice qué hacer y luego se presta en dos pasos', () => {
    montar(conCero);
    fireEvent.click(screen.getByTestId('prestar-D'));
    expect(screen.getByTestId('mensaje')).toHaveTextContent('El 0 no tiene nada que prestar. Toca primero las centenas.');
    expect(screen.getByTestId('prestamo-D')).toHaveTextContent('');
    fireEvent.click(screen.getByTestId('prestar-C'));
    expect(screen.queryByTestId('mensaje')).toBeNull();
    expect(CDU.map(c => screen.getByTestId(`prestamo-${c}`).textContent)).toEqual(['2', '10', '']);
    fireEvent.click(screen.getByTestId('prestar-D'));
    expect(CDU.map(c => screen.getByTestId(`prestamo-${c}`).textContent)).toEqual(['2', '9', '15']);
  });

  it('se puede anotar aunque el problema no pida prestado', () => {
    montar(resta(435, 104, ['331', '321', '539']));
    expect(screen.getByTestId('prestar-C')).toBeEnabled();
    expect(screen.getByTestId('prestar-D')).toBeEnabled();
  });

  it('la solución muestra los préstamos correctos y no se puede tocar', () => {
    solucion(conCero, { resultado: '177' });
    expect(CDU.map(c => screen.getByTestId(`prestamo-${c}`).textContent)).toEqual(['2', '9', '15']);
    expect(screen.getByTestId('prestar-C')).toBeDisabled();
    expect(screen.getByTestId('hueco-resultado')).toHaveTextContent('177');
  });

  it('la instrucción explica la anotación', () => {
    expect(instruccion(conCero)).toBe('Empieza por las unidades. Si pides prestado, toca la cifra de arriba. Arrastra el resultado.');
  });
});

describe('gráfica de cinta', () => {
  it('los pedazos van a escala, llenan la barra y ninguno queda sin sitio para su número', () => {
    for (let total = 4; total <= 20; total++) {
      for (let a = 2; a <= total - 2; a++) {
        const [p, q] = geometriaCinta({ tipo: 'cinta', total: null, partes: [a, total - a] }).pedazos;
        expect(Math.min(p.ancho, q.ancho)).toBeGreaterThanOrEqual(MIN_PEDAZO);
        expect(q.x).toBeCloseTo(p.x + p.ancho);
        expect(q.x + q.ancho).toBeLessThanOrEqual(ANCHO_CINTA);
        if (a < total - a) expect(p.ancho).toBeLessThanOrEqual(q.ancho);
      }
    }
  });

  it('pone "?" en lo que falta, sea el total o una parte, y la solución lo escribe', () => {
    const { rerender } = render(<Cinta presentacion={{ tipo: 'cinta', total: null, partes: [9, 5] }} />);
    expect(screen.getByTestId('cinta-total')).toHaveTextContent('?');
    expect(screen.getByRole('img')).toHaveAccessibleName(/El total es signo de pregunta/);
    rerender(<Cinta presentacion={{ tipo: 'cinta', total: 14, partes: [null, 5] }} />);
    expect(screen.getByTestId('cinta-parte-1')).toHaveTextContent('?');
    rerender(<Cinta presentacion={{ tipo: 'cinta', total: 14, partes: [null, 5] }} completa />);
    expect(screen.getByTestId('cinta-parte-1')).toHaveTextContent('9');
  });

  it('se ve en el problema y completa en la solución; ni la instrucción ni la voz dicen la operación', () => {
    montar(conCinta);
    expect(screen.getByTestId('cinta-parte-2')).toHaveTextContent('?');
    expect(textoParaLeer(conCinta)).toBe(
      'Mira la cinta: ¿sumas o restas? Arrastra el número que falta. El número que falta es igual a ¿cuánto?');
    solucion(conCinta, { resultado: '5' });
    expect(screen.getAllByTestId('cinta-parte-2')[1]).toHaveTextContent('5');
  });

  it('elegir el signo y el resultado', () => {
    expect(instruccion({ ...conCinta, huecos: [SIGNOS, ...conCinta.huecos] })).toBe(
      'Mira la cinta: ¿sumas o restas? Arrastra el signo y el número.');
  });
});

describe('cantidades con unidad en el banco', () => {
  it('la ficha lleva la cantidad completa y se envían los números de cada unidad', async () => {
    const enviar = montar(longitud);
    expect(screen.getAllByTestId(/^ficha-/).map(f => f.textContent)).toEqual(['13 cm 6 mm', '7 cm 4 mm', '11 cm 8 mm']);
    expect(screen.queryByTestId('campo-resultado.cm')).toBeNull();
    expect(screen.getByTestId('comprobar')).toBeDisabled();
    await arrastrar('7 cm 4 mm');
    await arrastrar('13 cm 6 mm');
    expect(screen.getByTestId('hueco-resultado')).toHaveTextContent('13 cm 6 mm');
    await comprobar();
    expect(enviar.mock.calls[0][2].respuestas).toEqual({ resultado: { cm: '13', mm: '6' } });
  });

  it('sin banco (4.º en adelante) hay un campo por unidad y teclado', async () => {
    const teclado: ProblemaExpresion = { ...longitud, modos: { ...longitud.modos, respuesta: 'teclado' },
      huecos: [{ id: 'resultado', tipo: 'cantidad', unidades: ['cm', 'mm'] }] };
    const enviar = montar(teclado);
    expect(instruccion(teclado)).toBe('Escribe los centímetros y los milímetros.');
    fireEvent.click(screen.getByRole('button', { name: '1' }));
    fireEvent.click(screen.getByRole('button', { name: '3' }));
    expect(screen.getByTestId('comprobar')).toBeDisabled();
    fireEvent.click(screen.getByTestId('campo-resultado.mm'));
    fireEvent.click(screen.getByRole('button', { name: '6' }));
    await comprobar();
    expect(enviar.mock.calls[0][2].respuestas).toEqual({ resultado: { cm: '13', mm: '6' } });
  });

  it('la solución llena el hueco con la medida', () => {
    expect(respuestasDesdeSolucion(longitud, { resultado: { cm: '13', mm: '6' } })).toEqual({ resultado: '13 cm 6 mm' });
    solucion(longitud, { resultado: { cm: '13', mm: '6' } });
    expect(screen.getByTestId('hueco-resultado')).toHaveTextContent('13 cm 6 mm');
  });

  it('solo centímetros', () => {
    expect(fichasDeHueco({ id: 'x', tipo: 'cantidad', unidades: ['cm'], banco: [{ valor: ['38'] }] })).toEqual([
      { valor: '38 cm', texto: '38 cm' }]);
  });

  it('la voz dice las unidades completas, también en singular', () => {
    expect(textoParaLeer(longitud, 'tema-piratas')).toBe(
      'La capitana Coral une una cuerda de 10 centímetros 5 milímetros con otra de 3 centímetros 1 milímetro. '
      + '¿Cuánto miden juntas? Arrastra la medida que falta. '
      + '10 centímetros 5 milímetros más 3 centímetros 1 milímetro es igual a ¿cuántos centímetros y cuántos milímetros?');
  });
});

describe('bloques sin juntar', () => {
  it('dibuja las decenas y unidades tal como están, sin encimarse', () => {
    render(<Bloques cantidad={36} partes={[0, 2, 16]} />);
    expect(screen.getAllByTestId('barra')).toHaveLength(2);
    expect(screen.getAllByTestId('cubo')).toHaveLength(16);
    const g = geometriaBloques(819, 3, [6, 21, 9]);
    expect([g.placas, g.barras, g.cubos].map(x => x.length)).toEqual([6, 21, 9]);
    const xs = g.barras.map(b => b.x);
    expect(xs.every((x, i) => i === 0 || x - xs[i - 1] >= 14)).toBe(true);
    expect(xs[10] - xs[9]).toBeGreaterThan(xs[5] - xs[4]);        // el grupo de 10 se nota
    expect(Math.max(...g.cubos.map(c => c.x))).toBeLessThan(g.ancho);
  });

  it('la solución los muestra juntos, o todo en decenas si eso se pregunta', () => {
    expect(partesDeLaSolucion(reagrupar, 36)).toEqual([0, 3, 6]);
    const decenas = { ...reagrupar, segmentos: [...reagrupar.segmentos, txt('decenas')] };
    expect(partesDeLaSolucion(decenas, 140)).toEqual([0, 14, 0]);
    solucion(reagrupar, { resultado: '36' });
    expect(screen.getAllByTestId('barra')).toHaveLength(3);
    expect(screen.getAllByTestId('cubo')).toHaveLength(6);
  });
});

describe('semirrecta con saltos de 10 y de 100', () => {
  const pres = (extra: Partial<PresentacionSemirrecta>): PresentacionSemirrecta => ({
    tipo: 'semirrecta', desde: 0, hasta: 300, marcas_cada: 10, etiquetas_cada: 100, inicio: 110, salto: 10, saltos: 5,
    sentido: 'derecha', ...extra,
  });

  it('cada salto va de marca a marca y el conteo es 10, 20, 30…', () => {
    const g = geometriaSemirrecta(pres({}), { mostrarLlegada: true });
    expect(g.arcos.map(a => a.conteo)).toEqual(['10', '20', '30', '40', '50']);
    expect(g.llegada?.valor).toBe(160);
    const xs = g.marcas.map(m => m.x);
    expect(g.arcos.every(a => xs.some(x => Math.abs(x - a.x2) < 0.01))).toBe(true);
    // 110 no cabe junto al 100: baja una fila
    expect(g.numerosExtra.find(n => n.tipo === 'inicio')?.abajo).toBe(true);
  });

  it('saltos de 100, de 0 a 900', () => {
    const g = geometriaSemirrecta(pres({ hasta: 900, marcas_cada: 100, inicio: 700, salto: 100, saltos: 4, sentido: 'izquierda' }),
      { mostrarLlegada: true });
    expect(g.marcas).toHaveLength(10);
    expect([g.llegada?.valor, g.numerosExtra.length]).toEqual([300, 0]);
  });
});

describe('enunciados de la fase 8b', () => {
  const con = (situacion: string, cantidades: number[], variante = 0, extra: Partial<ProblemaExpresion> = {}) =>
    ({ ...sumaBanco, ...extra, enunciado: { situacion, variante, cantidades, medidas: extra.enunciado?.medidas } }) as ProblemaExpresion;

  it('historias al revés de la operación, con género y número', () => {
    expect(textoEnunciado(con('cinta_habia', [9, 5]), 'tema-piratas')).toBe(
      'La capitana Coral regaló 9 monedas de oro y le quedan 5. ¿Cuántas tenía antes?');
    expect(textoEnunciado(con('cinta_antes', [14, 5], 1), 'tema-vaqueros')).toBe(
      'En el rancho había algunos caballos. Trajeron 5 más y ahora hay 14. ¿Cuántos había antes?');
  });

  it('reagrupar y cuántas decenas', () => {
    expect(textoEnunciado(reagrupar, 'tema-piratas')).toBe(
      'La capitana Coral tiene 2 bolsas de 10 monedas de oro y 16 sueltas. ¿Cuántas monedas de oro tiene?');
    expect(textoEnunciado(con('cuantas_decenas', [1, 0, 0]), 'tema-default')).toBe(
      'Ana pasa 1 cajón de 100 manzanas a canastas de 10. ¿Cuántas canastas hay ahora?');
  });

  it('las longitudes contraen "de el" y concuerdan con lo que se mide', () => {
    const medidas = { enunciado: { situacion: '', variante: 0, cantidades: [], medidas: ['10 cm 5 mm', '2 cm'] } };
    expect(textoEnunciado(con('longitud_comparar', [10, 5, 2], 0, medidas), 'tema-caballeros')).toBe(
      'La cadena del caballero Andrés mide 10 cm 5 mm y la de la escudera Rosa mide 2 cm. '
      + '¿Cuánto más mide la del caballero Andrés?');
  });

  it('con el signo oculto la historia termina con la medida completa', () => {
    const p: ProblemaExpresion = { ...longitud, modos: { ...longitud.modos, mostrar_signo: false },
      segmentos: [...longitud.segmentos.slice(0, 4), hueco('operador'), ...longitud.segmentos.slice(5, 10),
        num(13), txt('cm'), num(6), txt('mm')], huecos: [SIGNOS] };
    expect(textoEnunciado(p, 'tema-default')).toBe(
      'Ana une una cinta de 10 cm 5 mm con otra de 3 cm 1 mm. Juntas miden 13 cm 6 mm.');
  });

  it('el patrón no dice cuánto cambia', () => {
    expect(textoParaLeer(patron, 'tema-default')).toBe(
      'Ana escribió esta secuencia. ¿Cuánto cambia cada vez? Mira cuánto cambia de un número al siguiente. '
      + 'Arrastra el signo y el número. 5 , 9 , 13 . Cada vez ¿qué signo? ¿cuánto?');
  });
});
