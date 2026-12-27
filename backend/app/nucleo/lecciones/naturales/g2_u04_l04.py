"""
g2-u04-l04 "Sumemos y restemos con la gráfica de cinta" (2.º grado, unidad 4).

Panamáticas 2.º, U4 L4: una cinta partida en dos, con el total encima; falta el total (se suma) o falta
una de las partes (se resta). Los números son pequeños (totales hasta 20) porque lo que se aprende es a
decidir la operación. El libro no compara dos cintas: esa variante no está.

| falta          | operación           | proporción |
|----------------|---------------------|------------|
| el total       | 9 + 5               | 45 %       |
| la primera parte | 14 − 5            | 25 %       |
| la segunda parte | 14 − 9            | 30 %       |

- "cinta" (55 %): `? = _`; la expresión no muestra la operación, la decide el estudiante.
- "cinta_signo" (45 %): `14 _ 9 = _`; elige el signo y luego el resultado.
- Con el signo oculto por el profesor: `14 _ 9 = 5`, solo el signo.
- Totales de 6 a 20 y partes desde 2. El banco lleva siempre el resultado de la otra operación.
- Las historias van al revés de la operación en parte de los casos, como en el libro: "se llevaron 9 y
  quedan 5, ¿cuántas había?" se suma.
"""

import random

from app.nucleo.lecciones.naturales.comun import (
    CALCULO,
    CINTA,
    CINTA_SIGNO,
    FALTA_PARTE1,
    FALTA_PARTE2,
    FALTA_TOTAL,
    RESTA,
    SUMA,
    GeneradorNaturales,
    Planteo,
    cinta,
)
from app.nucleo.lecciones.naturales.reglas import (
    R_CONFUNDIO,
    R_COPIO,
    R_SUMO,
    R_UNO_MAS,
    R_UNO_MENOS,
    S_CONFUNDIO,
    S_COPIO,
    S_RESTO,
    S_UNO_MAS,
    S_UNO_MENOS,
)
from app.nucleo.modos import ModosProblema

SITUACIONES = {
    FALTA_TOTAL: ("cinta_unir", "cinta_habia"),
    FALTA_PARTE1: ("cinta_antes",),
    FALTA_PARTE2: ("cinta_parte", "cinta_llegaron", "cinta_quedan"),
}


class GraficaDeCinta(GeneradorNaturales):
    leccion_id = "g2-u04-l04"
    caminos = ("naturales.suma", "naturales.resta")
    version = 1
    admite_iconos = False
    FALTA = {FALTA_TOTAL: 0.45, FALTA_PARTE1: 0.25, FALTA_PARTE2: 0.3}
    FORMAS = {CINTA: 0.55, CINTA_SIGNO: 0.45}
    REGLAS = (S_CONFUNDIO, R_CONFUNDIO, S_RESTO, R_SUMO, S_UNO_MENOS, S_UNO_MAS, R_UNO_MENOS, R_UNO_MAS, S_COPIO,
              R_COPIO)
    reglas_preferidas = frozenset((S_RESTO.codigo, R_SUMO.codigo))

    def plantear(self, rng: random.Random, modos: ModosProblema) -> Planteo:
        falta = rng.choices(list(self.FALTA), weights=list(self.FALTA.values()))[0]
        forma = rng.choices(list(self.FORMAS), weights=list(self.FORMAS.values()))[0]
        total = rng.randint(6, 20)
        parte = rng.randint(2, total - 2)
        numeros = [parte, total - parte] if falta == FALTA_TOTAL else [total, parte]
        return Planteo(numeros, [SUMA if falta == FALTA_TOTAL else RESTA], forma=forma,
                       situacion=rng.choice(SITUACIONES[falta]), presentacion=cinta(numeros, falta),
                       extra={"falta": falta})

    def rango_ok(self, datos) -> bool:
        a, b = datos["numeros"]
        falta = datos["falta"]
        total, partes = (a + b, (a, b)) if falta == FALTA_TOTAL else (a, (b, a - b))
        return (datos["operaciones"] == [SUMA if falta == FALTA_TOTAL else RESTA] and 6 <= total <= 20
                and min(partes) >= 2 and datos["forma"] in (CINTA, CINTA_SIGNO, CALCULO))
