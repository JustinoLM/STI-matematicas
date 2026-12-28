"""
Reparto equilibrado de lo que junta una lección (fase 8c). Lógica pura.

Una lección como "tablas del 6, 7, 8, 9 y 10" se domina con el 80 % de los últimos 10 problemas. Si cada
problema sortea la tabla a ciegas, un estudiante puede dominarla sin haber visto alguna. Aquí la tabla (el
"estrato") se elige mirando los problemas recientes: sigue siendo al azar y con pesos, pero se descartan
las elecciones que impedirían que **todos los estratos aparezcan en cualquier ventana de `ventana`
problemas seguidos**. Como el dominio mira justo esa ventana, no hay forma de dominar sin verlos todos.

Cada estrato tiene un plazo: en cuántos problemas, contando el que se va a crear, tiene que salir. Una
elección se admite si después los demás todavía caben, uno por problema, antes de su plazo.
"""

import random
from dataclasses import dataclass
from typing import Any, Hashable, Mapping, Optional, Sequence


@dataclass(frozen=True)
class Recientes:
    """`datos` de los problemas anteriores del estudiante en la lección, del más viejo al más nuevo, y
    cuántos mira el dominio."""
    datos: tuple[dict[str, Any], ...] = ()
    ventana: int = 10


SIN_RECIENTES = Recientes()


def plazos(estratos: Sequence[Hashable], vistos: Sequence[Optional[Hashable]], ventana: int) -> dict[Hashable, int]:
    """En cuántos problemas tiene que salir cada estrato (1: en este mismo)."""
    salida = {}
    n = len(vistos)
    for e in estratos:
        hace = next((k for k in range(1, min(n, ventana) + 1) if vistos[-k] == e), None)
        salida[e] = ventana + 1 - hace if hace is not None else max(1, ventana - n)
    return salida


def _caben(restantes: Sequence[int]) -> bool:
    return all(plazo >= i for i, plazo in enumerate(sorted(restantes), start=1))


def elegir_equilibrado(
    rng: random.Random,
    pesos: Mapping[Optional[Hashable], float],
    vistos: Sequence[Optional[Hashable]],
    ventana: int,
) -> Optional[Hashable]:
    """Un estrato al azar según `pesos`, entre los que dejan a los demás salir a tiempo. La clave None es
    "un problema sin estrato" (pares e impares, por ejemplo): también ocupa un lugar en la ventana."""
    estratos = [e for e in pesos if e is not None]
    d = plazos(estratos, vistos, ventana)
    posibles = [c for c in pesos if pesos[c] > 0 and _caben([d[e] - 1 for e in estratos if e != c])]
    if not posibles:        # más estratos que lugares, o una ventana más corta que antes: el más atrasado
        menor = min(d.values())
        posibles = [e for e in estratos if d[e] == menor]
    return rng.choices(posibles, weights=[pesos[c] for c in posibles])[0]
