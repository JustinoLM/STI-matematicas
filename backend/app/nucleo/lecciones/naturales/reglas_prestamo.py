"""
Reglas de error de la resta pidiendo prestado (2.º grado, U4, fase 8b).

Como las de llevar, trabajan columna por columna y sirven con 2 y con 3 cifras, en columnas y en
horizontal. Ejemplos con 52 − 38 = 14 (y con 305 − 128 = 177 para el 0 intermedio):
- restó la cifra menor de la mayor en cada columna → 26 (naturales.resta.menor_del_mayor, en reglas.py);
- pidió prestado y no descontó → 24 (con dos préstamos, también si no descontó solo uno: 462 − 179 →
  393, 293 o 383);
- descontó sin necesidad: 58 − 23 → 25; 352 − 134 → 118;
- se equivocó con el 0 intermedio: el 0 quedó en 10 y no en 9 (→ 187), o 0 − 2 → 2 (→ 227 o 127);
- 0 menos un número da 0: 640 − 24 → 620;
- alineó mal los números: 857 − 16 → 697 (puso el 16 bajo las centenas);
- sumó en vez de restar.
"""

from __future__ import annotations

import itertools

from app.nucleo.lecciones.naturales.comun import HUECO_RESULTADO, RESTA
from app.nucleo.lecciones.naturales.reglas import R_MENOR_DEL_MAYOR, _regla
from app.nucleo.lecciones.naturales.reglas_llevar import cifras_columnas

_R = HUECO_RESULTADO


def columnas_que_piden(a: int, b: int) -> list[int]:
    """Índices de las columnas que piden prestado (0: unidades): 462 − 179 → [0, 1]. Con un 0 en medio la
    decena también pide: 407 − 9 → [0, 1]."""
    debe, salida = 0, []
    for i, (x, y) in enumerate(cifras_columnas(a, b)):
        debe = int(x - debe < y)
        if debe:
            salida.append(i)
    return salida


def _restar_sin_descontar(a: int, b: int, olvidadas: set[int]) -> int:
    """Resta por columnas sin descontar el 1 que prestó la columna siguiente a cada una de `olvidadas`."""
    r, debe = 0, 0
    for i, (x, y) in enumerate(cifras_columnas(a, b)):
        d = x - debe - y
        debe = int(d < 0)
        r += (d + 10 * debe) * 10 ** i
        if i in olvidadas:
            debe = 0
    return r


def no_desconto(a: int, b: int) -> list[int]:
    piden = columnas_que_piden(a, b)
    casos = [set(c) for k in range(len(piden), 0, -1) for c in itertools.combinations(piden, k)]
    return list(dict.fromkeys(_restar_sin_descontar(a, b, c) for c in casos))


def desconto_sin_necesidad(a: int, b: int) -> list[int]:
    """Quita 1 en una columna a la que nadie le pidió: 58 − 23 → 25."""
    piden = columnas_que_piden(a, b)
    return [a - b - 10 ** (i + 1) for i in range(len(str(a)) - 1) if i not in piden]


def tiene_cero_intermedio(a: int, b: int) -> bool:
    """El 0 de las decenas tiene que prestar a las unidades: 305 − 128, 407 − 9."""
    return a >= 100 and a // 10 % 10 == 0 and a % 10 < b % 10


def cero_intermedio(a: int, b: int) -> list[int]:
    """305 − 128 → 187 (el 0 quedó en 10), 227 y 127 (0 − 2 → 2, sin pedir o pidiendo a la centena),
    107 y 207 (0 − 2 → 0)."""
    if not tiene_cero_intermedio(a, b):
        return []
    u, d, c = a % 10 + 10 - b % 10, b // 10 % 10, a // 100 - b // 100
    salida = [100 * (c - 1) + 10 * (10 - d) + u] if d else []
    salida += [100 * k + 10 * x + u for x in dict.fromkeys((d, 0)) for k in (c, c - 1) if k >= 0]
    return [x for x in salida if x != a - b]          # 607 − 199: 9 − 9 también da 0


def cero_menos_numero(a: int, b: int) -> list[int]:
    """0 − 4 → 0: 640 − 24 → 620. Las demás columnas, bien o restando la menor de la mayor."""
    pares = cifras_columnas(a, b)
    if not any(x == 0 and y for x, y in pares):
        return []
    return [sum((0 if x == 0 else abs(x - y)) * 10 ** i for i, (x, y) in enumerate(pares))]


def mal_alineado(a: int, b: int) -> list[int]:
    """857 − 16 → 857 − 160: alineó por la izquierda."""
    k = len(str(a)) - len(str(b))
    return [a - b * 10 ** k] if k > 0 else []


def _dos(fn):
    return lambda c: fn(*c.nums) if c.dos else []


P_NO_DESCONTO = _regla("naturales.resta.no_desconto_el_prestamo",
                       "Pidió prestado pero no descontó el 1 (52 − 38 → 24)", RESTA, (_R,), _dos(no_desconto))
P_SIN_NECESIDAD = _regla("naturales.resta.desconto_sin_necesidad",
                         "Descontó 1 sin que hiciera falta (58 − 23 → 25)", RESTA, (_R,), _dos(desconto_sin_necesidad))
P_CERO_INTERMEDIO = _regla("naturales.resta.cero_intermedio",
                           "Se equivocó con el 0 de en medio al pedir prestado (305 − 128 → 187)", RESTA, (_R,),
                           _dos(cero_intermedio))
P_CERO_MENOS = _regla("naturales.resta.cero_menos_numero", "Pensó que 0 menos un número es 0 (640 − 24 → 620)",
                      RESTA, (_R,), _dos(cero_menos_numero))
P_MAL_ALINEADO = _regla("naturales.resta.mal_alineado", "Alineó mal los números (857 − 16 → 697)", RESTA, (_R,),
                        _dos(mal_alineado))
P_CENTENA = _regla("naturales.resta.error_de_centena", "Se equivocó en las centenas (100 de más o de menos)", RESTA,
                   (_R,), lambda c: [c.r - 100, c.r + 100] if c.nums[0] >= 100 else [])

REGLAS_PRESTAMO = (P_CERO_INTERMEDIO, R_MENOR_DEL_MAYOR, P_CERO_MENOS, P_NO_DESCONTO, P_SIN_NECESIDAD)
# El banco lleva al menos uno de estos, si aplica
PREFERIDAS_PRESTAMO = frozenset(r.codigo for r in REGLAS_PRESTAMO)
