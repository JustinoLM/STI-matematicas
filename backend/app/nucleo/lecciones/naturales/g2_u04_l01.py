"""
g2-u04-l01 "Restemos números hasta de 2 cifras pidiendo prestado" (2.º grado, unidad 4).

Panamáticas 2.º, U4 L1: dos cifras menos dos cifras (52 − 38), menos una cifra (43 − 7) y decenas
completas (50 − 47, 40 − 4). Siempre se pide prestado una vez; el resultado tiene una o dos cifras.

| tipo         | ejemplo | proporción |
|--------------|---------|------------|
| dos_cifras   | 52 − 38 | 55 %       |
| una_cifra    | 43 − 7  | 20 %       |
| cero_dos     | 50 − 27 | 15 %       |
| cero_una     | 40 − 4  | 10 %       |

- El 0 al final del minuendo sale en un 25 %.
- En columnas (D y U, con el préstamo para anotar) un 65 % de los cálculos con el signo a la vista.
"""

import random

from app.nucleo.lecciones.naturales.reglas_prestamo import columnas_que_piden
from app.nucleo.lecciones.naturales.resta_columnas import RestaEnColumnas

UNA_CIFRA = ("una_cifra", "cero_una")


class RestemosPidiendo2Cifras(RestaEnColumnas):
    leccion_id = "g2-u04-l01"
    version = 1
    TIPOS = {"dos_cifras": 0.55, "una_cifra": 0.2, "cero_dos": 0.15, "cero_una": 0.1}
    PROPORCION_COLUMNAS = 0.65
    LUGARES_COLUMNAS = 2

    def numeros(self, rng: random.Random, tipo: str, detalle) -> tuple[int, int]:
        a = 10 * rng.randint(2, 9) + (0 if tipo.startswith("cero") else rng.randint(1, 8))
        return a, rng.randint(2, 9) if tipo in UNA_CIFRA else rng.randint(11, 89)

    def tipo_ok(self, a: int, b: int, tipo: str) -> bool:
        return (20 <= a <= 99 and columnas_que_piden(a, b) == [0] and (a % 10 == 0) == tipo.startswith("cero")
                and (b < 10) == (tipo in UNA_CIFRA))
