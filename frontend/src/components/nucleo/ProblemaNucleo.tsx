/**
 * Un problema del núcleo: enunciado con voz, íconos, expresión con huecos (o tarjetas para
 * ordenar), banco para arrastrar o teclado, y el botón de comprobar.
 *
 * Durante el problema no hay efectos, sonidos ni animaciones: un intento incorrecto solo marca
 * en naranja el hueco y dice cuántos intentos quedan. La celebración y la solución van en la
 * pantalla entre problemas (la muestra la página al recibir onTerminado).
 *
 * Pistas (fase 8d): el botón va junto a "Comprobar" y el texto en una franja de la página, sin tapar
 * nada. No aparecen en el diagnóstico.
 *
 * El componente se monta de nuevo en cada problema (key = problema_sesion_id).
 */

import { useCallback, useMemo, useRef, useState } from 'react';
import {
  DndContext,
  DragOverlay,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  type DragEndEvent,
  type DragStartEvent,
} from '@dnd-kit/core';
import { Check } from 'lucide-react';
import { getErrorMessage } from '@/services/api';
import { nucleoService } from '@/services/nucleoService';
import type { Lugar, Problema, ProblemaTurno, Respuestas, ResultadoRespuesta, EnvioRespuesta } from '@/types/nucleo';
import { usePistas, type PedirPista, type RecargarTurno } from '@/hooks/usePistas';
import { useVoz } from '@/hooks/useVoz';
import { cn } from '@/lib/utils';
import { RegistroEventos } from '@/utils/nucleo/eventos';
import { tocarPrestamo, type Prestamos } from '@/utils/nucleo/columnas';
import { claseTextoFicha } from '@/utils/nucleo/expresion';
import { instruccion, leerPista, textoParaLeer } from '@/utils/nucleo/lectura';
import { textoEnunciado, vocabularioDelTema } from '@/utils/nucleo/plantillas';
import {
  armarRespuestas,
  borrarDigito,
  camposDeHueco,
  claveCampo,
  colocarFicha,
  escribirDigito,
  fichasDeHueco,
  problemaCompleto,
  seArrastra,
  type Campo,
} from '@/utils/nucleo/respuestas';
import { Arreglo } from './Arreglo';
import { BancoRespuestas, CLASES_FICHA, type DatosFicha } from './BancoRespuestas';
import { Bloques } from './Bloques';
import { Cinta } from './Cinta';
import { Enunciado } from './Enunciado';
import { Expresion } from './Expresion';
import { Grupos } from './Grupos';
import { Iconos } from './Iconos';
import { BotonPista, FranjaPistas } from './Pistas';
import { Semirrecta } from './Semirrecta';
import { tarjetasDesdeNumeros, type Tarjeta } from '@/utils/nucleo/ordenar';
import { OrdenarTarjetas } from './OrdenarTarjetas';
import { TecladoNumerico } from './TecladoNumerico';
import { Tira } from './Tira';

export type EnviarRespuesta = (sesionId: number, problemaSesionId: number, envio: EnvioRespuesta) => Promise<ResultadoRespuesta>;

interface ProblemaNucleoProps {
  sesionId: number;
  turno: ProblemaTurno & { problema: Problema; problema_sesion_id: number };
  icono: string;
  /** Tema narrativo del estudiante: personajes y objeto del enunciado */
  tema?: string | null;
  onTerminado: (resultado: ResultadoRespuesta, problema: Problema) => void;
  /** Inyectables para las pruebas */
  enviar?: EnviarRespuesta;
  pedirPista?: PedirPista;
  recargarTurno?: RecargarTurno;
  reloj?: () => number;
}

export function ProblemaNucleo({
  sesionId, turno, icono, tema, onTerminado, enviar = nucleoService.responder, pedirPista = nucleoService.pista,
  recargarTurno = nucleoService.siguiente, reloj,
}: ProblemaNucleoProps) {
  const problema = turno.problema;
  const registro = useRef<RegistroEventos>();
  if (!registro.current) registro.current = new RegistroEventos(reloj);
  const voz = useVoz();
  const pistas = usePistas({ sesionId, turno, pedir: pedirPista, recargar: recargarTurno });
  const botonPista = useRef<HTMLButtonElement>(null);

  const huecos = useMemo(() => (problema.forma === 'expresion' ? problema.huecos : []), [problema]);
  const huecosArrastre = useMemo(() => huecos.filter(seArrastra), [huecos]);
  const campos = useMemo(() => huecos.filter(h => !seArrastra(h)).flatMap(camposDeHueco), [huecos]);

  const [respuestas, setRespuestas] = useState<Respuestas>({});
  const [tarjetas, setTarjetas] = useState<Tarjeta[]>(
    problema.forma === 'ordenar' ? tarjetasDesdeNumeros(problema.numeros) : [],
  );
  const [campoActivo, setCampoActivo] = useState<Campo | null>(campos[0] ?? null);
  const [huecoBanco, setHuecoBanco] = useState<string | null>(huecosArrastre[0]?.id ?? null);
  const [arrastrando, setArrastrando] = useState<DatosFicha | null>(null);
  const [marcas, setMarcas] = useState<Set<string>>(new Set());
  const [intentosRestantes, setIntentosRestantes] = useState(turno.intentos_restantes ?? 3);
  const [mensaje, setMensaje] = useState<string | null>(null);
  const [enviando, setEnviando] = useState(false);
  const [llevadas, setLlevadas] = useState<Partial<Record<Lugar, boolean>>>({});
  const [prestamos, setPrestamos] = useState<Prestamos>({});

  const sensores = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 4 } }),
    useSensor(KeyboardSensor),
  );

  const quitarMarca = (huecoId: string) =>
    setMarcas(m => {
      if (!m.has(huecoId)) return m;
      const n = new Set(m);
      n.delete(huecoId);
      return n;
    });

  // ── Arrastrar ────────────────────────────────────────────────────────────
  const alEmpezar = ({ active }: DragStartEvent) => setArrastrando((active.data.current as DatosFicha) ?? null);

  const alSoltar = ({ active, over }: DragEndEvent) => {
    setArrastrando(null);
    const ficha = active.data.current as DatosFicha | undefined;
    const destino = over?.data.current as { huecoId?: string } | undefined;
    if (!ficha || !destino?.huecoId || destino.huecoId !== ficha.huecoId) return;
    const { respuestas: nuevas, eventos } = colocarFicha(respuestas, ficha.huecoId, ficha.valor);
    registro.current!.registrarVarios(eventos);
    setRespuestas(nuevas);
    quitarMarca(ficha.huecoId);
    setMensaje(null);
    const siguiente = huecosArrastre.find(h => h.id !== ficha.huecoId && nuevas[h.id] === undefined);
    if (siguiente) setHuecoBanco(siguiente.id);
  };

  // ── Teclado ──────────────────────────────────────────────────────────────
  const alDigito = useCallback((d: string) => {
    if (!campoActivo) return;
    setRespuestas(r => escribirDigito(r, campoActivo, d));
    quitarMarca(campoActivo.huecoId);
  }, [campoActivo]);

  const alBorrar = useCallback(() => {
    if (!campoActivo) return;
    setRespuestas(r => borrarDigito(r, campoActivo));
  }, [campoActivo]);

  // ── Ordenar ──────────────────────────────────────────────────────────────
  const alOrdenar = (nuevas: Tarjeta[]) => {
    setTarjetas(nuevas);
    setMarcas(new Set());
    registro.current!.registrar({ tipo: 'orden_cambiado', valor: { orden: nuevas.map(t => t.valor) } });
  };

  // ── Columnas: anotar una llevada (no se califica, solo queda en los eventos) ──
  const alLlevar = (lugar: Lugar) => {
    const anotada = !llevadas[lugar];
    registro.current!.registrar({ tipo: 'llevada', valor: { columna: lugar, valor: anotada ? 1 : null } });
    setLlevadas({ ...llevadas, [lugar]: anotada });
  };

  // ── Columnas: pedir prestado tocando una cifra de arriba (tampoco se califica) ──
  const alPrestar = (lugar: Lugar) => {
    const pres = problema.forma === 'expresion' ? problema.presentacion : null;
    if (pres?.tipo !== 'columnas') return;
    const toque = tocarPrestamo(pres.numeros[0], pres.columnas, prestamos, lugar);
    if (!toque) {
      setMensaje(lugar === 'D' && pres.columnas.includes('C')
        ? 'El 0 no tiene nada que prestar. Toca primero las centenas.' : 'El 0 no tiene nada que prestar.');
      return;
    }
    setMensaje(null);
    registro.current!.registrarVarios(toque.cambios.map(valor => ({ tipo: 'prestamo', valor })));
    setPrestamos(toque.prestamos);
  };

  // ── Voz ──────────────────────────────────────────────────────────────────
  const escuchar = () => {
    registro.current!.usarVoz();
    voz.hablar(textoParaLeer(problema, tema));
  };

  // Un solo audio: `hablar` corta el anterior, y pedir otra pista calla lo que esté sonando
  const escucharPista = (texto: string) => {
    registro.current!.usarVoz();
    voz.hablar(leerPista(texto));
  };
  const alPedirPista = () => {
    voz.callar();
    pistas.pedirSiguiente();
  };
  const alCerrarAviso = (accion: () => void) => {
    voz.callar();
    botonPista.current?.focus({ preventScroll: true });     // los botones del aviso desaparecen
    accion();
  };

  // ── Comprobar ────────────────────────────────────────────────────────────
  const orden = tarjetas.map(t => t.valor);
  const completo = problemaCompleto(problema, respuestas, orden);

  const comprobar = async () => {
    if (!completo || enviando || pistas.pidiendo) return;
    setEnviando(true);
    setMensaje(null);
    voz.callar();
    const datos = registro.current!.cerrarIntento();
    try {
      const resultado = await enviar(sesionId, turno.problema_sesion_id, {
        respuestas: armarRespuestas(problema, respuestas, orden),
        ...datos,
      });
      if (resultado.problema_terminado) {
        onTerminado(resultado, problema);
        return;
      }
      registro.current!.empezarIntento();
      setIntentosRestantes(resultado.intentos_restantes);
      setMarcas(new Set(Object.entries(resultado.huecos).filter(([, ok]) => !ok).map(([id]) => id)));
      setMensaje(
        resultado.intentos_restantes === 1
          ? 'Casi. Cambia lo que está en naranja. Te queda 1 intento.'
          : `Casi. Cambia lo que está en naranja. Te quedan ${resultado.intentos_restantes} intentos.`,
      );
    } catch (e) {
      registro.current!.reabrir(datos);
      setMensaje(getErrorMessage(e));
    } finally {
      setEnviando(false);
    }
  };

  const huecoDelBanco = huecosArrastre.find(h => h.id === huecoBanco);
  const presentacion = problema.forma === 'expresion' ? problema.presentacion : null;
  // En columnas no van íconos: C, D y U ya muestran el valor de cada cifra, y no caben con "Comprobar"
  const iconos = problema.modos.mostrar_iconos && presentacion?.tipo !== 'columnas' ? problema.iconos ?? [] : [];
  // Problemas altos: el enunciado se achica en horizontal para que todo quepa
  const compacto = !!presentacion || huecos.length > 1 || iconos.some(n => n >= 100);
  const valorEnBanco = huecoBanco ? respuestas[huecoBanco] : undefined;

  // Vertical o pantalla angosta: una columna. Horizontal desde md (tablet acostada y computadora):
  // dos columnas, a la izquierda el problema y a la derecha el banco o el teclado y "Comprobar",
  // así todo cabe sin desplazarse y el arrastre es corto, de derecha a izquierda.
  const contenido = (
    <div
      data-testid="problema"
      className="flex flex-col items-center gap-3 md:landscape:grid md:landscape:grid-cols-2 md:landscape:items-center md:landscape:gap-8"
    >
      <div className={`order-1 flex w-full flex-col items-center gap-3 ${compacto ? 'md:landscape:gap-2' : 'md:landscape:gap-5'}`} data-testid="columna-problema">
        <Enunciado texto={instruccion(problema)} historia={textoEnunciado(problema, tema)}
          vozDisponible={voz.disponible} onEscuchar={escuchar} compacto={compacto} />

        {/* Contar: los íconos (o los bloques, con 3 cifras) son el problema y se dibujan siempre; si no, son apoyo opcional */}
        {presentacion?.tipo === 'conteo' ? (
          <Iconos cantidades={presentacion.cantidades} icono={icono} />
        ) : presentacion?.tipo === 'bloques' ? (
          <Bloques cantidad={presentacion.cantidades[0]} partes={presentacion.partes} />
        ) : presentacion?.tipo === 'cinta' ? (
          <Cinta presentacion={presentacion} />
        ) : presentacion?.tipo === 'grupos' ? (
          <Grupos presentacion={presentacion} icono={icono} vocabulario={vocabularioDelTema(tema)} />
        ) : presentacion?.tipo === 'arreglo' ? (
          <Arreglo presentacion={presentacion} />
        ) : presentacion?.tipo === 'tira' ? (
          <Tira presentacion={presentacion} />
        ) : iconos.length > 0 && (
          <Iconos cantidades={iconos} icono={icono} />
        )}

        {problema.forma === 'expresion' ? (
          <Expresion
            problema={problema}
            respuestas={respuestas}
            marcas={marcas}
            campoActivo={campoActivo ? claveCampo(campoActivo) : null}
            huecoBancoActivo={huecoBanco}
            onElegirCampo={setCampoActivo}
            onElegirHuecoBanco={setHuecoBanco}
            huecoArrastrando={arrastrando?.huecoId ?? null}
            llevadas={llevadas}
            onLlevada={alLlevar}
            prestamos={prestamos}
            onPrestamo={alPrestar}
          />
        ) : (
          <OrdenarTarjetas tarjetas={tarjetas} ascendente={problema.ascendente} onCambio={alOrdenar}
            marcado={marcas.size > 0} deshabilitado={enviando} />
        )}
      </div>

      {/* Pistas. Vertical: entre el problema y el banco, cerca del botón. Horizontal: de lado a lado, arriba,
          porque debajo quedarían fuera de la pantalla en los problemas altos. */}
      {pistas.disponible && (
        <FranjaPistas pistas={pistas} vozDisponible={voz.disponible} onEscuchar={escucharPista}
          onAceptar={() => alCerrarAviso(pistas.aceptarAviso)} onRechazar={() => alCerrarAviso(pistas.rechazarAviso)} />
      )}

      {/* La semirrecta necesita ancho: en vertical va entre la expresión y el banco; en horizontal,
          debajo de las dos columnas, de lado a lado. */}
      {presentacion?.tipo === 'semirrecta' && (
        <div className="order-2 flex w-full justify-center md:landscape:order-3 md:landscape:col-span-2">
          <Semirrecta presentacion={presentacion} saltarin={vocabularioDelTema(tema).saltarin} />
        </div>
      )}

      <div
        className="order-3 flex w-full flex-col items-center gap-3 md:landscape:order-2 md:landscape:gap-4 md:landscape:rounded-3xl md:landscape:bg-slate-50 md:landscape:p-4"
        data-testid="columna-respuesta"
      >
        {huecoDelBanco && (
          <BancoRespuestas
            huecoId={huecoDelBanco.id}
            fichas={fichasDeHueco(huecoDelBanco)}
            valorEnHueco={typeof valorEnBanco === 'string' ? valorEnBanco : undefined}
            deshabilitado={enviando}
            enFila={presentacion?.tipo === 'semirrecta'}
          />
        )}

        {campos.length > 0 && <TecladoNumerico onDigito={alDigito} onBorrar={alBorrar} deshabilitado={enviando}
          compacto={pistas.vistas.length > 0 || pistas.avisando} />}

        {/* Vertical (fase 7b): el mensaje y "Comprobar" van en una barra pegada al borde de abajo, así el
            botón se ve siempre sin desplazarse y el mensaje aparece encima sin moverlo.
            Horizontal: alto fijo para dos líneas, para que el botón tampoco se mueva; y también pegada abajo,
            por si con la franja de pistas el problema no cabe entero. */}
        <div className="sticky bottom-0 z-10 -mx-2 flex w-[calc(100%+1rem)] flex-col items-center gap-1 rounded-t-3xl bg-white/95 px-2 pb-2 pt-1 md:landscape:mx-0 md:landscape:w-full md:landscape:gap-0 md:landscape:bg-slate-50 md:landscape:p-0"
          data-testid="barra-comprobar">
        <div className="flex items-center justify-center md:landscape:min-h-[3.5rem]" aria-live="polite">
          {mensaje && <p className="text-center text-2xl font-semibold text-orange-700" data-testid="mensaje">{mensaje}</p>}
        </div>

        <div className="flex w-full items-stretch justify-center gap-3 sm:gap-8 md:landscape:gap-6">
        {pistas.disponible && (
          <BotonPista pistas={pistas} onPedir={alPedirPista} deshabilitado={enviando} refBoton={botonPista} />
        )}
        <button
          type="button"
          onClick={comprobar}
          disabled={!completo || enviando || pistas.pidiendo}
          data-testid="comprobar"
          className="flex min-h-[4.5rem] flex-1 items-center justify-center gap-3 rounded-3xl bg-green-600 px-2 text-xl sm:max-w-xs sm:px-8 sm:text-3xl font-bold text-white shadow-lg disabled:bg-slate-300 disabled:text-slate-500"
        >
          <Check className="hidden h-9 w-9 sm:block" />
          Comprobar
        </button>
        </div>
        </div>
      </div>
      <p className="sr-only">Intentos que quedan: {intentosRestantes}</p>
    </div>
  );

  if (problema.forma === 'ordenar') return contenido;
  return (
    <DndContext sensors={sensores} onDragStart={alEmpezar} onDragEnd={alSoltar} onDragCancel={() => setArrastrando(null)}
      autoScroll={false}>
      {contenido}
      <DragOverlay dropAnimation={null}>
        {arrastrando ? <span className={cn(CLASES_FICHA, claseTextoFicha(arrastrando.texto))}>{arrastrando.texto}</span> : null}
      </DragOverlay>
    </DndContext>
  );
}
