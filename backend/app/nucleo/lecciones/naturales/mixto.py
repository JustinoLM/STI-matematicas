"""
Lecciones que mezclan numeración con suma y resta (2.º grado, U1 L3 y L5, fase 8b).

Numeración y operaciones tienen bases distintas (GeneradorNumeracion y GeneradorNaturales): otras formas,
otras reglas de error y otras pistas. GeneradorMixto junta un generador de cada una para la misma
lección, elige cuál usa cada problema y, para corregir, lo reconoce por la forma guardada en sus datos.
Los problemas guardados antes de que la lección fuera mixta son de numeración y se corrigen igual.
"""

import random
from typing import Any

from app.nucleo.generador import GeneradorLeccion
from app.nucleo.lecciones.naturales.comun import (
    ANOTAR,
    CALCULO,
    SEMIRRECTA,
    GeneradorNaturales,
    Planteo,
)
from app.nucleo.lecciones.naturales.numeracion import GeneradorNumeracion
from app.nucleo.modos import ModosProblema
from app.nucleo.problema import Problema

FORMAS_DE_OPERACIONES = (CALCULO, SEMIRRECTA, ANOTAR)


class GeneradorMixto(GeneradorLeccion):
    caminos = ("naturales.numeracion", "naturales.suma", "naturales.resta")
    admite_signo_oculto = True             # solo cambia los problemas de suma y resta
    PROPORCION_OPERACIONES: float = 0.5

    def __init__(self, numeracion: GeneradorNumeracion, operaciones: GeneradorNaturales):
        for parte in (numeracion, operaciones):
            if (parte.leccion_id, parte.version) != (self.leccion_id, self.version):
                raise ValueError(f"{self.leccion_id}: las dos partes deben ser de la misma lección y versión")
        self.numeracion, self.operaciones = numeracion, operaciones
        self.admite_iconos = numeracion.admite_iconos or operaciones.admite_iconos

    def parte(self, problema: Problema) -> GeneradorLeccion:
        return self.operaciones if problema.datos.get("forma") in FORMAS_DE_OPERACIONES else self.numeracion

    def generar(self, rng: random.Random, modos: ModosProblema) -> Problema:
        de_operaciones = rng.random() < self.PROPORCION_OPERACIONES
        return (self.operaciones if de_operaciones else self.numeracion).generar(rng, modos)

    def _armar(self, planteo: Any, modos: ModosProblema, rng: random.Random) -> Problema:
        return (self.operaciones if isinstance(planteo, Planteo) else self.numeracion)._armar(planteo, modos, rng)

    def reglas_error(self):
        return (*self.numeracion.reglas_error(), *self.operaciones.reglas_error())

    # Lo que depende del problema lo hace la parte que lo generó

    def banco(self, problema, hueco_id, cantidad, rng):
        return self.parte(problema).banco(problema, hueco_id, cantidad, rng)

    def clasificar_error(self, problema, hueco_id, valor):
        return self.parte(problema).clasificar_error(problema, hueco_id, valor)

    def en_rango(self, problema: Problema) -> bool:
        return self.parte(problema).en_rango(problema)

    def pista(self, problema: Problema, nivel: int) -> str:
        return self.parte(problema).pista(problema, nivel)
