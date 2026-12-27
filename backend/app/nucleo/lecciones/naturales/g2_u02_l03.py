"""
g2-u02-l03 "Sumemos números de 3 cifras sin llevar y llevando" (2.º grado, unidad 2).

Panamáticas 2.º, U2 L3: sin llevar (234 + 352, 145 + 23), llevando a las decenas (367 + 425, 234 + 59),
a las centenas (382 + 246), dos veces (247 + 396, 248 + 76) y con números de una cifra (8 + 793).
Totales menores de 1000.

| tipo        | columnas que llevan      | proporción |
|-------------|--------------------------|------------|
| sin_llevar  | ninguna                  | 20 %       |
| a_decenas   | las unidades             | 35 %       |
| a_centenas  | las decenas              | 20 %       |
| doble       | las unidades y las decenas | 25 %     |

- El otro número tiene 3 cifras en un 60 %, 2 cifras en un 28 % y 1 cifra en un 12 % (solo si las
  unidades llevan), en cualquier orden.
- Sin hueco en medio: exigiría restar pidiendo prestado (U4).
- En columnas (C, D y U, con recuadros para la llevada) un 75 % de los cálculos con el signo a la vista.
"""

import random

from app.nucleo.lecciones.naturales.comun import CALCULO, SUMA, GeneradorNaturales, Planteo
from app.nucleo.lecciones.naturales.reglas import (
    S_CONFUNDIO,
    S_COPIO,
    S_DECENA,
    S_RESTO,
    S_UNO_MAS,
    S_UNO_MENOS,
)
from app.nucleo.lecciones.naturales.reglas_llevar import (
    L_CENTENA,
    L_MAL_ALINEADO,
    PREFERIDAS_LLEVAR,
    REGLAS_LLEVAR,
    columnas_que_llevan,
)
from app.nucleo.modos import ModosProblema

LLEVAN = {"sin_llevar": [], "a_decenas": [0], "a_centenas": [1], "doble": [0, 1]}


class SumemosDe3Cifras(GeneradorNaturales):
    leccion_id = "g2-u02-l03"
    caminos = ("naturales.suma",)
    version = 1

    TIPOS = {"sin_llevar": 0.2, "a_decenas": 0.35, "a_centenas": 0.2, "doble": 0.25}
    CIFRAS_DEL_OTRO = {3: 0.6, 2: 0.28, 1: 0.12}
    PROPORCION_COLUMNAS = 0.75
    LUGARES_COLUMNAS = 3
    CON_LLEVADAS = True
    REGLAS = (S_CONFUNDIO, *REGLAS_LLEVAR, L_MAL_ALINEADO, S_RESTO, S_UNO_MENOS, S_UNO_MAS, S_DECENA, L_CENTENA,
              S_COPIO)
    reglas_preferidas = PREFERIDAS_LLEVAR

    def plantear(self, rng: random.Random, modos: ModosProblema) -> Planteo:
        tipo = rng.choices(list(self.TIPOS), weights=list(self.TIPOS.values()))[0]
        k = rng.choices(list(self.CIFRAS_DEL_OTRO), weights=list(self.CIFRAS_DEL_OTRO.values()))[0]
        if k == 1 and 0 not in LLEVAN[tipo]:
            k = 2
        while True:
            a = rng.randint(101, 989)
            b = rng.randint(2 if k == 1 else 10 ** (k - 1) + 1, 10 ** k - 1)
            if a + b <= 999 and columnas_que_llevan(a, b) == LLEVAN[tipo]:
                break
        if rng.random() < 0.4:
            a, b = b, a
        return Planteo([a, b], [SUMA], forma=CALCULO, situacion=rng.choice(("unir_muchos", "agregar_muchos")),
                       extra={"tipo": tipo})

    def rango_ok(self, datos) -> bool:
        a, b = datos["numeros"]
        return (datos["operaciones"] == [SUMA] and datos["forma"] == CALCULO and min(a, b) >= 2
                and 101 <= max(a, b) and a + b <= 999 and columnas_que_llevan(a, b) == LLEVAN[datos["tipo"]])
