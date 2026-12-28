"""
g2-u02-l02 "Reconozcamos características de la suma" (2.º grado, unidad 2).

Panamáticas 2.º, U2 L2: cambiar el orden no cambia el total (26 + 41 = 41 + 26) y sumar primero lo que
está entre paréntesis para formar decenas completas (29 + (8 + 2), (4 + 6) + 14, 7 + 16 + 3). El 0 no
aparece en esta lección del libro de 2.º (sí en la guía de 1.º): se incluye en una parte pequeña.

- Conmutativa (35 %): `26 + 41 = 41 + _`.
- Asociativa (40 %): `29 + (8 + 2) = 29 + _ = _` o `(4 + 6) + 14 = _ + 14 = _`; el paréntesis siempre
  forma una decena completa.
- Tres números sin paréntesis (15 %): `7 + 16 + 3 = _`, con dos números que forman una decena completa.
- El 0 (10 %): `34 + 0 = _` o `0 + 34 = _`.
- Totales hasta 99. Con el signo oculto se pregunta el signo de la suma de dos o tres números.
"""

import random

from app.nucleo.lecciones.naturales.comun import (
    ASOCIATIVA,
    CALCULO,
    CONMUTATIVA,
    SUMA,
    GeneradorNaturales,
    Planteo,
)
from app.nucleo.lecciones.naturales.reglas import (
    S_CONFUNDIO,
    S_COPIO,
    S_DECENA,
    S_RESTO,
    S_UNO_MAS,
    S_UNO_MENOS,
)
from app.nucleo.lecciones.naturales.reglas_llevar import (
    L_CERO,
    L_ESCRIBIO_LA_SUMA,
    L_OLVIDO,
    L_OMITIO_UNO,
    L_PARENTESIS,
    L_REPITIO,
    PREFERIDAS_CARACTERISTICAS,
)
from app.nucleo.modos import ModosProblema

TRES = "tres"
CERO = "cero"


def _par_de_decena(rng: random.Random, maximo: int) -> tuple[int, int]:
    """Dos números que forman una decena completa: 8 y 2, 7 y 23."""
    decena = 10 * rng.randint(1, maximo // 10)
    while True:
        x = rng.randint(1, decena - 1)
        if x % 10:
            return x, decena - x


class CaracteristicasDeLaSuma(GeneradorNaturales):
    leccion_id = "g2-u02-l02"
    caminos = ("naturales.suma",)
    version = 1
    admite_iconos = False        # lo que se aprende está en la expresión (orden y paréntesis), no en contar

    TIPOS = {CONMUTATIVA: 0.35, ASOCIATIVA: 0.4, TRES: 0.15, CERO: 0.1}
    REGLAS = (S_CONFUNDIO, L_CERO, L_REPITIO, L_ESCRIBIO_LA_SUMA, L_PARENTESIS, L_OMITIO_UNO, L_OLVIDO, S_RESTO,
              S_UNO_MENOS, S_UNO_MAS, S_DECENA, S_COPIO)
    reglas_preferidas = PREFERIDAS_CARACTERISTICAS

    def plantear(self, rng: random.Random, modos: ModosProblema) -> Planteo:
        tipo = rng.choices(list(self.TIPOS), weights=list(self.TIPOS.values()))[0]
        if tipo == CERO and not modos.mostrar_signo:
            tipo = CONMUTATIVA           # `34 _ 0 = 34` vale con + y con −
        extra = {"tipo": tipo}
        if tipo == CERO:
            n = rng.randint(10, 99)
            nums = [n, 0] if rng.random() < 0.6 else [0, n]
            return Planteo(nums, [SUMA], situacion="sumar_cero", extra=extra)
        if tipo == CONMUTATIVA:
            while True:
                a, b = rng.randint(3, 80), rng.randint(3, 80)
                if a != b and max(a, b) >= 10 and a + b <= 99:
                    break
            # Con el signo oculto queda `26 _ 41 = 67`: la historia de cambiar el orden no aplica
            situacion = "conmutativa" if modos.mostrar_signo else "unir_muchos"
            return Planteo([a, b], [SUMA], forma=CONMUTATIVA, situacion=situacion, extra=extra)
        x, y = _par_de_decena(rng, 50)
        z = rng.choice([k for k in range(3, 100 - x - y) if k % 10])
        if tipo == TRES:
            nums = rng.choice(([x, z, y], [x, y, z], [z, x, y]))
            return Planteo(nums, [SUMA, SUMA], situacion="unir_tres", extra=extra)
        parentesis = rng.randrange(2)
        nums = [x, y, z] if parentesis == 0 else [z, x, y]
        return Planteo(nums, [SUMA, SUMA], forma=ASOCIATIVA, situacion="unir_tres",
                       extra={**extra, "parentesis": parentesis})

    def rango_ok(self, datos) -> bool:
        nums, tipo = datos["numeros"], datos["tipo"]
        if set(datos["operaciones"]) != {SUMA} or sum(nums) > 99:
            return False
        if tipo == CERO:
            return len(nums) == 2 and 0 in nums and sum(nums) >= 10 and datos["forma"] == CALCULO
        if min(nums) < 1:
            return False
        if tipo == CONMUTATIVA:
            return len(nums) == 2 and nums[0] != nums[1]
        if tipo == ASOCIATIVA:
            i = datos["parentesis"]
            return len(nums) == 3 and sum(nums[i:i + 2]) % 10 == 0
        a, b, c = nums
        return tipo == TRES and any(s % 10 == 0 for s in (a + b, a + c, b + c))

    def pista(self, problema, nivel: int) -> str:
        d = problema.datos
        nums, tipo = d["numeros"], d["tipo"]
        if not problema.modos.mostrar_signo:
            return super().pista(problema, nivel)
        if tipo == CONMUTATIVA:
            a, b = nums
            return {1: "Si cambias el orden de los números, el total no cambia.",
                    2: "Mira los dos lados del signo =. Deben tener los mismos números.",
                    3: f"A la izquierda están el {a} y el {b}. A la derecha ya está el {b}."}[nivel]
        if tipo == CERO:
            n = sum(nums)
            return {1: "El 0 quiere decir que no hay nada.",
                    2: "Si no agregas nada, ¿cambia la cantidad?",
                    3: f"Tienes {n} y agregas 0. ¿Cuántos tienes?"}[nivel]
        if tipo == ASOCIATIVA:
            i = d["parentesis"]
            x, y = nums[i:i + 2]
            z = nums[2] if i == 0 else nums[0]
            return {1: "Suma primero lo que está entre paréntesis.",
                    2: f"Primero {x} + {y}: forman una decena completa.",
                    3: f"Escribe la decena que formaron {x} y {y}. Después súmale {z}."}[nivel]
        a, b, c = nums
        x, y, z = next(t for t in ((a, b, c), (a, c, b), (b, c, a)) if (t[0] + t[1]) % 10 == 0)
        return {1: "Puedes sumar en el orden que quieras. Busca dos números que formen una decena completa.",
                2: f"Prueba primero con {x} y {y}.",
                3: f"{x} + {y} = {x + y}. Ahora suma {z}."}[nivel]
