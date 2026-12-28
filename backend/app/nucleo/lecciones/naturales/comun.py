"""
Lo común a las lecciones de suma y resta con naturales (1.º y 2.º grado).

- Operaciones de izquierda a derecha con dos o tres números, y comprobaciones de rango:
  llevar, pedir prestado y cruzar la decena.
- Formas de la expresión (docs/DISENO_MODULAR.md, sección 1 → Formas de respuesta):
  - "calculo":  `a + b = _` o, con el signo oculto, `a _ b = c` (un hueco de opción por signo);
  - "faltante": `a + _ = c` (hueco en medio);
  - "pasos":    la estrategia del libro como huecos, por ejemplo `9 + 4 = 10 + _ = _`;
  - "semirrecta" y "anotar": la presentación especial de la semirrecta (ver semirrecta());
  - "conmutativa" y "asociativa": las características de la suma (2.º, U2 L2);
  - "cinta" y "cinta_signo": la gráfica de cinta (2.º, U4 L4), `? = _` y `14 _ 9 = _`.
- Columnas (fase 8a): no es otra forma sino otra presentación del cálculo de dos números
  (ver columnas()). La expresión, el hueco, el banco y las reglas de error son los mismos.
- GeneradorNaturales: la base de estos generadores. Cada lección solo da su planteo (números,
  signos, forma y situación del enunciado) y su comprobación de rango; la base arma la expresión,
  el enunciado, los íconos, comprueba que el signo oculto no sea ambiguo y da las pistas.

Los datos internos del problema (problema.datos) que leen las reglas de error:
    numeros, operaciones ("+" o "−"), forma, y según la forma: paso (valor del hueco "paso"),
    salto (semirrecta). Los problemas de la versión 1 de g1-u03-l01 guardaban "sumandos"; se
    siguen leyendo.
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Optional, Sequence

from app.nucleo.generador import GeneradorLeccion
from app.nucleo.modos import ModosProblema
from app.nucleo.problema import (
    HuecoNumero,
    HuecoOpcion,
    Numero,
    Opcion,
    Problema,
    ProblemaExpresion,
    RefHueco,
    Segmento,
    Simbolo,
    Texto,
)

SUMA = "+"
RESTA = "−"

# Huecos
HUECO_RESULTADO = "resultado"
HUECO_OPERADOR = "operador"
HUECO_PASO = "paso"
HUECO_FALTANTE = "faltante"
HUECO_NUMERO1 = "numero1"
HUECO_NUMERO2 = "numero2"

OPCION_SUMA = Opcion("suma", "+")
OPCION_RESTA = Opcion("resta", "−")
OPCIONES_SUMA_RESTA = (OPCION_SUMA, OPCION_RESTA)
OPCION_DE_SIGNO = {SUMA: OPCION_SUMA.id, RESTA: OPCION_RESTA.id}
SIGNO_DE_OPCION = {v: k for k, v in OPCION_DE_SIGNO.items()}

# Formas
CALCULO = "calculo"
FALTANTE = "faltante"
PASOS = "pasos"
SEMIRRECTA = "semirrecta"   # resolver en la semirrecta: `a + b = _` con los saltos dibujados
ANOTAR = "anotar"           # anotar la operación que muestran los saltos: `_ _ _ = _`
CONMUTATIVA = "conmutativa"  # `26 + 41 = 41 + _`
ASOCIATIVA = "asociativa"    # `29 + (8 + 2) = 29 + _ = _`
CINTA = "cinta"              # `? = _`: solo la gráfica dice si hay que sumar o restar
CINTA_SIGNO = "cinta_signo"  # `14 _ 9 = _`: se elige el signo y el resultado

# Formas que, con el signo oculto, pasan a cálculo: solo se pregunta el signo
FORMAS_CON_SIGNO = (FALTANTE, PASOS, CONMUTATIVA, ASOCIATIVA, CINTA, CINTA_SIGNO)


def hueco_operador(i: int) -> str:
    """Id del hueco del signo i (0, 1): "operador", "operador2"."""
    return HUECO_OPERADOR if i == 0 else f"{HUECO_OPERADOR}{i + 1}"


def es_hueco_operador(hueco_id: str) -> bool:
    return hueco_id.startswith(HUECO_OPERADOR)


def indice_operador(hueco_id: str) -> int:
    resto = hueco_id[len(HUECO_OPERADOR):]
    return int(resto) - 1 if resto else 0


# ---------------------------------------------------------------------------
# Aritmética
# ---------------------------------------------------------------------------

def operar(a: int, op: str, b: int) -> int:
    return a + b if op == SUMA else a - b


def parciales(numeros: Sequence[int], operaciones: Sequence[str]) -> list[int]:
    """Resultados de izquierda a derecha: [a∘b, (a∘b)∘c]. El último es el resultado."""
    acc, salida = numeros[0], []
    for op, n in zip(operaciones, numeros[1:]):
        acc = operar(acc, op, n)
        salida.append(acc)
    return salida


def valor(numeros: Sequence[int], operaciones: Sequence[str]) -> int:
    return parciales(numeros, operaciones)[-1]


def lleva(a: int, b: int) -> bool:
    """¿La suma a + b lleva en alguna columna?"""
    while a or b:
        if a % 10 + b % 10 >= 10:
            return True
        a, b = a // 10, b // 10
    return False


def pide_prestado(a: int, b: int) -> bool:
    """¿La resta a − b pide prestado en alguna columna? (a ≥ b)"""
    while b:
        if a % 10 < b % 10:
            return True
        a, b = a // 10, b // 10
    return False


def cruza_decena(a: int, op: str, b: int) -> bool:
    return lleva(a, b) if op == SUMA else pide_prestado(a, b)


def signos_unicos(numeros: Sequence[int], operaciones: Sequence[str]) -> bool:
    """Con el signo oculto, ¿solo una combinación de signos da el resultado sin pasar por
    negativos? (`5 _ 0 = 5` es ambiguo; `5 _ 2 _ 3 = 4` no)."""
    objetivo = valor(numeros, operaciones)
    validas = [
        ops for ops in itertools.product((SUMA, RESTA), repeat=len(operaciones))
        if all(x >= 0 for x in parciales(numeros, ops)) and valor(numeros, ops) == objetivo
    ]
    return validas == [tuple(operaciones)]


def elegir(rng: random.Random, opciones: Sequence[Any], pesos: Optional[Sequence[float]] = None):
    return rng.choices(list(opciones), weights=pesos)[0]


# ---------------------------------------------------------------------------
# Planteo de una lección
# ---------------------------------------------------------------------------

@dataclass
class Planteo:
    """Lo que elige la lección: números, signos, forma y situación del enunciado.

    `situacion` es la situación del enunciado (unir, agregar, quitar, comparar…). Para la forma
    "pasos", `paso` es el valor del hueco del paso y `segmentos_paso` lo que va después del
    primer "=" (con RefHueco(HUECO_PASO) y RefHueco(HUECO_RESULTADO)). Para la semirrecta,
    `presentacion` es la presentación especial."""
    numeros: list[int]
    operaciones: list[str]
    forma: str = CALCULO
    situacion: Optional[str] = None
    paso: Optional[int] = None
    segmentos_paso: Optional[list[Segmento]] = None
    presentacion: Optional[dict[str, Any]] = None
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def resultado(self) -> int:
        return valor(self.numeros, self.operaciones)


def situacion_por_defecto(operaciones: Sequence[str], forma: str, rng: random.Random) -> str:
    if forma == ANOTAR:
        return "anotar_saltos"
    if forma == SEMIRRECTA:
        return "saltos"
    if len(operaciones) > 1:
        return "tres"
    if forma == FALTANTE:
        return "faltante_suma" if operaciones[0] == SUMA else "faltante_resta"
    if operaciones[0] == SUMA:
        return elegir(rng, ("unir", "agregar"))
    return elegir(rng, ("quitar", "quitar", "comparar"))


# ---------------------------------------------------------------------------
# Semirrecta
# ---------------------------------------------------------------------------

def ventana_semirrecta(inicio: int, llegada: int, salto: int, *, minimo: int = 0, maximo: int = 100,
                       ancho_minimo: int = 20) -> tuple[int, int]:
    """Tramo visible: desde la decena anterior al menor hasta la siguiente al mayor, con al menos
    `ancho_minimo` números. Con saltos de 10 se ve la semirrecta entera."""
    if salto >= 10:
        return minimo, maximo
    desde = min(inicio, llegada) // 10 * 10
    hasta = -(-max(inicio, llegada) // 10) * 10
    if hasta == max(inicio, llegada) and hasta < maximo:
        hasta += 10                      # que la llegada o el inicio no quede en el borde
    while hasta - desde < ancho_minimo:
        if desde > minimo:
            desde -= 10
        elif hasta < maximo:
            hasta += 10
        else:
            break
    return max(desde, minimo), min(hasta, maximo)


def semirrecta(inicio: int, op: str, avance: int, salto: int, *, desde: int, hasta: int,
               etiquetas_cada: int, mostrar_llegada: bool, marcas_cada: int = 1) -> dict[str, Any]:
    """Presentación de la semirrecta: el punto de inicio y `avance / salto` saltos de `salto`
    hacia la derecha (suma) o la izquierda (resta). Sin la llegada, salvo que se pida."""
    if (inicio - desde) % marcas_cada or salto % marcas_cada:
        raise ValueError("El inicio y los saltos deben caer en marcas de la semirrecta")
    if avance % salto:
        raise ValueError("El avance debe ser múltiplo del salto")
    llegada = operar(inicio, op, avance)
    if not (desde <= min(inicio, llegada) and max(inicio, llegada) <= hasta):
        raise ValueError("Los saltos no caben en el tramo visible")
    p: dict[str, Any] = {
        "tipo": "semirrecta",
        "desde": desde,
        "hasta": hasta,
        "marcas_cada": marcas_cada,
        "etiquetas_cada": etiquetas_cada,
        "inicio": inicio,
        "salto": salto,
        "saltos": avance // salto,
        "sentido": "derecha" if op == SUMA else "izquierda",
    }
    if mostrar_llegada:
        p["llegada"] = llegada
    return p


# ---------------------------------------------------------------------------
# Columnas
# ---------------------------------------------------------------------------

LUGARES = ("U", "D", "C")   # de derecha a izquierda


def columnas(numeros: Sequence[int], op: str, lugares: int, *, con_llevadas: bool,
             con_prestamos: bool = False) -> dict[str, Any]:
    """Presentación en columnas: los dos números alineados, el signo a la izquierda y la raya.

    `lugares` es cuántas columnas se dibujan (2: D y U; 3: C, D y U); lo fija la lección, no el
    problema, para no revelar si el resultado pasa a las centenas. `con_llevadas` pone un recuadro
    opcional sobre cada columna que puede recibir una llevada (todas menos las unidades), lleve o no
    este problema: así tampoco revela nada, y se ve si el estudiante lleva sin que haga falta.

    `con_prestamos` (resta, fase 8b) dice qué cifras de arriba se pueden tocar para anotar que prestan 1 a
    la columna de su derecha: todas menos las unidades, pida o no prestado el problema."""
    if max(numeros) >= 10 ** lugares or not 2 <= lugares <= len(LUGARES):
        raise ValueError("Los números no caben en las columnas")
    nombres = list(LUGARES[:lugares])
    p = {
        "tipo": "columnas",
        "numeros": list(numeros),
        "signo": op,
        "columnas": nombres[::-1],
        "llevadas": nombres[:0:-1] if con_llevadas else [],
    }
    if con_prestamos:
        p["prestamos"] = nombres[:0:-1]
    return p


# ---------------------------------------------------------------------------
# Cinta
# ---------------------------------------------------------------------------

FALTA_TOTAL, FALTA_PARTE1, FALTA_PARTE2 = "total", "parte1", "parte2"


def cinta(numeros: Sequence[int], falta: str) -> dict[str, Any]:
    """Gráfica de cinta: una barra partida en dos, con el total encima. Lo que falta va en None ("?").
    Si falta el total, `numeros` son las dos partes; si falta una parte, el total y la parte conocida."""
    a, b = numeros
    total, partes = {FALTA_TOTAL: (None, [a, b]), FALTA_PARTE1: (a, [None, b]), FALTA_PARTE2: (a, [b, None])}[falta]
    return {"tipo": "cinta", "total": total, "partes": partes}


# ---------------------------------------------------------------------------
# Base de los generadores de suma y resta
# ---------------------------------------------------------------------------

def _dec(n: int) -> Decimal:
    return Decimal(n)


class GeneradorNaturales(GeneradorLeccion):
    """Base de las lecciones de suma y resta con naturales. Cada lección implementa:

    - plantear(rng, modos) → Planteo (números dentro del rango de la lección);
    - rango_ok(datos) → bool (el rango de la lección, para en_rango y las pruebas);
    - REGLAS: la lista de reglas de error, en orden de prioridad.
    """

    admite_signo_oculto = True
    admite_iconos = True
    REGLAS: tuple = ()
    _MAX_REINTENTOS = 200

    # Parte de los cálculos de dos números con el signo a la vista que se presentan en columnas
    PROPORCION_COLUMNAS: float = 0.0
    LUGARES_COLUMNAS: int = 2
    CON_LLEVADAS: bool = False
    CON_PRESTAMOS: bool = False

    # --- Lo propio de cada lección ---

    def plantear(self, rng: random.Random, modos: ModosProblema) -> Planteo:   # pragma: no cover
        raise NotImplementedError

    def rango_ok(self, datos: dict[str, Any]) -> bool:   # pragma: no cover
        raise NotImplementedError

    # --- Generación ---

    def generar(self, rng: random.Random, modos: ModosProblema) -> Problema:
        for _ in range(self._MAX_REINTENTOS):
            pl = self.plantear(rng, modos)
            if not modos.mostrar_signo and pl.forma in FORMAS_CON_SIGNO:
                # Con el signo oculto solo se pregunta el signo
                pl.forma, pl.paso, pl.segmentos_paso = CALCULO, None, None
            if (not modos.mostrar_signo and pl.forma != ANOTAR
                    and not signos_unicos(pl.numeros, pl.operaciones)):
                continue
            if (self.PROPORCION_COLUMNAS and modos.mostrar_signo and pl.forma == CALCULO
                    and len(pl.numeros) == 2 and pl.presentacion is None
                    and rng.random() < self.PROPORCION_COLUMNAS):
                pl.presentacion = columnas(pl.numeros, pl.operaciones[0], self.LUGARES_COLUMNAS,
                                           con_llevadas=self.CON_LLEVADAS, con_prestamos=self.CON_PRESTAMOS)
            return self._armar(pl, modos, rng)
        raise RuntimeError(f"{self.leccion_id}: no se pudo plantear un problema válido")

    def _armar(self, pl: Planteo, modos: ModosProblema, rng: random.Random) -> ProblemaExpresion:
        nums, ops, r = pl.numeros, pl.operaciones, pl.resultado
        segmentos: list[Segmento] = []
        huecos: dict[str, Any] = {}
        if pl.forma == ANOTAR:
            a, b = nums
            segmentos = [RefHueco(HUECO_NUMERO1), RefHueco(HUECO_OPERADOR), RefHueco(HUECO_NUMERO2),
                         Simbolo("="), RefHueco(HUECO_RESULTADO)]
            huecos = {
                HUECO_NUMERO1: HuecoNumero(HUECO_NUMERO1, _dec(a)),
                HUECO_OPERADOR: HuecoOpcion(HUECO_OPERADOR, OPCIONES_SUMA_RESTA, OPCION_DE_SIGNO[ops[0]]),
                HUECO_NUMERO2: HuecoNumero(HUECO_NUMERO2, _dec(b)),
                HUECO_RESULTADO: HuecoNumero(HUECO_RESULTADO, _dec(r)),
            }
        elif pl.forma == FALTANTE:
            a, b = nums
            segmentos = [Numero(_dec(a)), Simbolo(ops[0]), RefHueco(HUECO_FALTANTE), Simbolo("="), Numero(_dec(r))]
            huecos = {HUECO_FALTANTE: HuecoNumero(HUECO_FALTANTE, _dec(b))}
        elif pl.forma == CONMUTATIVA:
            a, b = nums
            segmentos = [Numero(_dec(a)), Simbolo(SUMA), Numero(_dec(b)), Simbolo("="), Numero(_dec(b)),
                         Simbolo(SUMA), RefHueco(HUECO_FALTANTE)]
            huecos = {HUECO_FALTANTE: HuecoNumero(HUECO_FALTANTE, _dec(a))}
        elif pl.forma == ASOCIATIVA:
            segmentos, paso = segmentos_asociativa(nums, pl.extra["parentesis"])
            pl.paso = paso
            huecos = {HUECO_PASO: HuecoNumero(HUECO_PASO, _dec(paso)),
                      HUECO_RESULTADO: HuecoNumero(HUECO_RESULTADO, _dec(r))}
        elif pl.forma == CINTA:
            segmentos = [Texto("?"), Simbolo("="), RefHueco(HUECO_RESULTADO)]
            huecos = {HUECO_RESULTADO: HuecoNumero(HUECO_RESULTADO, _dec(r))}
        elif pl.forma == CINTA_SIGNO:
            segmentos = [Numero(_dec(nums[0])), RefHueco(HUECO_OPERADOR), Numero(_dec(nums[1])), Simbolo("="),
                         RefHueco(HUECO_RESULTADO)]
            huecos = {HUECO_OPERADOR: HuecoOpcion(HUECO_OPERADOR, OPCIONES_SUMA_RESTA, OPCION_DE_SIGNO[ops[0]]),
                      HUECO_RESULTADO: HuecoNumero(HUECO_RESULTADO, _dec(r))}
        elif modos.mostrar_signo:
            segmentos.append(Numero(_dec(nums[0])))
            for op, n in zip(ops, nums[1:]):
                segmentos += [Simbolo(op), Numero(_dec(n))]
            segmentos.append(Simbolo("="))
            if pl.forma == PASOS:
                if pl.paso is None or not pl.segmentos_paso:
                    raise ValueError("La forma de pasos necesita el paso y sus segmentos")
                segmentos += pl.segmentos_paso
                huecos[HUECO_PASO] = HuecoNumero(HUECO_PASO, _dec(pl.paso))
            else:
                segmentos.append(RefHueco(HUECO_RESULTADO))
            huecos[HUECO_RESULTADO] = HuecoNumero(HUECO_RESULTADO, _dec(r))
        else:
            segmentos.append(Numero(_dec(nums[0])))
            for i, (op, n) in enumerate(zip(ops, nums[1:])):
                hid = hueco_operador(i)
                segmentos += [RefHueco(hid), Numero(_dec(n))]
                huecos[hid] = HuecoOpcion(hid, OPCIONES_SUMA_RESTA, OPCION_DE_SIGNO[op])
            segmentos += [Simbolo("="), Numero(_dec(r))]

        datos: dict[str, Any] = {"numeros": list(nums), "operaciones": list(ops), "forma": pl.forma}
        if pl.paso is not None:
            datos["paso"] = pl.paso
        if pl.presentacion is not None and "salto" in pl.presentacion:
            datos["salto"] = pl.presentacion["salto"]
        datos.update(pl.extra)

        cantidades = self._cantidades(pl)
        con_iconos = modos.mostrar_iconos and pl.forma not in (SEMIRRECTA, ANOTAR)
        situacion = pl.situacion or situacion_por_defecto(ops, pl.forma, rng)
        enunciado: dict[str, Any] = {"situacion": situacion, "variante": rng.randrange(1000),
                                     "cantidades": cantidades}
        if len(ops) > 1:
            # Con tres números el enunciado cuenta lo que pasa en cada paso (ganar o perder).
            # Con el signo oculto, deducir el signo de la historia es el ejercicio.
            enunciado["acciones"] = ["agregar" if op == SUMA else "quitar" for op in ops]

        return ProblemaExpresion(
            leccion_id=self.leccion_id,
            generador_version=self.version,
            segmentos=segmentos,
            huecos=huecos,
            modos=modos,
            datos=datos,
            iconos=self._iconos(pl) if con_iconos else None,
            enunciado=enunciado,
            presentacion=pl.presentacion,
        )

    @staticmethod
    def _cantidades(pl: Planteo) -> list[int]:
        """Números del enunciado: los del problema que se ven (nunca la respuesta)."""
        if pl.forma == ANOTAR:
            return []
        if pl.forma == FALTANTE:
            return [pl.numeros[0], pl.resultado]     # `a + _ = c`: se ven a y c
        return list(pl.numeros)

    @staticmethod
    def _iconos(pl: Planteo) -> list[int]:
        """Los íconos salen de las mismas cantidades del enunciado: una por número. Con el hueco
        en medio solo se dibuja la parte conocida (dibujar el total daría la respuesta contando)."""
        cantidades = GeneradorNaturales._cantidades(pl)
        return cantidades[:1] if pl.forma == FALTANTE else cantidades

    # --- Reglas, rango y validez ---

    def reglas_error(self):
        return self.REGLAS

    def es_valido(self, valor_: Decimal) -> bool:
        return valor_ >= 0 and valor_ == valor_.to_integral_value()

    def en_rango(self, problema: Problema) -> bool:
        if not isinstance(problema, ProblemaExpresion):
            return False
        d = problema.datos
        nums, ops, forma = d["numeros"], d["operaciones"], d["forma"]
        if len(ops) != len(nums) - 1 or any(x < 0 for x in nums):
            return False
        if any(x < 0 for x in parciales(nums, ops)):
            return False
        if not self.rango_ok(d):
            return False
        return _coherente(problema, nums, ops, forma)

    # --- Pistas ---

    def pista(self, problema: Problema, nivel: int) -> str:
        return pista_naturales(problema, nivel)


def _coherente(p: ProblemaExpresion, nums: list[int], ops: list[str], forma: str) -> bool:
    """La expresión y las respuestas correctas coinciden con los datos."""
    r = valor(nums, ops)
    h = p.huecos
    if forma == ANOTAR:
        return (h[HUECO_NUMERO1].correcta == nums[0] and h[HUECO_NUMERO2].correcta == nums[1]
                and h[HUECO_RESULTADO].correcta == r and h[HUECO_OPERADOR].correcta == OPCION_DE_SIGNO[ops[0]])
    if forma == FALTANTE:
        return h[HUECO_FALTANTE].correcta == nums[1]
    if forma == CONMUTATIVA:
        return h[HUECO_FALTANTE].correcta == nums[0]
    if forma == ASOCIATIVA:
        par = nums[:2] if p.datos["parentesis"] == 0 else nums[1:]
        return h[HUECO_PASO].correcta == sum(par) and h[HUECO_RESULTADO].correcta == r
    if (p.presentacion or {}).get("tipo") == "cinta" and p.presentacion != cinta(nums, p.datos["falta"]):
        return False
    if forma == CINTA:
        return h[HUECO_RESULTADO].correcta == r
    if forma == CINTA_SIGNO:
        return h[HUECO_RESULTADO].correcta == r and h[HUECO_OPERADOR].correcta == OPCION_DE_SIGNO[ops[0]]
    if (p.presentacion or {}).get("tipo") == "columnas" and p.presentacion["numeros"] != nums:
        return False
    fijos = [s.valor for s in p.segmentos if isinstance(s, Numero)]
    if p.modos.mostrar_signo:
        if fijos[:len(nums)] != nums or h[HUECO_RESULTADO].correcta != r:
            return False
        return forma != PASOS or h[HUECO_PASO].correcta == p.datos["paso"]
    return (fijos == [*nums, r]
            and all(h[hueco_operador(i)].correcta == OPCION_DE_SIGNO[op] for i, op in enumerate(ops)))


# ---------------------------------------------------------------------------
# Pistas
# ---------------------------------------------------------------------------

def datos_naturales(p: ProblemaExpresion) -> tuple[list[int], list[str], str]:
    """(numeros, operaciones, forma), también para los problemas de la versión 1."""
    d = p.datos
    if "numeros" in d:
        return list(d["numeros"]), list(d["operaciones"]), d.get("forma", CALCULO)
    return list(d["sumandos"]), [SUMA], CALCULO


def _contar(desde: int, op: str, cuantos: int) -> str:
    paso = 1 if op == SUMA else -1
    seq = [desde + paso * k for k in range(1, cuantos)]
    return ", ".join(str(n) for n in seq)


def cuenta(n: int, uno: str, varios: str) -> str:
    """"1 decena", "3 decenas"."""
    return f"{n} {uno if n == 1 else varios}"


_NOMBRE_LUGAR = ("unidades", "decenas", "centenas", "unidades de mil")


def pista_por_columnas(a: int, b: int, nivel: int, en_columnas: bool = True) -> str:
    """Suma lugar por lugar, de derecha a izquierda, llevando donde hace falta. Solo habla de las columnas
    si el problema está escrito en columnas."""
    if nivel == 1:
        return ("Suma columna por columna. " if en_columnas else "Imagina un número debajo del otro. ") \
            + "Empieza por las unidades y sigue hacia la izquierda."
    pasos, llevada, lugar = [], 0, 0
    x, y = a, b
    while x or y:
        s = x % 10 + y % 10 + llevada
        pasos.append((f"{x % 10} + {y % 10}" + (" + 1 que llevas" if llevada else ""), s))
        llevada = s // 10
        x, y, lugar = x // 10, y // 10, lugar + 1
    con = next((i for i, (_, s) in enumerate(pasos) if s >= 10), None)
    if con is None:
        cuentas = [f"{_NOMBRE_LUGAR[i].capitalize()}: {c}" for i, (c, _) in enumerate(pasos)]
        if nivel == 2:
            return ". ".join(cuentas) + "."
        return "En ningún lugar pasas de 9, así que no llevas. " + ". ".join(cuentas) + "."
    operacion, s = pasos[con]
    if nivel == 2:
        return (f"{_NOMBRE_LUGAR[con].capitalize()}: {operacion}. Si pasas de 9, escribe las {_NOMBRE_LUGAR[0]} "
                "y lleva 1." if con == 0 else
                f"Mira las {_NOMBRE_LUGAR[con]}: {operacion}. Si pasas de 9, lleva 1 a las {_NOMBRE_LUGAR[con + 1]}.")
    texto = f"En las {_NOMBRE_LUGAR[con]}, {operacion} = {s}: escribe {s % 10} y lleva 1 a las {_NOMBRE_LUGAR[con + 1]}."
    if con + 1 < len(pasos):
        texto += f" Ahora suma {pasos[con + 1][0]}."
    return texto


def pista_resta_por_columnas(a: int, b: int, nivel: int, en_columnas: bool = True) -> str:
    """Resta lugar por lugar, de derecha a izquierda, pidiendo prestado donde hace falta. Con un 0 en
    medio (305 − 128) la decena primero recibe de la centena y después presta."""
    if nivel == 1:
        return ("Resta columna por columna. " if en_columnas else "Imagina un número debajo del otro. ") \
            + "Empieza por las unidades y sigue hacia la izquierda."
    arriba = [int(c) for c in reversed(str(a))]
    abajo = [b // 10 ** i % 10 for i in range(len(arriba))]
    con = next((i for i, (x, y) in enumerate(zip(arriba, abajo)) if x < y), None)
    if con is None:
        cuentas = ". ".join(f"{_NOMBRE_LUGAR[i].capitalize()}: {x} − {y}" for i, (x, y) in enumerate(zip(arriba, abajo)))
        return cuentas + "." if nivel == 2 else f"En todos los lugares alcanza, así que no pides prestado. {cuentas}."
    x, y = arriba[con], abajo[con]
    presta = next(j for j in range(con + 1, len(arriba)) if arriba[j])
    if nivel == 2:
        texto = f"{_NOMBRE_LUGAR[con].capitalize()}: {x} − {y} no alcanza. "
        if presta == con + 1:
            return texto + f"Pide 1 a las {_NOMBRE_LUGAR[presta]}."
        return texto + f"Las {_NOMBRE_LUGAR[con + 1]} tienen 0: pide primero 1 a las {_NOMBRE_LUGAR[presta]}."
    quedan = [f"las {_NOMBRE_LUGAR[presta]} quedan en {arriba[presta] - 1}"]
    quedan += [f"las {_NOMBRE_LUGAR[j]} en 9" for j in range(presta - 1, con, -1)]
    # 35 − 26 = 9: si el resultado es esa sola cifra, la cuenta se deja sin hacer
    hecha = f" = {x + 10 - y}" if a - b != x + 10 - y else ""
    texto = f"{', '.join(quedan)} y las {_NOMBRE_LUGAR[con]} son {x + 10}: {x + 10} − {y}{hecha}."
    sigue = arriba[con + 1] - 1 if presta == con + 1 else 9
    otra = " (tampoco alcanza: pide otra vez)" if sigue < abajo[con + 1] else ""
    return f"{texto[0].upper()}{texto[1:]} Ahora sigue con {sigue} − {abajo[con + 1]}{otra}."


def pista_cinta(nums: Sequence[int], ops: Sequence[str], nivel: int, falta_signo: bool = False) -> str:
    a, b = nums
    if nivel == 3 and falta_signo:
        return (f"Junta los pedazos de {a} y {b}. ¿Qué signo usamos para juntar?" if ops[0] == SUMA else
                f"A {a} quítale {b}. ¿Qué signo usamos para quitar?")
    if ops[0] == SUMA:
        return {1: "Mira dónde está el signo de pregunta: arriba, en la cinta entera, o en un pedazo.",
                2: "Falta la cinta entera. Para saber cuánto mide, junta los dos pedazos.",
                3: f"Los pedazos son {a} y {b}. Suma {a} + {b}."}[nivel]
    return {1: "Mira dónde está el signo de pregunta: arriba, en la cinta entera, o en un pedazo.",
            2: f"La cinta entera es {a} y ya conoces un pedazo. Quita ese pedazo.",
            3: f"A {a} quítale {b}: {a} − {b}."}[nivel]


def segmentos_asociativa(nums: Sequence[int], parentesis: int) -> tuple[list[Segmento], int]:
    """`29 + (8 + 2) = 29 + _ = _` (parentesis = 1) o `(4 + 6) + 14 = _ + 14 = _` (parentesis = 0).
    Devuelve los segmentos y el valor del paréntesis."""
    x, y, z = (Numero(_dec(n)) for n in nums)
    mas, igual = Simbolo(SUMA), Simbolo("=")
    if parentesis == 0:
        return ([Simbolo("("), x, mas, y, Simbolo(")"), mas, z, igual, RefHueco(HUECO_PASO), mas, z, igual,
                 RefHueco(HUECO_RESULTADO)], nums[0] + nums[1])
    return ([x, mas, Simbolo("("), y, mas, z, Simbolo(")"), igual, x, mas, RefHueco(HUECO_PASO), igual,
             RefHueco(HUECO_RESULTADO)], nums[1] + nums[2])


def _pista_distancia(menor: int, mayor: int, nivel: int) -> str:
    """Niveles 2 y 3 para saber cuánto hay entre dos números lejanos: de 10 en 10 y luego de 1 en 1."""
    decenas, sueltos = divmod(mayor - menor, 10)
    if nivel == 2:
        return f"Cuenta de 10 en 10 desde {menor}, sin pasarte de {mayor}. Levanta un dedo cada vez."
    if sueltos:
        return (f"De 10 en 10 llegas a {menor + 10 * decenas}. Sigue de 1 en 1 hasta {mayor} "
                "y junta las dos cuentas.")
    return f"Cada dedo vale 10. ¿Cuántos dedos levantaste para llegar a {mayor}?"


def pista_naturales(p: ProblemaExpresion, nivel: int) -> str:
    nums, ops, forma = datos_naturales(p)
    r = valor(nums, ops)
    en_columnas = (p.presentacion or {}).get("tipo") == "columnas"
    if not p.modos.mostrar_signo and forma != ANOTAR:
        if len(ops) == 1:
            a, b = nums
            return {
                1: f"Mira el resultado: ¿es más que {a} o menos que {a}?",
                2: (f"{r} es más que {a}. Cuando juntamos o agregamos, tenemos más." if r > a else
                    f"{r} es menos que {a}. Cuando quitamos, tenemos menos."),
                3: (f"Si juntas {a} y {b}, tienes {r}. ¿Qué signo usamos para juntar?" if ops[0] == SUMA else
                    f"Si a {a} le quitas {b}, quedan {r}. ¿Qué signo usamos para quitar?"),
            }[nivel]
        return {
            1: "Prueba los signos uno por uno, de izquierda a derecha.",
            2: f"Tienes que llegar a {r}. Empieza con {nums[0]} y prueba primero a sumar {nums[1]}.",
            3: f"Después del primer signo tienes {parciales(nums, ops)[0]}. Ahora busca el segundo signo.",
        }[nivel]

    if forma in (CINTA, CINTA_SIGNO):
        return pista_cinta(nums, ops, nivel, falta_signo=forma == CINTA_SIGNO)

    if forma in (SEMIRRECTA, ANOTAR):
        salto = p.datos.get("salto", 1)
        a, b = nums
        lado = "derecha" if ops[0] == SUMA else "izquierda"
        if forma == ANOTAR:
            return {
                1: "El punto grande es el número de partida. Las flechas son los saltos.",
                2: f"Los saltos van hacia la {lado}: si avanzan sumamos, si retroceden restamos.",
                3: ("Primero escribe dónde está el punto grande. Después cuenta los saltos "
                    + (f"de {salto} en {salto}." if salto > 1 else "uno por uno.")),
            }[nivel]
        return {
            1: f"Pon el dedo en el {a} de la semirrecta.",
            2: (f"Ahora muévete {b} lugares hacia la {lado}, de {salto} en {salto}." if salto > 1 else
                f"Ahora da {cuenta(b, 'salto', 'saltos')} hacia la {lado}."),
            3: f"Mira el último salto: ¿en qué número cae? Está a la {lado} del {a}.",
        }[nivel]

    if forma == FALTANTE:
        a, b = nums
        if nivel > 1 and abs(r - a) > 10:
            return _pista_distancia(min(a, r), max(a, r), nivel)
        if ops[0] == SUMA:
            return {
                1: f"Tienes {a}. ¿Cuántos más necesitas para llegar a {r}?",
                2: f"Cuenta desde {a} hasta {r} con los dedos.",
                3: f"Cuenta desde {a}: {_contar(a, SUMA, r - a + 1) or r}… ¿cuántos números contaste?",
            }[nivel]
        return {
            1: f"Tenías {a} y te {'quedó' if r == 1 else 'quedaron'} {r}. ¿Cuántos se fueron?",
            2: f"Cuenta hacia atrás desde {a} hasta {r}.",
            3: f"De {r} a {a} hay que contar: {_contar(r, SUMA, a - r + 1) or a}… ¿cuántos son?",
        }[nivel]

    if forma == PASOS:
        a, b = nums
        if ops[0] == SUMA:
            if max(a, b) >= 10:
                dos, uno = (a, b) if a >= 10 else (b, a)
                return {
                    1: f"Separa el {dos} en 10 y {dos - 10}.",
                    2: f"Suma los números pequeños: {dos - 10} + {uno}.",
                    3: "Lo que te dio va en el primer espacio. Después júntalo con el 10.",
                }[nivel]
            grande, otro = (a, b) if a >= b else (b, a)
            falta = 10 - grande
            return {
                1: f"Completa el {grande} hasta 10. ¿Cuánto le falta?",
                2: f"Al {grande} le falta {falta}. Separa el {otro} en {falta} y otro número.",
                3: f"{grande} y {falta} ya forman 10. Al {otro} quítale {falta}: lo que queda se junta con el 10.",
            }[nivel]
        unidades = a - 10
        if unidades >= b:
            return {
                1: f"Separa el {a} en 10 y {unidades}.",
                2: f"Quita {b} {'a la unidad' if unidades == 1 else f'a las {unidades} unidades'}.",
                3: "Lo que queda va en el primer espacio. Después júntalo con el 10.",
            }[nivel]
        return {
            1: f"Separa el {a} en {unidades} y 10.",
            2: f"Quita {b} al 10. ¿Cuánto queda?",
            3: f"Lo que queda del 10 va en el primer espacio. Después júntalo con {unidades}.",
        }[nivel]

    if len(ops) > 1:
        primero = parciales(nums, ops)[0]
        verbo = {SUMA: "suma", RESTA: "resta"}
        return {
            1: "Resuelve de izquierda a derecha: primero los dos primeros números.",
            2: f"Primero {verbo[ops[0]]}: {nums[0]} {ops[0]} {nums[1]}.",
            3: f"{nums[0]} {ops[0]} {nums[1]} = {primero}. Ahora {verbo[ops[1]]} {nums[2]} a {primero}."
               if ops[1] == SUMA else
               f"{nums[0]} {ops[0]} {nums[1]} = {primero}. Ahora a {primero} le restas {nums[2]}.",
        }[nivel]

    a, b = nums
    if ops[0] == SUMA:
        if max(a, b) >= 100 or (max(a, b) >= 10 and lleva(a, b)):
            return pista_por_columnas(a, b, nivel, en_columnas)
        if a >= 10 or b >= 10:
            return {
                1: "Suma las unidades con las unidades y las decenas con las decenas.",
                2: f"Unidades: {a % 10} + {b % 10}. Decenas: {a // 10} + {b // 10}.",
                3: f"Las unidades dan {a % 10 + b % 10} y las decenas {a // 10 + b // 10}. ¿Qué número forman?",
            }[nivel]
        if b == 0:
            return ("El 0 quiere decir que no hay nada.", "Si no agregas nada, ¿cambia la cantidad?",
                    f"Tienes {a} y agregas 0. ¿Cuántos tienes?")[nivel - 1]
        if nivel == 1:
            return f"Sumar es juntar: junta {a} y {b}, y cuenta cuántos hay en total."
        if nivel == 2:
            return f"Empieza en {a} y cuenta {b} más con los dedos."
        intermedios = _contar(a, SUMA, b)
        return (f"Cuenta desde {a}: {intermedios}… ¿qué número sigue?" if intermedios
                else f"¿Qué número viene después del {a}?")
    if a >= 100 or (a >= 20 and pide_prestado(a, b)):
        return pista_resta_por_columnas(a, b, nivel, en_columnas)
    if a >= 10 and b >= 10:
        if pide_prestado(a, b):
            tercera = f"Empieza en {a} y retrocede {b}."
        elif a // 10 == b // 10:
            tercera = "Las decenas son iguales: no queda ninguna. Cuenta solo las unidades que quedan."
        else:
            tercera = (f"{'Queda' if a % 10 - b % 10 == 1 else 'Quedan'} {cuenta(a % 10 - b % 10, 'unidad', 'unidades')} "
                       f"y {cuenta(a // 10 - b // 10, 'decena', 'decenas')}. ¿Qué número forman?")
        return {
            1: "Resta las unidades con las unidades y las decenas con las decenas.",
            2: f"Unidades: {a % 10} − {b % 10}. Decenas: {a // 10} − {b // 10}.",
            3: tercera,
        }[nivel]
    if b == 0:
        return ("El 0 quiere decir que no hay nada.", "Si no quitas nada, ¿cambia la cantidad?",
                f"Tienes {a} y quitas 0. ¿Cuántos quedan?")[nivel - 1]
    if nivel == 1:
        return f"Restar es quitar: tienes {a} y quitas {b}. ¿Cuántos quedan?"
    if nivel == 2:
        return f"Empieza en {a} y cuenta {b} hacia atrás."
    intermedios = _contar(a, RESTA, b)
    return (f"Cuenta hacia atrás desde {a}: {intermedios}… ¿qué número sigue?" if intermedios
            else f"¿Qué número viene antes del {a}?")


# ---------------------------------------------------------------------------
# Pasos de las estrategias del libro (forma "pasos")
# ---------------------------------------------------------------------------

def _diez() -> Numero:
    return Numero(Decimal(10))


def pasos_completar_10(a: int, b: int) -> tuple[int, list[Segmento]]:
    """Sumemos completando a 10: el sumando mayor se completa a 10 con parte del otro.
    9 + 4 = 10 + _ = _ (paso 3); 2 + 9 = _ + 10 = _ (paso 1)."""
    paso = a + b - 10
    if a >= b:
        return paso, [_diez(), Simbolo(SUMA), RefHueco(HUECO_PASO), Simbolo("="), RefHueco(HUECO_RESULTADO)]
    return paso, [RefHueco(HUECO_PASO), Simbolo(SUMA), _diez(), Simbolo("="), RefHueco(HUECO_RESULTADO)]


def pasos_separar_10(a: int, b: int) -> tuple[int, list[Segmento]]:
    """Sumemos un número de 2 cifras y otro de una cifra: 12 + 3 = 10 + _ = _ (paso 5)."""
    paso = a + b - 10
    return paso, [_diez(), Simbolo(SUMA), RefHueco(HUECO_PASO), Simbolo("="), RefHueco(HUECO_RESULTADO)]


def pasos_resta_hasta_19(a: int, b: int) -> tuple[int, list[Segmento]]:
    """Restemos con números hasta 19.
    Sin cruzar la decena (se resta de las unidades): 19 − 7 = 10 + _ = _ (paso 2).
    Cruzando (se resta del 10): 13 − 9 = _ + 3 = _ (paso 1)."""
    u = a - 10
    if u >= b:
        return u - b, [_diez(), Simbolo(SUMA), RefHueco(HUECO_PASO), Simbolo("="), RefHueco(HUECO_RESULTADO)]
    return 10 - b, [RefHueco(HUECO_PASO), Simbolo(SUMA), Numero(Decimal(u)), Simbolo("="),
                    RefHueco(HUECO_RESULTADO)]
