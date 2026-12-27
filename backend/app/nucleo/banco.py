"""
Banco de opciones para arrastrar (docs/DISENO_MODULAR.md, sección 1 → Formas de respuesta).

- Entre 3 y 4 opciones, todas distintas, una sola correcta, siempre números completos.
- Las incorrectas salen de las reglas de error del camino (se eligen al azar entre las que
  dan valores distintos y válidos). Si no alcanzan, se completa con números cercanos a la
  respuesta correcta (±1, ±2… en pasos de `paso`), nunca inválidos para la lección.
- `preferidas`: códigos de los errores propios de la lección (olvidar la llevada, el 0 intermedio…);
  si alguno da una opción válida, al menos una de las incorrectas sale de ellos.
- En un hueco de cantidad con unidades cada opción es la cantidad completa (13 cm 9 mm).
- Cada opción guarda la regla de la que salió: elegirla ya indica el tipo de error.
"""

import random
from decimal import Decimal
from typing import Any, Callable, Collection, Optional, Sequence

from app.nucleo.problema import OpcionBanco, OpcionCantidad

MIN_OPCIONES = 3
MAX_OPCIONES = 4
_MAX_PASOS_CERCANOS = 1000


def _elegir(
    correcta: Any,
    distractores: Sequence[tuple[str, Any]],
    cantidad: int,
    rng: random.Random,
    es_valido: Callable[[Any], bool],
    vecinos: Callable[[int], list],
    preferidas: Collection[str],
) -> list[tuple[Any, Optional[str]]]:
    """Opciones (valor, regla) ya mezcladas; `vecinos(k)` da los valores a distancia k de la correcta."""
    if not MIN_OPCIONES <= cantidad <= MAX_OPCIONES:
        raise ValueError(f"El banco lleva entre {MIN_OPCIONES} y {MAX_OPCIONES} opciones")
    if not es_valido(correcta):
        raise ValueError(f"La respuesta correcta {correcta} no es válida para la lección")

    # Distractores de las reglas: sin repetir valor (gana la primera regla) y válidos
    por_valor: dict[Any, str] = {}
    for codigo, valor in distractores:
        if valor != correcta and valor not in por_valor and es_valido(valor):
            por_valor[valor] = codigo
    faltan = cantidad - 1
    elegidos: list[tuple[Any, Optional[str]]] = []
    propias = [(v, c) for v, c in por_valor.items() if c in preferidas]
    if propias:
        elegidos.append(rng.choice(propias))
        del por_valor[elegidos[0][0]]
    elegidos += rng.sample(list(por_valor.items()), min(faltan - len(elegidos), len(por_valor)))

    # Valores cercanos si las reglas no alcanzan
    usados = {correcta} | {v for v, _ in elegidos}
    k = 1
    while len(elegidos) < faltan:
        if k > _MAX_PASOS_CERCANOS:
            raise ValueError(f"No hay suficientes valores válidos cerca de {correcta}")
        cercanos = vecinos(k)
        rng.shuffle(cercanos)
        for v in cercanos:
            if len(elegidos) < faltan and v not in usados and es_valido(v):
                elegidos.append((v, None))
                usados.add(v)
        k += 1

    opciones: list[tuple[Any, Optional[str]]] = [(correcta, None), *elegidos]
    rng.shuffle(opciones)
    return opciones


def armar_banco(
    correcta: Decimal,
    distractores: Sequence[tuple[str, Decimal]],
    cantidad: int,
    rng: random.Random,
    es_valido: Callable[[Decimal], bool],
    paso: Decimal = Decimal(1),
    preferidas: Collection[str] = (),
) -> list[OpcionBanco]:
    return [OpcionBanco(v, regla) for v, regla in _elegir(
        correcta, distractores, cantidad, rng, es_valido,
        lambda k: [correcta + paso * k, correcta - paso * k], preferidas)]


def armar_banco_cantidad(
    correcta: tuple[Decimal, ...],
    distractores: Sequence[tuple[str, tuple[Decimal, ...]]],
    cantidad: int,
    rng: random.Random,
    es_valido: Callable[[Decimal], bool],
    preferidas: Collection[str] = (),
) -> list[OpcionCantidad]:
    """Banco de cantidades completas con sus unidades (13 cm 9 mm): se arrastra una sola ficha. Las
    cercanas cambian el valor de una sola unidad."""
    def vecinos(k: int) -> list[tuple[Decimal, ...]]:
        return [(*correcta[:i], v + s * k, *correcta[i + 1:]) for i, v in enumerate(correcta) for s in (1, -1)]
    return [OpcionCantidad(v, regla) for v, regla in _elegir(
        correcta, distractores, cantidad, rng, lambda c: all(es_valido(v) for v in c), vecinos, preferidas)]
