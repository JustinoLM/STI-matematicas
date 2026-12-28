/**
 * Pistas en pantalla (fase 8d): orden y niveles apagados, aviso de la pista 3, costo, retomar, voz,
 * errores de red y doble toque.
 */
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { AxiosError, type AxiosResponse } from 'axios';
import { act, fireEvent, render, screen, waitFor, within } from '@testing-library/react';
import { ProblemaNucleo, type EnviarRespuesta } from '@/components/nucleo/ProblemaNucleo';
import type { PedirPista, RecargarTurno } from '@/hooks/usePistas';
import type { Problema, ProblemaTurno, ResultadoRespuesta } from '@/types/nucleo';
import { leerPista } from '@/utils/nucleo/lectura';
import { siguienteNivel } from '@/utils/nucleo/pistas';
import { ordenar, sumaBanco, sumaTeclado } from './fixtures';

const TODAS = { '1': true, '2': true, '3': true };
const pistaBien = () => vi.fn<Parameters<PedirPista>, ReturnType<PedirPista>>()
  .mockImplementation(async (_s, _p, nivel) => ({ nivel, texto: `Texto ${nivel}: 3 + 4.`, puntos_gastados: 0 }));

function errorApi(status: number | null, detail = '') {
  return new AxiosError('x', undefined, undefined, undefined,
    status === null ? undefined : { status, data: { detail } } as AxiosResponse);
}

interface Extra { problema?: Problema; enviar?: EnviarRespuesta; recargar?: RecargarTurno }
type TurnoCompleto = ProblemaTurno & { problema: Problema; problema_sesion_id: number };

function montar(turno: Partial<ProblemaTurno>, pedir: PedirPista, { problema = sumaTeclado, enviar = vi.fn(), recargar = vi.fn() }: Extra = {}) {
  const completo: TurnoCompleto = {
    sesion_completada: false, orden: 0, intentos_restantes: 3, pistas_habilitadas: TODAS, ...turno,
    problema, problema_sesion_id: 9,
  };
  return render(<ProblemaNucleo sesionId={5} icono="🍎" turno={completo} enviar={enviar} pedirPista={pedir}
    recargarTurno={recargar} onTerminado={vi.fn()} />);
}

/** Cada toque llega un segundo después del anterior */
let ahora = 0;
const tocar = async (id: string) => { ahora += 1000; await act(async () => { fireEvent.click(screen.getByTestId(id)); }); };

function vozEspanol() {
  const speak = vi.fn(); const cancel = vi.fn();
  vi.stubGlobal('speechSynthesis', {
    getVoices: () => [{ lang: 'es-MX', name: 'es' }], speak, cancel, addEventListener: vi.fn(), removeEventListener: vi.fn(),
  });
  vi.stubGlobal('SpeechSynthesisUtterance', class { text: string; voice = null; lang = ''; rate = 1; constructor(t: string) { this.text = t; } });
  return { speak, cancel };
}

beforeEach(() => { vi.spyOn(Date, 'now').mockImplementation(() => ahora); });
afterEach(() => { vi.unstubAllGlobals(); vi.restoreAllMocks(); });

describe('botón y niveles', () => {
  it('cada toque muestra la siguiente, las vistas se releen y al final lo dice', async () => {
    const pedir = pistaBien();
    montar({}, pedir);
    expect(screen.getByTestId('boton-pista')).toHaveTextContent('Pista');
    await tocar('boton-pista');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 1');
    await tocar('boton-pista');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 2');
    await tocar('boton-pista');
    await tocar('aviso-si');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 3');
    expect(pedir.mock.calls.map(c => c[2])).toEqual([1, 2, 3]);

    // Releer no llama a la API
    await tocar('ver-pista-1');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 1');
    expect(screen.getByTestId('ver-pista-1')).toHaveAttribute('aria-pressed', 'true');
    const boton = screen.getByTestId('boton-pista');
    expect(boton).toHaveTextContent('No hay más pistas');
    expect(boton).toHaveAttribute('aria-disabled', 'true');
    await tocar('boton-pista');
    expect(pedir).toHaveBeenCalledTimes(3);
    // Nada quedó tapado: el problema, el teclado y "Comprobar" siguen ahí
    expect(screen.getByTestId('expresion')).toBeInTheDocument();
    expect(screen.getByTestId('teclado')).toBeInTheDocument();
    expect(screen.getByTestId('comprobar')).toBeInTheDocument();
  });

  it('salta los niveles apagados', async () => {
    const pedir = pistaBien();
    montar({ pistas_habilitadas: { '1': false, '2': true, '3': false } }, pedir);
    await tocar('boton-pista');
    expect(pedir.mock.calls.map(c => c[2])).toEqual([2]);
    expect(screen.getByTestId('boton-pista')).toHaveTextContent('No hay más pistas');
    expect(siguienteNivel({ '1': true, '2': false, '3': true }, [{ nivel: 1, texto: 'a' }])).toBe(3);
    expect(siguienteNivel(null, [])).toBeNull();
  });

  it('sin pistas habilitadas, o en el diagnóstico, no hay botón', () => {
    const apagadas = { '1': false, '2': false, '3': false };
    const { unmount } = montar({ pistas_habilitadas: apagadas }, pistaBien());
    expect(screen.queryByTestId('boton-pista')).toBeNull();
    expect(screen.queryByTestId('franja-pistas')).toBeNull();
    unmount();
    montar({ diagnostico: true, pistas_habilitadas: TODAS }, pistaBien());
    expect(screen.queryByTestId('boton-pista')).toBeNull();
  });

  it('también al ordenar tarjetas', async () => {
    montar({}, pistaBien(), { problema: ordenar });
    await tocar('boton-pista');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 1');
  });

  it('al retomar siguen las vistas y el botón pide la que falta', async () => {
    const pedir = pistaBien();
    montar({ pistas_vistas: [{ nivel: 1, texto: 'Primera.' }, { nivel: 2, texto: 'Segunda.' }] }, pedir);
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Segunda.');
    await tocar('ver-pista-1');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Primera.');
    expect(pedir).not.toHaveBeenCalled();
    await tocar('boton-pista');
    expect(screen.getByTestId('aviso-pista')).toBeInTheDocument();
  });

  it('después de un intento incorrecto la pista sigue y se puede pedir otra', async () => {
    const fallo: ResultadoRespuesta = {
      correcto: false, huecos: { resultado: false }, intentos_restantes: 2, problema_terminado: false, solucion: null,
      experiencia_ganada: 0, evento_dominio: null, sesion_completada: false,
    };
    montar({}, pistaBien(), { enviar: vi.fn().mockResolvedValue(fallo) });
    await tocar('boton-pista');
    fireEvent.click(screen.getByRole('button', { name: '3' }));
    await tocar('comprobar');
    expect(screen.getByTestId('mensaje')).toHaveTextContent('Casi');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 1');
    await tocar('boton-pista');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 2');
  });
});

describe('aviso de la pista 3', () => {
  const solo3 = { pistas_habilitadas: { '1': false, '2': false, '3': true } };

  it('avisa antes de pedirla y se puede decir que no', async () => {
    const pedir = pistaBien();
    montar(solo3, pedir);
    await tocar('boton-pista');
    const aviso = screen.getByTestId('aviso-pista');
    expect(aviso).toHaveTextContent('este problema no cuenta para dominar la lección');
    expect(aviso).not.toHaveTextContent('Cuesta');
    expect(aviso).toHaveFocus();
    expect(pedir).not.toHaveBeenCalled();
    await tocar('aviso-no');
    expect(screen.queryByTestId('aviso-pista')).toBeNull();
    expect(pedir).not.toHaveBeenCalled();
    expect(screen.getByTestId('boton-pista')).toHaveFocus();
    await tocar('boton-pista');
    await tocar('aviso-si');
    expect(pedir).toHaveBeenCalledWith(5, 9, 3);
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 3');
  });

  it('dice el costo, y si no alcanza el saldo explica y deja seguir', async () => {
    const pedir = vi.fn().mockRejectedValue(errorApi(402, 'Necesitas 5 puntos para esta pista.'));
    montar({ ...solo3, costo_pista_3: 5 }, pedir);
    await tocar('boton-pista');
    expect(screen.getByTestId('aviso-pista')).toHaveTextContent('Cuesta 5 puntos.');
    await tocar('aviso-si');
    expect(screen.getByTestId('error-pista')).toHaveTextContent('Necesitas 5 puntos para esta pista.');
    expect(screen.queryByTestId('aviso-pista')).toBeNull();
    fireEvent.click(screen.getByRole('button', { name: '7' }));
    expect(screen.getByTestId('comprobar')).toBeEnabled();
  });
});

describe('errores y doble toque', () => {
  it('dos toques seguidos piden una sola vez, y mientras tanto no se comprueba', async () => {
    let resolver: (v: { nivel: number; texto: string; puntos_gastados: number }) => void = () => {};
    const pedir = vi.fn(() => new Promise<{ nivel: number; texto: string; puntos_gastados: number }>(r => { resolver = r; }));
    montar({}, pedir);
    fireEvent.click(screen.getByRole('button', { name: '7' }));
    act(() => {
      screen.getByTestId('boton-pista').click();
      screen.getByTestId('boton-pista').click();
    });
    fireEvent.click(screen.getByTestId('boton-pista'));
    expect(pedir).toHaveBeenCalledTimes(1);
    expect(screen.getByTestId('comprobar')).toBeDisabled();
    await act(async () => { resolver({ nivel: 1, texto: 'Uno.', puntos_gastados: 0 }); });
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Uno.');
    expect(screen.queryByTestId('ver-pista-2')).toBeNull();
    expect(screen.getByTestId('comprobar')).toBeEnabled();
  });

  it('un doble toque con la red rápida tampoco gasta dos pistas', async () => {
    const pedir = pistaBien();
    montar({}, pedir);
    await tocar('boton-pista');
    ahora += 200;
    await act(async () => { fireEvent.click(screen.getByTestId('boton-pista')); });
    expect(pedir).toHaveBeenCalledTimes(1);
    await tocar('boton-pista');
    expect(pedir).toHaveBeenCalledTimes(2);
  });

  it('sin conexión lo dice, conserva las vistas y el mismo nivel se puede volver a pedir', async () => {
    const pedir = pistaBien();
    montar({}, pedir);
    await tocar('boton-pista');
    pedir.mockRejectedValueOnce(errorApi(null));
    await tocar('boton-pista');
    expect(screen.getByTestId('error-pista')).toHaveTextContent('Revisa tu conexión');
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 1');
    await tocar('boton-pista');
    expect(screen.queryByTestId('error-pista')).toBeNull();
    expect(pedir.mock.calls.map(c => c[2])).toEqual([1, 2, 2]);
  });

  it('si el profesor cambió las pistas mientras tanto, se pone al día', async () => {
    const pedir = pistaBien();
    pedir.mockRejectedValueOnce(errorApi(403, 'Tu profesor deshabilitó la pista de nivel 1.'));
    const recargar = vi.fn().mockResolvedValue({
      sesion_completada: false, problema_sesion_id: 9, pistas_habilitadas: { '1': false, '2': true, '3': true }, pistas_vistas: [],
    });
    montar({}, pedir, { recargar });
    await tocar('boton-pista');
    expect(screen.getByTestId('error-pista')).toHaveTextContent('Tu profesor deshabilitó');
    await tocar('boton-pista');
    expect(pedir.mock.calls.map(c => c[2])).toEqual([1, 2]);
    expect(screen.getByTestId('texto-pista')).toHaveTextContent('Texto 2');
  });
});

describe('voz y accesibilidad', () => {
  it('cada pista se escucha, y pedir otra calla la anterior', async () => {
    const { speak, cancel } = vozEspanol();
    montar({}, pistaBien());
    await tocar('boton-pista');
    await waitFor(() => expect(screen.getByTestId('voz-pista')).toBeInTheDocument());
    await tocar('voz-pista');
    expect(speak.mock.calls[0][0].text).toBe('Texto 1: 3 más 4.');
    // Un solo audio: se corta el anterior antes de empezar otro
    cancel.mockClear();
    await tocar('boton-voz');
    expect(cancel).toHaveBeenCalledTimes(1);
    expect(cancel.mock.invocationCallOrder[0]).toBeLessThan(speak.mock.invocationCallOrder[1]);
    cancel.mockClear();
    await tocar('boton-pista');
    expect(cancel).toHaveBeenCalled();
    expect(speak).toHaveBeenCalledTimes(2);            // la nueva no empieza sola
  });

  it('la franja es una región viva que ya existe antes de la primera pista', async () => {
    montar({}, pistaBien());
    const franja = screen.getByTestId('franja-pistas');
    expect(franja).toHaveAttribute('aria-live', 'polite');
    await tocar('boton-pista');
    expect(within(franja).getByTestId('texto-pista')).toBeInTheDocument();
  });

  it('un problema sin pistas en la respuesta (sumaBanco de antes) no rompe la pantalla', () => {
    montar({ pistas_habilitadas: null }, pistaBien(), { problema: sumaBanco });
    expect(screen.queryByTestId('boton-pista')).toBeNull();
  });

  it.each([
    ['7 × _ = 42', '7 por ¿cuánto? es igual a 42'],
    ['Unidades: 2 − 8 no alcanza.', 'Unidades: 2 menos 8 no alcanza.'],
    ['Son 6 grupos con 5 en cada uno: 5 + 5 + 5 + …', 'Son 6 grupos con 5 en cada uno: 5 más 5 más 5, y así'],
    ['Cuenta de 5 en 5, 6 veces: 5, 10, 15…', 'Cuenta de 5 en 5, 6 veces: 5, 10, 15, y así.'],
    ['Cuenta desde 7: 8, 9… ¿cuántos números contaste?', 'Cuenta desde 7: 8, 9, ¿cuántos números contaste?'],
    ['A los dos lados del = van los mismos números.', 'A los dos lados del signo igual van los mismos números.'],
    ['Si son iguales, usa =.', 'Si son iguales, usa el signo igual.'],
    ['Mira los dos lados del signo =. Deben', 'Mira los dos lados del signo igual. Deben'],
    ['«50» se escribe con la cifra 5 delante.', '50 se escribe con la cifra 5 delante.'],
    ['El pedazo de 4 cm se repite.', 'El pedazo de 4 centímetros se repite.'],
    ['Ahora sigue con 7 − 9 (tampoco alcanza: pide otra vez).', 'Ahora sigue con 7 menos 9, tampoco alcanza: pide otra vez.'],
  ])('la voz lee «%s»', (texto, leido) => {
    expect(leerPista(texto)).toBe(leido);
  });
});
