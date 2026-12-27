"""
g2-u04-l02 "Restemos números hasta de 3 cifras sin pedir prestado y pidiendo una vez" (2.º, unidad 4).

Panamáticas 2.º, U4 L2: sin pedir prestado (425 − 3, 435 − 104), pidiendo a las decenas (352 − 134,
640 − 24) y pidiendo a las centenas (325 − 193, 546 − 82).

| tipo          | columna que pide | proporción |
|---------------|------------------|------------|
| sin_pedir     | ninguna          | 25 %       |
| a_decenas     | las unidades     | 45 %       |
| a_centenas    | las decenas      | 30 %       |

- El segundo número tiene 3 cifras en un 55 %, 2 en un 33 % y 1 en un 12 % (al pedir a las centenas,
  nunca 1).
- El 0 al final del minuendo (640 − 24) va aquí, como en el libro: 25 % de los que piden a las decenas.
  El 0 intermedio que presta (407 − 9) es de U4 L3.
- En columnas (C, D y U, con el préstamo para anotar) un 75 % de los cálculos con el signo a la vista.
"""

import random

from app.nucleo.lecciones.naturales.reglas_prestamo import (
    columnas_que_piden,
    desconto_sin_necesidad,
)
from app.nucleo.lecciones.naturales.resta_columnas import RestaEnColumnas, con_cifras

PIDEN = {"sin_pedir": [], "a_decenas": [0], "a_centenas": [1]}


class RestemosPidiendoUnaVez(RestaEnColumnas):
    leccion_id = "g2-u04-l02"
    version = 1
    TIPOS = {"sin_pedir": 0.25, "a_decenas": 0.45, "a_centenas": 0.3}
    CIFRAS_DEL_OTRO = {3: 0.55, 2: 0.33, 1: 0.12}
    PROPORCION_CERO_FINAL = 0.25
    PROPORCION_COLUMNAS = 0.75

    def detalle(self, rng: random.Random, tipo: str) -> tuple[int, bool]:
        """(cifras del segundo número, ¿el primero termina en 0?)"""
        k = rng.choices(list(self.CIFRAS_DEL_OTRO), weights=list(self.CIFRAS_DEL_OTRO.values()))[0]
        return (2 if k == 1 and tipo == "a_centenas" else k,
                tipo == "a_decenas" and rng.random() < self.PROPORCION_CERO_FINAL)

    def numeros(self, rng: random.Random, tipo: str, detalle: tuple[int, bool]) -> tuple[int, int]:
        k, cero = detalle
        a = 100 * rng.randint(1, 9) + 10 * rng.randint(0, 9) + (0 if cero else rng.randint(1, 9))
        return a, con_cifras(rng, k)

    def tipo_ok(self, a: int, b: int, tipo: str) -> bool:
        if not 101 <= a <= 999 or columnas_que_piden(a, b) != PIDEN[tipo]:
            return False
        # Sin préstamo, el único error propio es descontar sin necesidad: tiene que dar un número ≥ 0
        return tipo != "sin_pedir" or any(x >= 0 for x in desconto_sin_necesidad(a, b))
