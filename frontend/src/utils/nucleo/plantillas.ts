/**
 * Enunciados con plantilla y tema narrativo (1.º y 2.º, sin LLM; docs/DISENO_MODULAR.md,
 * sección 3 → Funciones de IA).
 *
 * El backend elige la situación (unir, agregar, quitar, comparar…) y la variante, y manda las
 * cantidades del problema (las mismas de los íconos, nunca la respuesta). Aquí se arma el texto
 * con el vocabulario del tema activo: personajes, el objeto que se cuenta (el mismo de los íconos)
 * y un lugar. Así cambiar de tema no exige generar otro problema.
 *
 * En 2.º (fase 8a) las cantidades llegan a 999: van en lugares grandes (la bodega, la pradera) y se
 * guardan de 100 en 100 en el recipiente grande del tema y de 10 en 10 en el pequeño. En la fase 8b se
 * agregan las historias de la cinta (algunas al revés de la operación), las longitudes y los patrones, y en
 * la 8c los grupos iguales de la multiplicación (en cada grupo × grupos).
 *
 * Estilo: el de los libros Panamáticas de 1.º (oraciones cortas, una pregunta al final), con
 * textos propios.
 */

import type { Problema } from '@/types/nucleo';
import { esSemirrectaDePuntos } from './semirrecta';

export interface VocabularioTema {
  /** Con artículo: "la capitana Coral". Sin artículo para nombres solos: "Ana". */
  personajes: [string, string];
  objeto: { singular: string; plural: string; femenino: boolean };
  /** Con artículo: "el cofre" */
  lugar: string;
  /** Quien salta en la semirrecta */
  saltarin: string;
  /** Donde se guardan de 10 en 10 (decenas, fase 5b) */
  grupo: { singular: string; plural: string; femenino: boolean };
  /** Donde se guardan de 100 en 100 (centenas, fase 8a) */
  grupoGrande: { singular: string; plural: string; femenino: boolean };
  /** Donde caben cientos: "la bodega" */
  lugarGrande: string;
  /** Algo que se mide, se corta y se une (longitudes, fase 8b) */
  largo: { singular: string; femenino: boolean };
}

export const VOCABULARIO_POR_TEMA: Record<string, VocabularioTema> = {
  'tema-default': {
    personajes: ['Ana', 'Tomás'],
    objeto: { singular: 'manzana', plural: 'manzanas', femenino: true },
    lugar: 'la canasta',
    saltarin: '🐰',
    grupo: { singular: 'canasta', plural: 'canastas', femenino: true },
    grupoGrande: { singular: 'cajón', plural: 'cajones', femenino: false },
    lugarGrande: 'la finca',
    largo: { singular: 'cinta', femenino: true },
  },
  'tema-piratas': {
    personajes: ['la capitana Coral', 'el pirata Tomás'],
    objeto: { singular: 'moneda de oro', plural: 'monedas de oro', femenino: true },
    lugar: 'el cofre',
    saltarin: '🦜',
    grupo: { singular: 'bolsa', plural: 'bolsas', femenino: true },
    grupoGrande: { singular: 'barril', plural: 'barriles', femenino: false },
    lugarGrande: 'la bodega del barco',
    largo: { singular: 'cuerda', femenino: true },
  },
  'tema-astronautas': {
    personajes: ['la astronauta Luna', 'el astronauta Leo'],
    objeto: { singular: 'estrella', plural: 'estrellas', femenino: true },
    lugar: 'la nave',
    saltarin: '🚀',
    grupo: { singular: 'caja', plural: 'cajas', femenino: true },
    grupoGrande: { singular: 'cápsula', plural: 'cápsulas', femenino: true },
    lugarGrande: 'la estación espacial',
    largo: { singular: 'cable', femenino: false },
  },
  'tema-magos': {
    personajes: ['la maga Sofía', 'el mago Iván'],
    objeto: { singular: 'esfera mágica', plural: 'esferas mágicas', femenino: true },
    lugar: 'la torre',
    saltarin: '🦉',
    grupo: { singular: 'caja', plural: 'cajas', femenino: true },
    grupoGrande: { singular: 'baúl', plural: 'baúles', femenino: false },
    lugarGrande: 'la academia',
    largo: { singular: 'listón', femenino: false },
  },
  'tema-caballeros': {
    personajes: ['el caballero Andrés', 'la escudera Rosa'],
    objeto: { singular: 'escudo', plural: 'escudos', femenino: false },
    lugar: 'el castillo',
    saltarin: '🐉',
    grupo: { singular: 'fila', plural: 'filas', femenino: true },
    grupoGrande: { singular: 'sala', plural: 'salas', femenino: true },
    lugarGrande: 'el reino',
    largo: { singular: 'cadena', femenino: true },
  },
  'tema-vaqueros': {
    personajes: ['la vaquera Rosa', 'el vaquero Ramón'],
    objeto: { singular: 'caballo', plural: 'caballos', femenino: false },
    lugar: 'el rancho',
    saltarin: '🤠',
    grupo: { singular: 'corral', plural: 'corrales', femenino: false },
    grupoGrande: { singular: 'pradera', plural: 'praderas', femenino: true },
    lugarGrande: 'el valle',
    largo: { singular: 'lazo', femenino: false },
  },
  'tema-princesas': {
    personajes: ['la princesa Ana', 'la princesa Mía'],
    objeto: { singular: 'gema', plural: 'gemas', femenino: true },
    lugar: 'el taller',
    saltarin: '👑',
    grupo: { singular: 'cofre', plural: 'cofres', femenino: false },
    grupoGrande: { singular: 'vitrina', plural: 'vitrinas', femenino: true },
    lugarGrande: 'el palacio',
    largo: { singular: 'cinta', femenino: true },
  },
};

export function vocabularioDelTema(temaId: string | null | undefined): VocabularioTema {
  return (temaId && VOCABULARIO_POR_TEMA[temaId]) || VOCABULARIO_POR_TEMA['tema-default'];
}

const mayuscula = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

/** "a" + persona, con la contracción: "al pirata Tomás", "a la capitana Coral", "a Ana" */
const a = (persona: string) => (persona.startsWith('el ') ? `al ${persona.slice(3)}` : `a ${persona}`);

function elegir<T>(opciones: T[], variante: number): T {
  return opciones[((variante % opciones.length) + opciones.length) % opciones.length];
}

type Armador = (n: number[], v: VocabularioTema, variante: number, p: Problema) => string;

function frases(v: VocabularioTema) {
  const [p1, p2] = v.personajes;
  const { singular, plural, femenino } = v.objeto;
  return {
    p1,
    p2,
    P1: mayuscula(p1),
    P2: mayuscula(p2),
    lugar: v.lugar,
    obj: (n: number) => `${n} ${n === 1 ? singular : plural}`,
    plural,
    singular,
    lugarGrande: v.lugarGrande,
    ningun: femenino ? 'ninguna' : 'ningún',
    ningunoMas: femenino ? 'ninguna más' : 'ninguno más',
    grande: (n: number) => `${n} ${n === 1 ? v.grupoGrande.singular : v.grupoGrande.plural}`,
    grandes: v.grupoGrande.plural,
    cuantosGrandes: v.grupoGrande.femenino ? '¿Cuántas' : '¿Cuántos',
    cuantos: femenino ? '¿Cuántas' : '¿Cuántos',
    algunos: femenino ? 'algunas' : 'algunos',
    los: femenino ? 'las' : 'los',
    juntos: femenino ? 'juntas' : 'juntos',
    pequenos: femenino ? 'pequeñas' : 'pequeños',
    sueltos: femenino ? 'sueltas' : 'sueltos',
    /** "1 suelta", "3 sueltas" */
    nSueltos: (n: number) => `${n} ${femenino ? (n === 1 ? 'suelta' : 'sueltas') : (n === 1 ? 'suelto' : 'sueltos')}`,
    ninguno: femenino ? 'ninguna suelta' : 'ninguno suelto',
    grupo: (n: number) => `${n} ${n === 1 ? v.grupo.singular : v.grupo.plural}`,
    grupos: v.grupo.plural,
    cuantosGrupos: v.grupo.femenino ? '¿Cuántas' : '¿Cuántos',
    cadaGrupo: v.grupo.femenino ? 'cada una' : 'cada uno',
    unGrupo: v.grupo.singular,
    losGrupos: v.grupo.femenino ? 'las' : 'los',
    todosLosGrupos: v.grupo.femenino ? 'todas' : 'todos',
    otroGrupo: `${v.grupo.femenino ? 'otra' : 'otro'} ${v.grupo.singular}`,
    unoDeLosGrupos: `${v.grupo.femenino ? 'una' : 'un'} ${v.grupo.singular}`,
    vacios: (n: number) => `${v.grupo.femenino ? 'vacía' : 'vacío'}${n === 1 ? '' : 's'}`,
    ningunGrupo: `${v.grupo.femenino ? 'ninguna' : 'ningún'} ${v.grupo.singular}`,
  };
}

const SITUACIONES: Record<string, Armador> = {
  unir: ([x, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `${f.P1} tiene ${f.obj(x)} y ${f.p2} tiene ${y}. ${f.cuantos} ${f.plural} tienen entre los dos?`,
      `En ${f.lugar} hay ${f.obj(x)} en un grupo y ${y} en otro. ${f.cuantos} hay en total?`,
    ], variante);
  },
  agregar: ([x, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `En ${f.lugar} había ${f.obj(x)}. ${f.P1} trajo ${y} más. ${f.cuantos} ${f.plural} hay ahora?`,
      `${f.P1} tenía ${f.obj(x)} y ${f.p2} le regaló ${y} más. ${f.cuantos} tiene ahora?`,
    ], variante);
  },
  quitar: ([x, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `En ${f.lugar} había ${f.obj(x)}. ${f.P1} se llevó ${y}. ${f.cuantos} quedan?`,
      `${f.P1} tenía ${f.obj(x)} y le dio ${y} ${a(f.p2)}. ${f.cuantos} le quedan?`,
    ], variante);
  },
  comparar: ([x, y], v) => {
    const f = frases(v);
    return `${f.P1} tiene ${f.obj(x)} y ${f.p2} tiene ${y}. ${f.cuantos} ${f.plural} más tiene ${f.p1}?`;
  },
  faltante_suma: ([x, total], v, variante) => {
    const f = frases(v);
    return elegir([
      `${f.P1} tiene ${f.obj(x)} y quiere tener ${total}. ${f.cuantos} le faltan?`,
      `Para tener ${f.obj(total)}, ${f.p1} ya juntó ${x}. ${f.cuantos} le faltan?`,
    ], variante);
  },
  faltante_resta: ([x, quedan], v, variante) => {
    const f = frases(v);
    return elegir([
      `${f.P1} tenía ${f.obj(x)} y regaló ${f.algunos}. Ahora tiene ${quedan}. ${f.cuantos} regaló?`,
      `En ${f.lugar} había ${f.obj(x)}. Se llevaron ${f.algunos} y quedaron ${quedan}. ${f.cuantos} se llevaron?`,
    ], variante);
  },
  tres: (n, v, variante, p) => {
    const f = frases(v);
    const acciones = (p.forma === 'expresion' && p.enunciado?.acciones) || [];
    const pasos = acciones.map((accion, i) => {
      const k = n[i + 1];
      const conector = i === 0 ? 'Luego' : 'Después';
      const opciones = accion === 'agregar'
        ? [`ganó ${k} más`, `${f.p2} le dio ${k} más`]
        : [`perdió ${k}`, `le dio ${k} ${a(f.p2)}`];
      return `${conector} ${elegir(opciones, variante + i)}.`;
    });
    return `${f.P1} tenía ${f.obj(n[0])}. ${pasos.join(' ')} ${f.cuantos} tiene ahora?`;
  },
  saltos: ([x, y], v, _variante, p) => {
    const f = frases(v);
    const pres = p.forma === 'expresion' && p.presentacion?.tipo === 'semirrecta' && !esSemirrectaDePuntos(p.presentacion)
      ? p.presentacion : null;
    const salto = pres?.salto ?? 1;
    const derecha = (pres?.sentido ?? 'derecha') === 'derecha';
    if (salto === 1) {
      const lado = derecha ? 'la derecha' : 'la izquierda';
      return `${f.P1} está en el ${x} y da ${y} ${y === 1 ? 'salto' : 'saltos'} hacia ${lado}. ¿A qué número llega?`;
    }
    const verbo = derecha ? 'avanza' : 'retrocede';
    return `${f.P1} está en el ${x} y ${verbo} ${y}, de ${salto} en ${salto}. ¿A qué número llega?`;
  },
  anotar_saltos: (_n, v) => {
    const f = frases(v);
    return `Mira los saltos ${de(f.p1)} en la semirrecta. ¿Qué operación muestran?`;
  },

  // ─── Numeración (fase 5b) ───
  contar: (_n, v, variante) => {
    const f = frases(v);
    return elegir([
      `${f.P1} buscó ${f.plural} en ${f.lugar}. ${f.cuantos} encontró?`,
      `Cuenta ${f.los} ${f.plural} ${de(f.lugar)}. ${f.cuantos} hay?`,
    ], variante);
  },
  nombre: (_n, v) => `${frases(v).P1} escribió un número con letras. ¿Qué número es?`,
  formar: ([x, y], v, variante) => {
    const f = frases(v);
    if (x >= 10 && x % 10 === 0 && y < 10) {
      return `${f.P1} tiene ${f.grupo(x / 10)} de 10 ${f.plural} y ${y === 0 ? f.ninguno : f.nSueltos(y)}. ${f.cuantos} tiene?`;
    }
    return elegir([
      `${f.P1} tiene ${f.obj(x)} en una mano y ${y} en la otra. ${f.cuantos} forman?`,
      `En ${f.lugar} hay ${f.obj(x)} de un lado y ${y} del otro. ${f.cuantos} forman ${f.juntos}?`,
    ], variante);
  },
  formar_faltante: (n, v, variante, p) => SITUACIONES.faltante_suma(n, v, variante, p),
  secuencia_progresiva: ([salto], v, _variante, p) => secuencia(v, salto, 'hacia adelante', p),
  secuencia_regresiva: ([salto], v, _variante, p) => secuencia(v, salto, 'hacia atrás', p),
  grupos_total: ([g], v) => {
    const f = frases(v);
    return `Hay ${f.grupo(g)} con 10 ${f.plural} ${f.cadaGrupo}. ${f.cuantos} ${f.plural} hay?`;
  },
  grupos_cuantos: ([total], v) => {
    const f = frases(v);
    return `${f.P1} guarda ${f.obj(total)} en ${f.grupos} de 10. ${f.cuantosGrupos} ${f.grupos} llena?`;
  },
  decenas_unidades: ([n], v) => {
    const f = frases(v);
    return `${f.P1} guarda ${f.obj(n)} en ${f.grupos} de 10. ${f.cuantosGrupos} ${f.grupos} llena y ${f.cuantos.toLowerCase().slice(1)} le sobran?`;
  },
  componer_decenas: ([d, u], v) => SITUACIONES.formar([d * 10, u], v, 0, {} as Problema),
  descomponer: ([n], v) => {
    const f = frases(v);
    return `${f.P1} quiere separar ${f.obj(n)} en decenas completas y ${f.sueltos}. ¿Cómo ${f.los} separa?`;
  },
  comparar_cantidades: ([x, y], v) => {
    const f = frases(v);
    return `${f.P1} tiene ${f.obj(x)} y ${f.p2} tiene ${y}. Compara los números: ¿quién tiene más?`;
  },
  semirrecta_leer: (_n, v) => `${frases(v).P1} se paró en la semirrecta. ¿En qué número está?`,
  semirrecta_ubicar: ([n], v) => `${frases(v).P1} busca el ${n} en la semirrecta. ¿Qué flecha lo señala?`,

  // ─── Números hasta 999 (2.º, fase 8a) ───
  bloques: (_n, v) => {
    const f = frases(v);
    return `${f.P1} contó sus ${f.plural} con bloques. ${f.cuantos} ${f.plural} tiene?`;
  },
  centenas_decenas_unidades: ([n], v) => {
    const f = frases(v);
    const sueltos = `${f.cuantos.toLowerCase().slice(1)} ${f.sueltos}`;
    return `${f.P1} guarda ${f.obj(n)} en ${f.grandes} de 100 y ${f.grupos} de 10. `
      + `${f.cuantosGrandes} ${f.grandes}, ${f.cuantosGrupos.toLowerCase().slice(1)} ${f.grupos} y ${sueltos} hay?`;
  },
  componer_centenas: ([c, d, u], v) => {
    const f = frases(v);
    const partes = [
      c > 0 && `${f.grande(c)} de 100 ${f.plural}`,
      d > 0 && `${f.grupo(d)} de 10${c > 0 ? '' : ` ${f.plural}`}`,
      u > 0 && f.nSueltos(u),
    ].filter(Boolean) as string[];
    return `${f.P1} tiene ${lista(partes)}. ${f.cuantos} ${f.plural} tiene?`;
  },
  formar_partes: ([c, d, u], v) => {
    const f = frases(v);
    const partes = [
      c > 0 && `${f.obj(c)} en ${f.grandes}`,
      d > 0 && `${d} en ${f.grupos}`,
      u > 0 && f.nSueltos(u),
    ].filter(Boolean) as string[];
    return `${f.P1} tiene ${lista(partes)}. ${f.cuantos} ${f.plural} tiene en total?`;
  },
  descomponer_centenas: ([n], v) => {
    const f = frases(v);
    return `${f.P1} separa ${f.obj(n)} en centenas completas, decenas completas y unidades. ¿Cómo ${f.los} separa?`;
  },
  equivalencia_cien_en_decenas: ([n], v) => {
    const f = frases(v);
    return `${f.P1} guarda ${f.obj(n)} en ${f.grupos} de 10. ${f.cuantosGrupos} ${f.grupos} llena?`;
  },
  equivalencia_diez_decenas: ([n], v) => {
    const f = frases(v);
    return `${f.P1} tiene ${f.grupo(n)} de 10 ${f.plural}. ${f.cuantos} ${f.plural} tiene?`;
  },
  equivalencia_centena_en_decenas: ([n], v) => {
    const f = frases(v);
    return `${f.P1} pasa ${n} centena de ${f.plural} a ${f.grupos} de 10. ${f.cuantosGrupos} ${f.grupos} llena?`;
  },
  equivalencia_centena_en_unidades: ([n], v) => {
    const f = frases(v);
    return `${f.P1} juntó ${n} centena de ${f.plural}. ${f.cuantos} ${f.plural} son?`;
  },

  // ─── Sumas de 2.º (fase 8a): cantidades grandes y características de la suma ───
  unir_muchos: ([x, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `En ${f.lugarGrande} hay ${f.obj(x)} de un lado y ${y} del otro. ${f.cuantos} hay en total?`,
      `${f.P1} juntó ${f.obj(x)} y ${f.p2} juntó ${y}. ${f.cuantos} juntaron en total?`,
    ], variante);
  },
  agregar_muchos: ([x, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `En ${f.lugarGrande} había ${f.obj(x)}. ${f.P1} trajo ${y} más. ${f.cuantos} ${f.plural} hay ahora?`,
      `${f.P1} tenía ${f.obj(x)} y consiguió ${y} más. ${f.cuantos} tiene ahora?`,
    ], variante);
  },
  unir_tres: ([x, y, z], v, variante) => {
    const f = frases(v);
    return elegir([
      `En ${f.lugarGrande} hay tres grupos de ${f.plural}: uno de ${x}, otro de ${y} y otro de ${z}. ${f.cuantos} hay en total?`,
      `${f.P1} juntó ${f.obj(x)} el lunes, ${y} el martes y ${z} el miércoles. ${f.cuantos} juntó en total?`,
    ], variante);
  },
  conmutativa: ([x, y], v) => {
    const f = frases(v);
    return `${f.P1} juntó ${f.obj(x)} y luego ${y}. ${f.P2} juntó primero ${y}. ${f.cuantos} más necesita para tener `
      + `lo mismo que ${f.p1}?`;
  },
  sumar_cero: ([x, y], v) => {
    const f = frases(v);
    return x === 0
      ? `En ${f.lugarGrande} no había ${f.ningun} ${f.singular}. ${f.P1} trajo ${y}. ${f.cuantos} hay ahora?`
      : `En ${f.lugarGrande} había ${f.obj(x)}. Hoy no trajeron ${f.ningunoMas}. ${f.cuantos} hay ahora?`;
  },
  // ─── Fase 8b: restas de 3 cifras, reagrupar, cinta, longitudes y patrones ───
  quitar_muchos: ([x, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `En ${f.lugarGrande} había ${f.obj(x)}. Se llevaron ${y}. ${f.cuantos} quedan?`,
      `${f.P1} tenía ${f.obj(x)} y repartió ${y}. ${f.cuantos} le quedan?`,
    ], variante);
  },
  comparar_muchos: ([x, y], v) => {
    const f = frases(v);
    return `${f.P1} juntó ${f.obj(x)} y ${f.p2} juntó ${y}. ${f.cuantos} más juntó ${f.p1}?`;
  },
  reagrupar: (n, v, variante, p) => SITUACIONES.componer_centenas(n, v, variante, p),
  cuantas_unidades: ([, d, u], v) => {
    const f = frases(v);
    return `${f.P1} abre ${f.grupo(d)} de 10 ${f.plural} y ya tenía ${f.nSueltos(u)}. ${f.cuantos} ${f.sueltos} hay ahora?`;
  },
  cuantas_decenas: ([c, d], v) => {
    const f = frases(v);
    const tenia = d > 0 ? ` y ya tenía ${f.grupo(d)}` : '';
    return `${f.P1} pasa ${f.grande(c)} de 100 ${f.plural} a ${f.grupos} de 10${tenia}. ${f.cuantosGrupos} ${f.grupos} hay ahora?`;
  },
  cinta_unir: ([x, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `En ${f.lugar} hay ${f.obj(x)} grandes y ${y} ${f.pequenos}. ${f.cuantos} hay en total?`,
      `${f.P1} tiene ${f.obj(x)} y ${f.p2} tiene ${y}. ${f.cuantos} tienen en total?`,
    ], variante);
  },
  cinta_habia: ([x, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `${f.P1} regaló ${f.obj(x)} y le quedan ${y}. ${f.cuantos} tenía antes?`,
      `${mayuscula(de(f.lugar))} se llevaron ${f.obj(x)} y quedan ${y}. ${f.cuantos} había antes?`,
    ], variante);
  },
  cinta_antes: ([total, y], v, variante) => {
    const f = frases(v);
    return elegir([
      `${f.P1} tenía ${f.algunos} ${f.plural}. Consiguió ${y} más y ahora tiene ${total}. ${f.cuantos} tenía antes?`,
      `En ${f.lugar} había ${f.algunos} ${f.plural}. Trajeron ${y} más y ahora hay ${total}. ${f.cuantos} había antes?`,
    ], variante);
  },
  cinta_parte: ([total, x], v) => {
    const f = frases(v);
    return `En ${f.lugar} hay ${f.obj(total)}. ${x} son grandes y ${f.los} demás son ${f.pequenos}. ${f.cuantos} son ${f.pequenos}?`;
  },
  cinta_llegaron: ([total, x], v) => {
    const f = frases(v);
    return `En ${f.lugar} había ${f.obj(x)}. Trajeron más y ahora hay ${total}. ${f.cuantos} trajeron?`;
  },
  cinta_quedan: (n, v, variante, p) => SITUACIONES.quitar(n, v, variante, p),
  longitud_unir: (n, v, _variante, p) => {
    const [x, y] = medidas(n, p);
    const { femenino, singular } = v.largo;
    return `${frases(v).P1} une ${femenino ? 'una' : 'un'} ${singular} de ${x} con ${femenino ? 'otra' : 'otro'} de ${y}. `
      + `¿Cuánto miden ${femenino ? 'juntas' : 'juntos'}?`;
  },
  longitud_camino: (n, v, _variante, p) => {
    const [x, y] = medidas(n, p);
    return `${frases(v).P1} dibuja una línea de ${x} y la alarga ${y} más. ¿Cuánto mide ahora?`;
  },
  longitud_cortar: (n, v, _variante, p) => {
    const [x, y] = medidas(n, p);
    return `${frases(v).P1} tiene ${v.largo.femenino ? 'una' : 'un'} ${v.largo.singular} de ${x} y le corta ${y}. ¿Cuánto mide ahora?`;
  },
  longitud_comparar: (n, v, _variante, p) => {
    const [x, y] = medidas(n, p);
    const { p1, p2 } = frases(v);
    const [La, la] = v.largo.femenino ? ['La', 'la'] : ['El', 'el'];
    return `${La} ${v.largo.singular} ${de(p1)} mide ${x} y ${la} ${de(p2)} mide ${y}. ¿Cuánto más mide ${la} ${de(p1)}?`;
  },
  patron_completar: (_n, v, _variante, p) =>
    `${frases(v).P1} escribió una secuencia que cambia siempre igual. `
      + (p.forma === 'expresion' && p.huecos.length > 1 ? '¿Qué números faltan?' : '¿Qué número falta?'),
  patron_cuanto: (_n, v) => `${frases(v).P1} escribió esta secuencia. ¿Cuánto cambia cada vez?`,

  // Multiplicación (fase 8c). Las cantidades van en el orden "en cada grupo, grupos"
  grupos_iguales: ([x, g], v, variante) => {
    const f = frases(v);
    const pregunta = `${f.cuantos} ${f.plural} hay en total?`;
    if (g === 0) return `En cada ${f.unGrupo} caben ${f.obj(x)}, pero no hay ${f.ningunGrupo}. ${pregunta}`;
    if (x === 0) return `Hay ${f.grupo(g)} ${f.vacios(g)}. ${pregunta}`;
    if (g === 1) return `Hay ${f.grupo(1)} con ${f.obj(x)}. ${pregunta}`;
    return elegir([
      `Hay ${f.grupo(g)} con ${f.obj(x)} ${f.cadaGrupo}. ${pregunta}`,
      `${f.P1} pone ${f.obj(x)} en cada ${f.unGrupo} y usa ${f.grupo(g)}. ${pregunta}`,
    ], variante);
  },
  grupos_mirar: (_n, v) => {
    const f = frases(v);
    return `En ${f.todosLosGrupos} ${f.losGrupos} ${f.grupos} hay la misma cantidad de ${f.plural}. ${f.cuantos} hay en cada grupo?`;
  },
  grupos_plantear: (_n, v) => {
    const f = frases(v);
    return `En ${f.todosLosGrupos} ${f.losGrupos} ${f.grupos} hay la misma cantidad de ${f.plural}. ¿Qué multiplicación es?`;
  },
  suma_a_producto: (_n, v) => {
    const f = frases(v);
    return `${f.P1} sumó ${f.los} ${f.plural} de ${f.todosLosGrupos} ${f.losGrupos} ${f.grupos}. ¿Qué multiplicación es?`;
  },
  grupos_faltante: ([x, total], v, variante) => {
    const f = frases(v);
    return elegir([
      `${f.P1} tiene ${f.obj(total)} y pone ${x} en cada ${f.unGrupo}. ${f.cuantosGrupos} ${f.grupos} usa?`,
      `Hay ${f.obj(total)} en ${f.grupos} de ${x}. ${f.cuantosGrupos} ${f.grupos} son?`,
    ], variante);
  },
  saltos_iguales: ([salto, veces], v) =>
    `${frases(v).P1} parte del 0 y da ${veces} ${veces === 1 ? 'salto' : 'saltos'} de ${salto}. ¿A qué número llega?`,
  arreglo_columnas: ([x, g], v) => {
    const f = frases(v);
    return `${f.P1} ordenó ${f.los} ${f.plural} en ${columnas(g, x)}. ${f.cuantos} hay en total?`;
  },
  arreglo_partes: ([x1, g1, x2, g2], v) => {
    const f = frases(v);
    return `${f.P1} ordenó ${f.los} ${f.plural} en dos partes: ${columnas(g1, x1)} y ${columnas(g2, x2)}. ${f.cuantos} hay en total?`;
  },
  veces_2: (n, v) => vecesMas(n[0], v, 'doble'),
  veces_3: (n, v) => vecesMas(n[0], v, 'triple'),
  veces_4: (n, v) => vecesMas(n[0], v, 'cuádruple'),
  veces_5: (n, v) => vecesMas(n[0], v, 'quíntuple'),
  pares: ([n], v) => {
    const f = frases(v);
    return `${f.P1} pone ${f.obj(n)} de dos en dos. ¿El ${n} es par o impar?`;
  },
  veces_longitud: ([medida, veces], v, variante) => {
    const f = frases(v);
    return elegir([
      `${f.P1} une ${veces} pedazos de ${v.largo.singular} de ${medida} cm cada uno. ¿Cuántos centímetros miden juntos?`,
      `Un pedazo de ${v.largo.singular} mide ${medida} cm. ¿Cuántos centímetros miden ${veces} pedazos iguales?`,
    ], variante);
  },
  conmutativa_por: (_n, v) =>
    `${frases(v).P1} cambió el orden de los factores y el resultado es el mismo. ¿Qué número falta?`,
  un_grupo_mas: ([x, g], v) => {
    const f = frases(v);
    return `Había ${f.grupo(g)} con ${f.obj(x)}${g === 1 ? '' : ` ${f.cadaGrupo}`}. ${f.P1} agregó ${f.otroGrupo} igual. ${f.cuantos} ${f.plural} hay ahora?`;
  },
  un_grupo_menos: ([x, g], v) => {
    const f = frases(v);
    return `Había ${f.grupo(g)} con ${f.obj(x)} ${f.cadaGrupo}. ${f.P1} quitó ${f.unoDeLosGrupos}. ${f.cuantos} ${f.plural} quedan?`;
  },

  ordenar: (_n, v, _variante, p) => {
    const f = frases(v);
    const orden = p.forma === 'ordenar' && !p.ascendente ? 'de mayor a menor' : 'de menor a mayor';
    return `${f.P1} tiene estas tarjetas de números. ¿Cómo quedan ${orden}?`;
  },
};

/** "de" + persona o lugar, con la contracción: "del pirata Tomás", "de la capitana Coral", "de Ana" */
const de = (persona: string) => (persona.startsWith('el ') ? `del ${persona.slice(3)}` : `de ${persona}`);

/** "6 columnas de 4" */
const columnas = (cuantas: number, deCuanto: number) => `${cuantas} ${cuantas === 1 ? 'columna' : 'columnas'} de ${deCuanto}`;

/** "Ana tiene 4 manzanas y Tomás tiene el triple. ¿Cuántas tiene Tomás?" */
function vecesMas(base: number, v: VocabularioTema, palabra: string): string {
  const f = frases(v);
  return `${f.P1} tiene ${f.obj(base)} y ${f.p2} tiene el ${palabra}. ${f.cuantos} tiene ${f.p2}?`;
}

/** Las dos medidas del problema de longitudes, ya escritas */
function medidas(n: number[], p: Problema): string[] {
  return p.enunciado?.medidas ?? n.map(x => `${x} cm`);
}

/** "2 barriles, 3 bolsas y 5 sueltas" */
function lista(partes: string[]): string {
  return partes.length > 1 ? `${partes.slice(0, -1).join(', ')} y ${partes[partes.length - 1]}` : partes[0] ?? '';
}

/** "La capitana Coral cuenta de 2 en 2 hacia adelante. ¿Qué número falta?" */
function secuencia(v: VocabularioTema, salto: number, sentido: string, p: Problema): string {
  const huecos = p.forma === 'expresion' ? p.huecos.length : 1;
  const de = salto === 1 ? 'de 1 en 1' : `de ${salto} en ${salto}`;
  return `${frases(v).P1} cuenta ${de} ${sentido}. ${huecos > 1 ? '¿Qué números faltan?' : '¿Qué número falta?'}`;
}

/** Con el signo oculto el resultado ya está escrito y lo que se pregunta es el signo (lo dice la
 * instrucción): la pregunta final se cambia por una frase con el resultado, para que la historia
 * diga qué pasó ("Ana tiene 7 manzanas y Tomás tiene 1. En total hay 8."). */
const CIERRES: Record<string, (r: number, f: ReturnType<typeof frases>) => string> = {
  unir: r => `En total hay ${r}.`,
  agregar: r => `Ahora hay ${r}.`,
  quitar: r => `${r === 1 ? 'Queda' : 'Quedan'} ${r}.`,
  comparar: (r, f) => `${f.P1} tiene ${r} más.`,
  tres: r => `Al final tiene ${r}.`,
  saltos: r => `Llega al ${r}.`,
  unir_muchos: r => `En total hay ${r}.`,
  agregar_muchos: r => `Ahora hay ${r}.`,
  unir_tres: r => `En total hay ${r}.`,
  quitar_muchos: r => `${r === 1 ? 'Queda' : 'Quedan'} ${r}.`,
  comparar_muchos: (r, f) => `${f.P1} juntó ${r} más.`,
  cinta_unir: r => `En total hay ${r}.`,
  cinta_habia: r => `Antes había ${r}.`,
  cinta_antes: r => `Antes había ${r}.`,
  cinta_parte: (r, f) => `Hay ${r} ${f.pequenos}.`,
  cinta_llegaron: r => `Trajeron ${r}.`,
  cinta_quedan: r => `Quedan ${r}.`,
  grupos_iguales: r => `En total hay ${r}.`,
};

/** Lo mismo con longitudes: el resultado es la medida escrita después del = */
const CIERRES_MEDIDA: Record<string, (r: string, v: VocabularioTema) => string> = {
  longitud_unir: (r, v) => `${v.largo.femenino ? 'Juntas' : 'Juntos'} miden ${r}.`,
  longitud_camino: r => `Ahora mide ${r}.`,
  longitud_cortar: r => `Ahora mide ${r}.`,
  longitud_comparar: (r, v) => `${v.largo.femenino ? 'La' : 'El'} ${de(v.personajes[0])} mide ${r} más.`,
};

function medidaResultado(p: Problema): string {
  if (p.forma !== 'expresion') return '';
  const igual = p.segmentos.findIndex(s => s.tipo === 'simbolo' && s.simbolo === '=');
  return p.segmentos.slice(igual + 1).map(s => (s.tipo === 'numero' ? s.valor : s.tipo === 'texto' ? s.texto : '')).join(' ');
}

function conCierre(texto: string, situacion: string, p: Problema, v: VocabularioTema): string {
  const i = texto.lastIndexOf('¿');
  const historia = i > 0 ? texto.slice(0, i).trimEnd() : texto;
  const ultimo = p.forma === 'expresion' ? [...p.segmentos].reverse().find(s => s.tipo === 'numero') : undefined;
  if (situacion in CIERRES_MEDIDA) return `${historia} ${CIERRES_MEDIDA[situacion](medidaResultado(p), v)}`;
  const cierre = CIERRES[situacion];
  if (!cierre || !ultimo || ultimo.tipo !== 'numero') return historia;
  return `${historia} ${cierre(Number(ultimo.valor), frases(v))}`;
}

/** Texto del enunciado con el tema; null si el problema no trae plantilla (o es desconocida). */
export function textoEnunciado(p: Problema, temaId: string | null | undefined): string | null {
  if (!p.enunciado) return null;
  const armar = SITUACIONES[p.enunciado.situacion];
  if (!armar) return null;
  const v = vocabularioDelTema(temaId);
  const texto = armar(p.enunciado.cantidades, v, p.enunciado.variante, p);
  if (p.forma !== 'expresion') return texto;
  // Con el signo oculto (no al comparar ni al elegir una flecha) la pregunta pasa a ser el resultado
  const soloSigno = !p.modos.mostrar_signo && p.huecos.length > 0 && p.huecos.every(h => h.tipo === 'opcion');
  return soloSigno ? conCierre(texto, p.enunciado.situacion, p, v) : texto;
}

export const SITUACIONES_CONOCIDAS = Object.keys(SITUACIONES);
