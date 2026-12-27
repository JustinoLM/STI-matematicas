"""
Reglas de error de la suma llevando y de las características de la suma (2.º grado, fase 8a).

Todas trabajan columna por columna, así que sirven igual con 2 y con 3 cifras, y tanto en columnas como
en horizontal. Ejemplos con 47 + 38 = 85:
- olvidó llevar → 75 (con dos llevadas, también si olvidó solo una: 48 + 75 → 113 o 23);
- escribió la suma completa de la columna → 715;
- sumó la llevada a la columna equivocada → 76 (a las unidades); en 367 + 425, a las centenas → 882;
- llevó sin que hiciera falta: 23 + 45 → 78;
- alineó mal los números: 234 + 59 → 824 (puso el 59 bajo las centenas).

Características de la suma: `26 + 41 = 41 + _` → repitió el 41, escribió la suma (67) o sumó todo; con
paréntesis, copió un número o dejó uno sin sumar; con el 0, 34 + 0 → 0 o 340.
"""

from __future__ import annotations

import itertools

from app.nucleo.lecciones.naturales.comun import (
    ASOCIATIVA,
    CONMUTATIVA,
    HUECO_FALTANTE,
    HUECO_PASO,
    HUECO_RESULTADO,
    SUMA,
)
from app.nucleo.lecciones.naturales.reglas import _regla

_R = HUECO_RESULTADO


def cifras_columnas(a: int, b: int) -> list[tuple[int, int]]:
    """Pares de cifras de derecha a izquierda: 367 + 25 → [(7, 5), (6, 2), (3, 0)]."""
    pares = []
    while a or b:
        pares.append((a % 10, b % 10))
        a, b = a // 10, b // 10
    return pares


def columnas_que_llevan(a: int, b: int) -> list[int]:
    """Índices de las columnas que llevan (0: unidades): 248 + 76 → [0, 1]."""
    llevada, salida = 0, []
    for i, (x, y) in enumerate(cifras_columnas(a, b)):
        llevada = (x + y + llevada) // 10
        if llevada:
            salida.append(i)
    return salida


def _sumar_olvidando(a: int, b: int, olvidadas: set[int]) -> int:
    """Suma por columnas sin pasar las llevadas de las columnas `olvidadas`."""
    r, llevada, pares = 0, 0, cifras_columnas(a, b)
    for i, (x, y) in enumerate(pares):
        s = x + y + llevada
        r += s % 10 * 10 ** i
        llevada = 0 if i in olvidadas else s // 10
    return r + llevada * 10 ** len(pares)


def olvido_llevar(a: int, b: int) -> list[int]:
    llevan = columnas_que_llevan(a, b)
    casos = [set(c) for k in range(len(llevan), 0, -1) for c in itertools.combinations(llevan, k)]
    # Olvidar solo las llevadas intermedias: en la última columna se suele escribir la suma entera
    ultima = len(cifras_columnas(a, b)) - 1
    casos.sort(key=lambda c: ultima in c)
    return list(dict.fromkeys(_sumar_olvidando(a, b, c) for c in casos))


def suma_completa(a: int, b: int) -> list[int]:
    """47 + 38 → 7 y 15 → 715."""
    if not columnas_que_llevan(a, b):
        return []
    sumas = [x + y for x, y in cifras_columnas(a, b)]
    if all(s < 10 for s in sumas[:-1]):
        return []                      # solo pasa de 9 la última: escribirla completa es lo correcto
    return [int("".join(str(s) for s in reversed(sumas)))]


def llevada_a_otra_columna(a: int, b: int) -> list[int]:
    """La llevada de una columna va a la misma columna o se salta la siguiente."""
    r, n = a + b, len(cifras_columnas(a, b))
    salida = []
    for i in columnas_que_llevan(a, b):
        if i + 1 >= n:
            continue
        for destino in (i, i + 2):
            if destino < n:
                salida.append(r - 10 ** (i + 1) + 10 ** destino)
    return salida


def llevo_sin_necesidad(a: int, b: int) -> list[int]:
    """Suma 1 en una columna a la que no llega ninguna llevada: 23 + 45 → 78."""
    llevan, n = columnas_que_llevan(a, b), len(cifras_columnas(a, b))
    return [a + b + 10 ** (i + 1) for i in range(n - 1) if i not in llevan]


def mal_alineado(a: int, b: int) -> list[int]:
    """234 + 59 → 234 + 590: alineó por la izquierda."""
    la, lb = len(str(a)), len(str(b))
    if la == lb:
        return []
    return [a * 10 ** max(lb - la, 0) + b * 10 ** max(la - lb, 0)]


def _dos(fn):
    return lambda c: fn(*c.nums) if c.dos else []


L_OLVIDO = _regla("naturales.suma.olvido_llevar", "Olvidó sumar la llevada (47 + 38 → 75)", SUMA, (_R,),
                  _dos(olvido_llevar))
L_COMPLETA = _regla("naturales.suma.suma_completa_en_la_columna",
                    "Escribió la suma completa de la columna (47 + 38 → 715)", SUMA, (_R,), _dos(suma_completa))
L_OTRA_COLUMNA = _regla("naturales.suma.llevada_en_otra_columna", "Sumó la llevada en la columna equivocada",
                        SUMA, (_R,), _dos(llevada_a_otra_columna))
L_SIN_NECESIDAD = _regla("naturales.suma.llevo_sin_necesidad", "Llevó sin que hiciera falta (23 + 45 → 78)",
                         SUMA, (_R,), _dos(llevo_sin_necesidad))
L_MAL_ALINEADO = _regla("naturales.suma.mal_alineado", "Alineó mal los números (234 + 59 → 824)", SUMA, (_R,),
                        _dos(mal_alineado))
L_CENTENA = _regla("naturales.suma.error_de_centena", "Se equivocó en las centenas (100 de más o de menos)",
                   SUMA, (_R,), lambda c: [c.r - 100, c.r + 100] if c.r >= 100 else [])

REGLAS_LLEVAR = (L_OLVIDO, L_COMPLETA, L_OTRA_COLUMNA, L_SIN_NECESIDAD)
# El banco lleva al menos uno de estos, si aplica
PREFERIDAS_LLEVAR = frozenset(r.codigo for r in (L_OLVIDO, L_COMPLETA, L_OTRA_COLUMNA, L_SIN_NECESIDAD))


# ─── Características de la suma ──────────────────────────────────────────────

def _omitio_uno(c) -> list[int]:
    return [] if c.dos else [c.r - n for n in c.nums]


def _del_parentesis(c) -> list[int]:
    if c.forma != ASOCIATIVA:
        return []
    i = c.p.datos["parentesis"]
    return [*c.nums[i:i + 2], c.r]


L_REPITIO = _regla("naturales.suma.repitio_el_sumando", "Repitió el número que ya estaba (26 + 41 = 41 + 41)",
                   SUMA, (HUECO_FALTANTE,), lambda c: [c.nums[1]] if c.forma == CONMUTATIVA else [])
L_ESCRIBIO_LA_SUMA = _regla("naturales.suma.escribio_la_suma",
                            "Escribió el resultado en vez del número que falta (26 + 41 = 41 + 67)", SUMA,
                            (HUECO_FALTANTE,), lambda c: [c.r, c.r + c.nums[1]] if c.forma == CONMUTATIVA else [])
L_PARENTESIS = _regla("naturales.suma.parentesis_sin_sumar",
                      "En el paréntesis escribió uno de los números o el total", SUMA, (HUECO_PASO,), _del_parentesis)
L_OMITIO_UNO = _regla("naturales.suma.omitio_un_sumando", "Dejó un número sin sumar", SUMA, (_R,), _omitio_uno)
L_CERO = _regla("naturales.suma.cero_cambia_el_numero", "Pensó que sumar 0 cambia el número (34 + 0 → 0)", SUMA,
                (_R,), lambda c: [0, c.r * 10] if 0 in c.nums else [])
PREFERIDAS_CARACTERISTICAS = frozenset(r.codigo for r in (L_REPITIO, L_ESCRIBIO_LA_SUMA, L_PARENTESIS, L_OMITIO_UNO,
                                                         L_CERO))
