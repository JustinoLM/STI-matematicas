"""
g2-u04-l03 "Restemos números hasta de 3 cifras pidiendo prestado 2 veces" (2.º grado, unidad 4).

Panamáticas 2.º, U4 L3: pedir a las decenas y a las centenas (462 − 179, 351 − 86, 530 − 65) y el 0
intermedio (407 − 9, 500 − 48, 804 − 346), en el que el préstamo pasa por dos columnas.

| tipo             | ejemplo             | proporción |
|------------------|---------------------|------------|
| doble            | 462 − 179, 530 − 65 | 60 %       |
| cero_intermedio  | 305 − 128, 407 − 9  | 40 %       |

- El segundo número tiene 3 cifras en un 55 %, 2 en un 30 % y 1 en un 15 %; con 1 cifra solo se pide dos
  veces si hay un 0 en medio, así que en "doble" pasa a 2.
- El primer número termina en 0 en un 20 % (530 − 65, 500 − 48).
- En columnas (C, D y U, con el préstamo para anotar) un 80 % de los cálculos con el signo a la vista.
"""

import random

from app.nucleo.lecciones.naturales.reglas_prestamo import columnas_que_piden, tiene_cero_intermedio
from app.nucleo.lecciones.naturales.resta_columnas import RestaEnColumnas, con_cifras


class RestemosPidiendoDosVeces(RestaEnColumnas):
    leccion_id = "g2-u04-l03"
    version = 1
    TIPOS = {"doble": 0.6, "cero_intermedio": 0.4}
    CIFRAS_DEL_OTRO = {3: 0.55, 2: 0.3, 1: 0.15}
    PROPORCION_CERO_FINAL = 0.2
    PROPORCION_COLUMNAS = 0.8

    def detalle(self, rng: random.Random, tipo: str) -> tuple[int, bool]:
        """(cifras del segundo número, ¿el primero termina en 0?)"""
        k = rng.choices(list(self.CIFRAS_DEL_OTRO), weights=list(self.CIFRAS_DEL_OTRO.values()))[0]
        return 2 if k == 1 and tipo == "doble" else k, rng.random() < self.PROPORCION_CERO_FINAL

    def numeros(self, rng: random.Random, tipo: str, detalle: tuple[int, bool]) -> tuple[int, int]:
        k, cero = detalle
        d = 0 if tipo == "cero_intermedio" else rng.randint(1, 9)
        return 100 * rng.randint(1, 9) + 10 * d + (0 if cero else rng.randint(1, 8)), con_cifras(rng, k)

    def tipo_ok(self, a: int, b: int, tipo: str) -> bool:
        return (100 <= a <= 999 and columnas_que_piden(a, b) == [0, 1]
                and tiene_cero_intermedio(a, b) == (tipo == "cero_intermedio"))
