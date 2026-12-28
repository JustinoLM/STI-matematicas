"""
g2-u01-l03 "Preparémonos para la suma y la resta" (2.º grado, unidad 1).

Panamáticas 2.º, U1 L3 (clases 3.1 a 3.7): formar números reagrupando (2 decenas y 16 unidades; 2
centenas, 15 decenas y 8 unidades), cuántas unidades o decenas hay, y sumar y restar decenas y
centenas completas (50 + 80, 150 − 60, 300 + 500). Prepara el llevar y el pedir prestado entre lugares.

Numeración (50 %), con los bloques de base diez sin juntar a la vista:
- reagrupar unidades 25 % y decenas 35 %; cuántas unidades (de 11 a 39) 15 % y cuántas decenas (de 11 a
  49, o 10 decenas en 1 centena) 25 %.

Suma y resta (50 %), con los bloques o las barras de 10 como íconos de apoyo:

| tipo           | ejemplo             | proporción |
|----------------|---------------------|------------|
| suma_decenas   | 60 + 30, 50 + 80    | 35 %       |
| resta_decenas  | 70 − 50, 150 − 60   | 35 %       |
| suma_centenas  | 300 + 500           | 15 %       |
| resta_centenas | 700 − 400           | 15 %       |

Con decenas, un 65 % pasa por el 100 (50 + 80, 150 − 60); los totales llegan a 290 (150 + 90 = 240).
"""

import random

from app.nucleo.lecciones.naturales.comun import (
    CALCULO,
    RESTA,
    SUMA,
    GeneradorNaturales,
    Planteo,
    cuenta,
)
from app.nucleo.lecciones.naturales.mixto import GeneradorMixto
from app.nucleo.lecciones.naturales.numeracion import HUECO_RESULTADO
from app.nucleo.lecciones.naturales.reagrupar import (
    CUANTAS_DECENAS,
    CUANTAS_UNIDADES,
    PREFERIDAS_REAGRUPAR,
    REAGRUPAR,
    REGLAS_REAGRUPAR,
    cuantas_decenas,
    cuantas_unidades,
    pista_reagrupar,
    reagrupar,
    valor_de,
)
from app.nucleo.lecciones.naturales.reglas import (
    R_CONFUNDIO,
    R_COPIO,
    R_DECENA,
    R_MENOR_DEL_MAYOR,
    R_SUMO,
    R_VALOR_POSICIONAL,
    S_CONFUNDIO,
    S_COPIO,
    S_DECENA,
    S_RESTO,
    S_VALOR_POSICIONAL,
    _regla,
)
from app.nucleo.lecciones.naturales.reglas_llevar import L_CENTENA, L_OLVIDO
from app.nucleo.lecciones.naturales.reglas_prestamo import P_CENTENA, P_NO_DESCONTO
from app.nucleo.lecciones.naturales.tres_cifras import GeneradorTresCifras
from app.nucleo.modos import ModosProblema

LECCION, VERSION = "g2-u01-l03", 1


class _Reagrupar(GeneradorTresCifras):
    leccion_id = LECCION
    version = VERSION
    FORMAS = {REAGRUPAR: 0.6, CUANTAS_UNIDADES: 0.15, CUANTAS_DECENAS: 0.25}
    PROPORCION_DE_UNIDADES = 0.42          # de los de reagrupar: 25 % de unidades y 35 % de decenas
    REGLAS = REGLAS_REAGRUPAR
    reglas_preferidas = PREFERIDAS_REAGRUPAR

    def forma_reagrupar(self, rng: random.Random):
        if rng.random() < self.PROPORCION_DE_UNIDADES:
            return reagrupar(0, rng.randint(1, 6), rng.randint(10, 24))
        return reagrupar(rng.randint(1, 6), rng.randint(10, 21), rng.randint(1, 9))

    def forma_cuantas_unidades(self, rng: random.Random):
        return cuantas_unidades(rng.randint(1, 3), rng.randint(1, 9))

    def forma_cuantas_decenas(self, rng: random.Random):
        return cuantas_decenas(rng.randint(1, 4), 0 if rng.random() < 0.15 else rng.randint(1, 9))

    def rango_ok(self, datos, forma):
        c, d, u = datos["partes"]
        if datos["n"] != valor_de(datos["partes"]):
            return False
        if forma == REAGRUPAR:
            return ((c == 0 and 1 <= d <= 6 and 10 <= u <= 24) or (1 <= c <= 6 and 10 <= d <= 21 and 1 <= u <= 9))
        if forma == CUANTAS_UNIDADES:
            return c == 0 and 1 <= d <= 3 and 1 <= u <= 9
        return forma == CUANTAS_DECENAS and 1 <= c <= 4 and 0 <= d <= 9 and u == 0

    def coherente(self, problema):
        n = problema.datos["n"]
        return problema.huecos[HUECO_RESULTADO].correcta == (n // 10 if problema.datos["forma"] == CUANTAS_DECENAS else n)

    def pista(self, problema, nivel: int) -> str:
        return pista_reagrupar(problema.datos, nivel)


def _sin_ceros(c) -> list[int]:
    return [c.r // (100 if all(n % 100 == 0 for n in c.nums) else 10)]


S_SIN_CEROS = _regla("naturales.suma.olvido_los_ceros", "Operó las decenas y olvidó escribir el 0 (50 + 80 → 13)", SUMA,
                     (HUECO_RESULTADO,), _sin_ceros)
R_SIN_CEROS = _regla("naturales.resta.olvido_los_ceros", "Operó las decenas y olvidó escribir el 0 (150 − 60 → 9)",
                     RESTA, (HUECO_RESULTADO,), _sin_ceros)


class _DecenasYCentenas(GeneradorNaturales):
    leccion_id = LECCION
    version = VERSION
    caminos = ("naturales.suma", "naturales.resta")
    TIPOS = {"suma_decenas": 0.35, "resta_decenas": 0.35, "suma_centenas": 0.15, "resta_centenas": 0.15}
    PROPORCION_PASA_100 = 0.65
    paso_cercano = GeneradorNaturales.paso_cercano * 10
    REGLAS = (S_CONFUNDIO, R_CONFUNDIO, S_SIN_CEROS, R_SIN_CEROS, S_RESTO, R_SUMO, L_OLVIDO, R_MENOR_DEL_MAYOR,
              P_NO_DESCONTO, S_VALOR_POSICIONAL, R_VALOR_POSICIONAL, S_DECENA, R_DECENA, L_CENTENA, P_CENTENA, S_COPIO,
              R_COPIO)
    reglas_preferidas = frozenset(r.codigo for r in (S_SIN_CEROS, R_SIN_CEROS, L_OLVIDO, R_MENOR_DEL_MAYOR,
                                                     P_NO_DESCONTO))

    def plantear(self, rng: random.Random, modos: ModosProblema) -> Planteo:
        tipo = rng.choices(list(self.TIPOS), weights=list(self.TIPOS.values()))[0]
        pasa = rng.random() < self.PROPORCION_PASA_100
        while True:
            if tipo.endswith("centenas"):
                a, b = 100 * rng.randint(1, 9), 100 * rng.randint(1, 8)
            elif pasa and tipo == "suma_decenas":
                a, b = 10 * rng.randint(2, 19), 10 * rng.randint(2, 9)
            elif pasa:
                a, b = 10 * rng.randint(11, 18), 10 * rng.randint(2, 9)
            else:
                a, b = 10 * rng.randint(2, 9), 10 * rng.randint(1, 8)
            if self.tipo_ok(a, b, tipo) and (tipo.endswith("centenas") or cambia_de_centena(a, b, tipo) == pasa):
                break
        op = SUMA if tipo.startswith("suma") else RESTA
        situacion = rng.choice(("unir_muchos", "agregar_muchos") if op == SUMA else ("quitar_muchos", "comparar_muchos"))
        return Planteo([a, b], [op], forma=CALCULO, situacion=situacion, extra={"tipo": tipo})

    @staticmethod
    def tipo_ok(a: int, b: int, tipo: str) -> bool:
        r = a + b if tipo.startswith("suma") else a - b
        if tipo.endswith("centenas"):
            return a % 100 == b % 100 == 0 and min(a, b) >= 100 and 100 <= r <= 900
        return (a % 10 == b % 10 == 0 and 20 <= a <= 190 and 10 <= b <= 90 and r >= 10 and a != 100
                and (a < 100 or cambia_de_centena(a, b, tipo)))

    def rango_ok(self, datos) -> bool:
        op = SUMA if datos["tipo"].startswith("suma") else RESTA
        return (datos["forma"] == CALCULO and datos["operaciones"] == [op]
                and self.tipo_ok(*datos["numeros"], datos["tipo"]))

    def pista(self, problema, nivel: int) -> str:
        if not problema.modos.mostrar_signo:
            return super().pista(problema, nivel)
        a, b = problema.datos["numeros"]
        op = problema.datos["operaciones"][0]
        v, nombre = (100, "centenas") if problema.datos["tipo"].endswith("centenas") else (10, "decenas")
        r = (a + b if op == SUMA else a - b) // v
        return {1: f"Piensa en {nombre}: {a} {'es' if a == v else 'son'} {cuenta(a // v, nombre[:-1], nombre)} y {b} "
                   f"{'es' if b == v else 'son'} {b // v}.",
                2: f"{'Suma' if op == SUMA else 'Resta'} las {nombre}: {a // v} {op} {b // v}.",
                3: f"{'Es' if r == 1 else 'Son'} {cuenta(r, nombre[:-1], nombre)}. ¿Qué número es?"}[nivel]


def cambia_de_centena(a: int, b: int, tipo: str) -> bool:
    """50 + 80 = 130 y 150 − 60 = 90 cambian de centena; 60 + 30 no."""
    return (a + b if tipo.startswith("suma") else a - b) // 100 != a // 100


class PreparemonosParaSumarYRestar(GeneradorMixto):
    leccion_id = LECCION
    version = VERSION
    PROPORCION_OPERACIONES = 0.5

    def __init__(self):
        super().__init__(_Reagrupar(), _DecenasYCentenas())
