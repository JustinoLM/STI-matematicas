"""
Base de las lecciones de resta de 2.º (U4 L1, L2 y L3, fase 8b): dos números, `a − b = _`, con el
resultado como único hueco, en columnas o en horizontal.

Cada lección define TIPOS {nombre: proporción} y `numeros(rng, tipo, detalle)`; `tipo_ok(a, b, tipo)` comprueba
qué columnas piden prestado. En columnas se puede anotar el préstamo tocando las cifras de arriba
(comun.columnas(con_prestamos=True)), pida o no prestado el problema.
"""

import random
from typing import Any

from app.nucleo.lecciones.naturales.comun import CALCULO, RESTA, GeneradorNaturales, Planteo
from app.nucleo.lecciones.naturales.reglas import (
    R_CONFUNDIO,
    R_COPIO,
    R_DECENA,
    R_SUMO,
    R_UNO_MAS,
    R_UNO_MENOS,
)
from app.nucleo.lecciones.naturales.reglas_prestamo import (
    P_CENTENA,
    P_MAL_ALINEADO,
    PREFERIDAS_PRESTAMO,
    REGLAS_PRESTAMO,
)
from app.nucleo.modos import ModosProblema


class RestaEnColumnas(GeneradorNaturales):
    caminos = ("naturales.resta",)
    TIPOS: dict[str, float] = {}
    LUGARES_COLUMNAS = 3
    CON_PRESTAMOS = True
    REGLAS = (R_CONFUNDIO, *REGLAS_PRESTAMO, R_SUMO, P_MAL_ALINEADO, R_UNO_MENOS, R_UNO_MAS, R_DECENA, P_CENTENA,
              R_COPIO)
    reglas_preferidas = PREFERIDAS_PRESTAMO

    def detalle(self, rng: random.Random, tipo: str) -> Any:
        """Lo que se decide una sola vez por problema (cuántas cifras tiene el segundo número, si el
        primero termina en 0), para que repetir hasta encontrar un par válido no cambie las proporciones."""
        return None

    def numeros(self, rng: random.Random, tipo: str, detalle: Any) -> tuple[int, int]:   # pragma: no cover
        """Un par cualquiera; plantear() repite hasta que tipo_ok lo acepte."""
        raise NotImplementedError

    def tipo_ok(self, a: int, b: int, tipo: str) -> bool:   # pragma: no cover
        raise NotImplementedError

    def plantear(self, rng: random.Random, modos: ModosProblema) -> Planteo:
        tipo = rng.choices(list(self.TIPOS), weights=list(self.TIPOS.values()))[0]
        detalle = self.detalle(rng, tipo)
        while True:
            a, b = self.numeros(rng, tipo, detalle)
            if 0 < b < a and self.tipo_ok(a, b, tipo):
                break
        return Planteo([a, b], [RESTA], forma=CALCULO, situacion=rng.choice(("quitar_muchos", "quitar_muchos",
                                                                              "comparar_muchos")),
                       extra={"tipo": tipo})

    def rango_ok(self, datos) -> bool:
        a, b = datos["numeros"]
        return (datos["operaciones"] == [RESTA] and datos["forma"] == CALCULO and 0 < b < a
                and self.tipo_ok(a, b, datos["tipo"]))


def con_cifras(rng: random.Random, k: int) -> int:
    """Un número de k cifras, sin el 1 ni las potencias de 10."""
    return rng.randint(2 if k == 1 else 10 ** (k - 1) + 1, 10 ** k - 1)
