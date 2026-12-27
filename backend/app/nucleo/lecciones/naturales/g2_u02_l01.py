"""
g2-u02-l01 "Sumemos números hasta de 2 cifras llevando" (2.º grado, unidad 2).

Panamáticas 2.º, U2 L1: llevar a las decenas (34 + 28), con un número de una cifra en cualquier lugar
(37 + 8, 8 + 46), unidades que suman 10 (59 + 21), llevar a las centenas (72 + 53) y llevar dos veces
(48 + 75). Totales hasta 198.

| tipo          | qué es                                    | proporción |
|---------------|-------------------------------------------|------------|
| a_decenas     | dos cifras + dos cifras, llevan las unidades | 35 %    |
| una_cifra     | dos cifras + una cifra, llevan las unidades  | 20 %    |
| unidades_10   | las unidades suman exactamente 10         | 10 %       |
| a_centenas    | solo llevan las decenas                   | 15 %       |
| doble         | llevan las unidades y las decenas         | 10 %       |
| sin_llevar    | para no llevar siempre                    | 10 %       |

- Hueco en medio (`37 + _ = 45`) en la mitad de los de una cifra (10 % del total): se resuelve contando
  hacia adelante. Con dos cifras exigiría restar pidiendo prestado, que llega en la U4.
- En columnas (C, D y U, con recuadros para la llevada) un 65 % de los cálculos con el signo a la vista.
"""

import random

from app.nucleo.lecciones.naturales.comun import (
    CALCULO,
    FALTANTE,
    SUMA,
    GeneradorNaturales,
    Planteo,
)
from app.nucleo.lecciones.naturales.reglas import (
    S_CONFUNDIO,
    S_COPIO,
    S_DECENA,
    S_FALTANTE,
    S_JUNTO_CIFRAS,
    S_RESTO,
    S_UNO_MAS,
    S_UNO_MENOS,
    S_VALOR_POSICIONAL,
)
from app.nucleo.lecciones.naturales.reglas_llevar import (
    PREFERIDAS_LLEVAR,
    REGLAS_LLEVAR,
    columnas_que_llevan,
)
from app.nucleo.modos import ModosProblema


def tipo_de(a: int, b: int) -> str:
    """Tipo de la suma según las columnas que llevan."""
    llevan = columnas_que_llevan(a, b)
    if not llevan:
        return "sin_llevar"
    if min(a, b) < 10:
        return "una_cifra"
    if llevan == [0, 1]:
        return "doble"
    if llevan == [1]:
        return "a_centenas"
    return "unidades_10" if a % 10 + b % 10 == 10 else "a_decenas"


class SumemosLlevando2Cifras(GeneradorNaturales):
    leccion_id = "g2-u02-l01"
    caminos = ("naturales.suma",)
    version = 1

    TIPOS = {"a_decenas": 0.35, "una_cifra": 0.2, "unidades_10": 0.1, "a_centenas": 0.15, "doble": 0.1,
             "sin_llevar": 0.1}
    PROPORCION_FALTANTE_UNA_CIFRA = 0.5
    PROPORCION_COLUMNAS = 0.65
    LUGARES_COLUMNAS = 3
    CON_LLEVADAS = True
    REGLAS = (S_CONFUNDIO, *REGLAS_LLEVAR, S_RESTO, S_FALTANTE, S_VALOR_POSICIONAL, S_UNO_MENOS, S_UNO_MAS,
              S_DECENA, S_JUNTO_CIFRAS, S_COPIO)
    reglas_preferidas = PREFERIDAS_LLEVAR

    def plantear(self, rng: random.Random, modos: ModosProblema) -> Planteo:
        tipo = rng.choices(list(self.TIPOS), weights=list(self.TIPOS.values()))[0]
        while True:
            a = rng.randint(11, 99)
            b = rng.randint(2, 9) if tipo == "una_cifra" else rng.randint(11, 99)
            # 95 + 8 pasa a las centenas: con una cifra el total se queda en 99
            if tipo_de(a, b) == tipo and not (tipo == "una_cifra" and a + b > 99):
                break
        forma = CALCULO
        if tipo == "una_cifra":
            if rng.random() < self.PROPORCION_FALTANTE_UNA_CIFRA:
                forma = FALTANTE
            elif rng.random() < 0.5:
                a, b = b, a
        situacion = None if forma == FALTANTE else rng.choice(("unir_muchos", "agregar_muchos"))
        return Planteo([a, b], [SUMA], forma=forma, situacion=situacion, extra={"tipo": tipo})

    def rango_ok(self, datos) -> bool:
        a, b = datos["numeros"]
        return (datos["operaciones"] == [SUMA] and 2 <= min(a, b) and 11 <= max(a, b) <= 99
                and tipo_de(a, b) == datos["tipo"]
                and (datos["forma"] == CALCULO or (datos["forma"] == FALTANTE and b < 10 and a + b <= 99)))
