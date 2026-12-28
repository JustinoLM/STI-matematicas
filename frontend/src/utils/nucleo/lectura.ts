/**
 * Instrucción del problema y texto para la lectura en voz alta.
 *
 * La instrucción es genérica según la forma del problema ("Arrastra el número que falta."). Desde
 * la fase 5a, si el problema trae enunciado con plantilla, la pantalla muestra primero ese texto
 * con el tema del estudiante, y la voz lee el enunciado, la instrucción y la expresión.
 */

import type { Hueco, Problema, ProblemaExpresion, Rotulos, Segmento } from '@/types/nucleo';
import { textoEnunciado } from './plantillas';

const SIMBOLOS_LEIDOS: Record<string, string> = {
  '+': 'más',
  '−': 'menos',
  '-': 'menos',
  '×': 'por',
  '÷': 'entre',
  '=': 'es igual a',
  '<': 'es menor que',
  '>': 'es mayor que',
  '→': 'está en la flecha',
  '(': ', entre paréntesis,',
  ')': ',',
};

/** Unidades de longitud, para que la voz no deletree "c m" */
const UNIDADES_LEIDAS: Record<string, [string, string]> = { cm: ['centímetro', 'centímetros'], mm: ['milímetro', 'milímetros'] };

/** "10 cm 1 mm" → "10 centímetros 1 milímetro" */
function leerMedidas(texto: string): string {
  return texto.replace(/(\d+) (cm|mm)\b/g, (_t, n: string, u: string) => `${n} ${UNIDADES_LEIDAS[u][n === '1' ? 0 : 1]}`);
}

const RELACIONES = new Set(['<', '>', '=']);

function esHuecoDeSigno(h: Hueco): boolean {
  return h.tipo === 'opcion';
}

function esComparacion(h: Hueco): boolean {
  return h.tipo === 'opcion' && h.opciones.every(o => RELACIONES.has(o.texto));
}

/** Hueco de opción con las letras de las flechas de la semirrecta (ubicar) */
function esFlecha(h: Hueco): boolean {
  return h.tipo === 'opcion' && h.opciones.every(o => /^[A-Z]$/.test(o.texto));
}

/** Par o impar (2.º, U5 L2) */
const esParidad = (h: Hueco) => h.id === 'paridad';

const tieneSimbolo = (p: ProblemaExpresion, simbolo: string) =>
  p.segmentos.some(s => s.tipo === 'simbolo' && s.simbolo === simbolo);

/** Instrucción de las formas de la multiplicación (fase 8c); null si es una expresión corriente */
function instruccionMultiplicacion(p: ProblemaExpresion, verbo: string): string | null {
  const ids = p.huecos.map(h => h.id);
  if (ids.includes('en_cada')) {
    return ids.includes('resultado') ? `${verbo} cuántos hay en cada grupo, cuántos grupos son y el total.`
      : `${verbo} cuántos hay en cada grupo y cuántos grupos son.`;
  }
  if (!tieneSimbolo(p, '×')) return null;
  const pres = p.presentacion;
  if (ids.includes('grupos')) return `Mira cuántas veces se suma. ${verbo} el número que falta.`;
  if (ids.includes('paso')) return `Usa el producto que ya está. ${verbo} los números que faltan.`;
  if (pres?.tipo === 'arreglo') {
    return pres.partes.length > 1 ? `Calcula cada parte y súmalas. ${verbo} el total.`
      : `Cada columna es un grupo. ${verbo} el número que falta.`;
  }
  if (pres?.tipo === 'tira') return `Todos los pedazos son iguales. ${verbo} el número que falta.`;
  return null;
}

function tieneParentesis(p: ProblemaExpresion): boolean {
  return p.segmentos.some(s => s.tipo === 'simbolo' && s.simbolo === '(');
}

export function instruccion(p: Problema): string {
  if (p.forma === 'ordenar') {
    return p.ascendente ? 'Ordena los números de menor a mayor.' : 'Ordena los números de mayor a menor.';
  }
  const arrastra = p.modos.respuesta === 'banco';
  if (p.huecos.some(esFlecha)) return 'Arrastra la letra de la flecha que señala el número.';
  if (p.huecos.some(esParidad)) return 'Arrastra la palabra: par o impar.';
  if (p.huecos.length > 0 && p.huecos.every(esHuecoDeSigno)) {
    return p.huecos.some(esComparacion)
      ? 'Arrastra el signo que va en el espacio: mayor, menor o igual.'
      : 'Arrastra el signo que va en el espacio.';
  }
  const verbo = arrastra ? 'Arrastra' : 'Escribe';
  const deMultiplicar = instruccionMultiplicacion(p, verbo);
  if (deMultiplicar) return deMultiplicar;
  const pres = p.presentacion;
  if (pres?.tipo === 'conteo') return `Cuenta. ${verbo} el número.`;
  if (pres?.tipo === 'bloques' && pres.partes) return `Mira los bloques. ${verbo} el número que falta.`;
  if (pres?.tipo === 'bloques') return `Cuenta las placas de 100, las barras de 10 y los cubos. ${verbo} el número.`;
  if (pres?.tipo === 'columnas') {
    const toca = pres.llevadas.length > 0 ? ' Si llevas 1, toca el recuadro de arriba.' : '';
    const presta = pres.prestamos?.length ? ' Si pides prestado, toca la cifra de arriba.' : '';
    return `Empieza por las unidades.${toca}${presta} ${verbo} el resultado.`;
  }
  if (pres?.tipo === 'cinta') {
    return p.huecos.some(esHuecoDeSigno) ? `Mira la cinta: ¿sumas o restas? ${verbo} el signo y el número.`
      : `Mira la cinta: ¿sumas o restas? ${verbo} el número que falta.`;
  }
  const cantidad = p.huecos.find(h => h.tipo === 'cantidad');
  if (cantidad?.tipo === 'cantidad' && cantidad.unidades.every(u => u in UNIDADES_LEIDAS)) {
    return arrastra ? 'Arrastra la medida que falta.'
      : `Escribe los ${cantidad.unidades.map(u => UNIDADES_LEIDAS[u][1]).join(' y los ')}.`;
  }
  if (pres?.tipo === 'semirrecta' && pres.ejercicio === 'leer') return `${verbo} el número que señala la flecha.`;
  if (p.huecos.some(h => h.id.startsWith('termino'))) {
    return p.huecos.length > 1 ? `Completa la secuencia. ${verbo} los números que faltan.`
      : `Completa la secuencia. ${verbo} el número que falta.`;
  }
  // Patrón: el signo y cuánto cambia cada vez
  if (p.huecos.length === 2 && p.huecos.some(h => h.id === 'paso') && p.huecos.some(h => h.id === 'operador')) {
    return `Mira cuánto cambia de un número al siguiente. ${verbo} el signo y el número.`;
  }
  if (tieneParentesis(p)) {
    return `Suma primero lo que está entre paréntesis. ${verbo} los números que faltan.`;
  }
  if (p.huecos.some(h => h.id === 'paso')) return `Primero forma 10. ${verbo} los números que faltan.`;
  if (p.huecos.some(esHuecoDeSigno)) return `${verbo} los números y el signo que faltan.`;
  const varios = p.huecos.length > 1;
  return varios ? `${verbo} los números que faltan.` : `${verbo} el número que falta.`;
}

function leerSegmento(s: Segmento, huecos: Map<string, Hueco>, rotulos: Rotulos): string {
  switch (s.tipo) {
    case 'texto':
      return s.texto === '?' ? 'El número que falta' : s.texto;
    case 'numero':
      return s.valor;
    case 'fraccion':
      return `${s.numerador} sobre ${s.denominador}`;
    case 'simbolo':
      return SIMBOLOS_LEIDOS[s.simbolo] ?? s.simbolo;
    case 'hueco': {
      const h = huecos.get(s.hueco_id);
      if (h && rotulos[h.id]) return `¿cuántos ${rotulos[h.id]}?`;
      if (h && esFlecha(h)) return '¿cuál?';
      if (h && esParidad(h)) return '¿par o impar?';
      if (h && esComparacion(h)) return '¿mayor, menor o igual?';
      if (h && h.tipo === 'opcion') return '¿qué signo?';
      if (h && h.tipo === 'cantidad') return `¿cuántos ${h.unidades.map(u => UNIDADES_LEIDAS[u]?.[1] ?? u).join(' y cuántos ')}?`;
      return '¿cuánto?';
    }
  }
}

/** Lo que dice la voz: el enunciado (si hay), la instrucción y la expresión
 * ("Ana tiene 3 manzanas… Arrastra el número que falta. 3 más 4 es igual a ¿cuánto?") */
export function textoParaLeer(p: Problema, temaId?: string | null): string {
  if (p.forma === 'ordenar') {
    const enunciado = textoEnunciado(p, temaId);
    return `${enunciado ? `${enunciado} ` : ''}${instruccion(p)} ${p.numeros.join(', ')}.`;
  }
  const huecos = new Map(p.huecos.map(h => [h.id, h]));
  const rotulos = p.presentacion && 'rotulos' in p.presentacion ? p.presentacion.rotulos ?? {} : {};
  // "= _ cm": la unidad va dentro de la pregunta
  let expresion = p.segmentos.map(s => leerSegmento(s, huecos, rotulos)).join(' ').replace('¿cuánto? cm', '¿cuántos centímetros?');
  if (tieneParentesis(p)) expresion = expresion.replace(/ ,/g, ',').replace(/^, /, '');
  const enunciado = textoEnunciado(p, temaId);
  return leerMedidas(`${enunciado ? `${enunciado} ` : ''}${instruccion(p)} ${expresion}`);
}

/** Lo que dice la voz al leer una pista: "7 × _ = 42" → "7 por ¿cuánto? es igual a 42" */
export function leerPista(texto: string): string {
  const leido = texto
    .replace(/[«»]/g, '')
    .replace(/\b(del|el|un) =/g, '$1 signo igual')
    .replace(/\bsigno =/g, 'signo igual').replace(/ =(?=[.,])/g, ' el signo igual')
    .replace(/ [+] …/g, ', y así')                         // "5 + 5 + 5 + …"
    .replace(/…(?= [a-záéíóúñ¿])/g, ',')                   // "7, 8, 9… ¿cuántos son?": una pausa
    .replace(/…/g, ', y así.')                             // "Cuenta de 5 en 5: 5, 10, 15…"
    .replace(/ ?\(/g, ', ').replace(/\)/g, '')
    .replace(/_/g, '¿cuánto?')
    .replace(/ ([+−×÷=<>]) /g, (_t, s: string) => ` ${SIMBOLOS_LEIDOS[s]} `);
  return leerMedidas(leido);
}

/** Elige una voz en español; null si el navegador no tiene ninguna */
export function elegirVozEspanol(voces: SpeechSynthesisVoice[]): SpeechSynthesisVoice | null {
  const es = voces.filter(v => v.lang?.toLowerCase().startsWith('es'));
  if (es.length === 0) return null;
  const preferencia = ['es-pa', 'es-419', 'es-mx', 'es-us', 'es-co', 'es-es'];
  for (const lang of preferencia) {
    const v = es.find(x => x.lang.toLowerCase().replace('_', '-') === lang);
    if (v) return v;
  }
  return es[0];
}
