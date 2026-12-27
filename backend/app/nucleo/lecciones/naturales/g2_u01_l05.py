"""
g2-u01-l05 "Comparemos números menores de 1000" (2.º grado, unidad 1).

Panamáticas 2.º, U1 L5: comparar mirando primero las centenas, luego las decenas y luego las
unidades, con <, > e =, y ordenar; y sumar y restar en la semirrecta (clases 5.2 y 5.3; desde la versión 2,
fase 8b).

Comparar y ordenar (70 % de los problemas):
- Comparar (70 %): misma centena y distinta decena 25 %, misma centena y decena 20 %, centenas
  distintas 20 %, las mismas cifras en otro orden (958 y 985) 15 %, iguales 10 % y uno de menos cifras
  (98 y 982) 10 %. Con enunciado en un 30 %.
- Ordenar (30 %): 4 números de 3 cifras, dos de ellos con la misma centena; de menor a mayor en
  un 60 %.

Suma y resta en la semirrecta (30 %), como en 1.º (semirrecta.py): resolver con los saltos dibujados o
anotar la operación que muestran (40 %). El inicio y los saltos caen siempre en una marca, y nada pasa de 999:

| salto | marcas y números     | ejemplo              | proporción |
|-------|----------------------|----------------------|------------|
| 1     | cada 1, números de 10 | 125 + 8, 172 − 9    | 35 %       |
| 10    | cada 10, números de 100 | 110 + 50, 560 − 90 | 40 %       |
| 100   | cada 100             | 200 + 400, 900 − 300 | 25 %       |
"""

import random

from app.nucleo.lecciones.naturales.comun import SUMA
from app.nucleo.lecciones.naturales.mixto import GeneradorMixto
from app.nucleo.lecciones.naturales.numeracion import COMPARAR, ORDENAR, comparar, ordenar
from app.nucleo.lecciones.naturales.reglas import (
    R_CONFUNDIO,
    R_COPIO,
    R_DECENA,
    R_SALTOS,
    R_SALTOS_COMO_UNO,
    R_SEMIRRECTA_REVES,
    R_SUMO,
    R_UNO_MAS,
    R_UNO_MENOS,
    S_CONFUNDIO,
    S_COPIO,
    S_DECENA,
    S_RESTO,
    S_SALTOS,
    S_SALTOS_COMO_UNO,
    S_SEMIRRECTA_REVES,
    S_UNO_MAS,
    S_UNO_MENOS,
)
from app.nucleo.lecciones.naturales.reglas_tres_cifras import REGLAS_COMPARAR_3, REGLAS_ORDENAR_3
from app.nucleo.lecciones.naturales.semirrecta import Semirrecta
from app.nucleo.lecciones.naturales.tres_cifras import GeneradorTresCifras, ventana

LECCION, VERSION = "g2-u01-l05", 2


class _Comparar(GeneradorTresCifras):
    leccion_id = LECCION
    version = VERSION
    FORMAS = {COMPARAR: 0.7, ORDENAR: 0.3}
    TIPOS = {"misma_centena": 0.25, "misma_decena": 0.2, "distintas": 0.2, "mismas_cifras": 0.15, "iguales": 0.1,
             "menos_cifras": 0.1}
    PROPORCION_ENUNCIADO = 0.3
    PROPORCION_ASCENDENTE = 0.6
    REGLAS = (*REGLAS_COMPARAR_3, *REGLAS_ORDENAR_3)

    def par(self, rng: random.Random) -> tuple[int, int]:
        tipo = rng.choices(list(self.TIPOS), weights=list(self.TIPOS.values()))[0]
        c = 100 * rng.randint(1, 9)
        if tipo == "misma_centena":
            d1, d2 = rng.sample(range(10), 2)
            a, b = c + 10 * d1 + rng.randint(0, 9), c + 10 * d2 + rng.randint(0, 9)
        elif tipo == "misma_decena":
            d = c + 10 * rng.randint(0, 9)
            a, b = (d + u for u in rng.sample(range(10), 2))
        elif tipo == "distintas":
            c1, c2 = rng.sample(range(1, 10), 2)
            a, b = 100 * c1 + rng.randint(0, 99), 100 * c2 + rng.randint(0, 99)
        elif tipo == "mismas_cifras":
            x, y, z = rng.sample(range(1, 10), 3)
            a = 100 * x + 10 * y + z
            b = rng.choice((100 * x + 10 * z + y, 100 * y + 10 * x + z))
        elif tipo == "iguales":
            a = b = c + rng.randint(0, 99)
        else:
            a, b = rng.randint(10, 99), c + rng.randint(0, 99)
        return (a, b) if rng.random() < 0.5 else (b, a)

    def forma_comparar(self, rng: random.Random):
        a, b = self.par(rng)
        return comparar(a, b, con_enunciado=rng.random() < self.PROPORCION_ENUNCIADO)

    def forma_ordenar(self, rng: random.Random):
        c = 100 * rng.randint(1, 9)
        numeros = set(rng.sample(range(c, c + 100), 2))
        while len(numeros) < 4:
            numeros.add(rng.randint(100, 999))
        lista = sorted(numeros)
        rng.shuffle(lista)
        return ordenar(lista, rng.random() < self.PROPORCION_ASCENDENTE)

    def rango_ok(self, datos, forma):
        if forma == COMPARAR:
            return (all(10 <= x <= 999 for x in (datos["a"], datos["b"])) and max(datos["a"], datos["b"]) >= 100)
        return forma == ORDENAR and len(datos["numeros"]) == 4 and all(100 <= x <= 999 for x in datos["numeros"])


class _SemirrectaConSaltos(Semirrecta):
    leccion_id = LECCION
    version = VERSION
    MAXIMO = 999
    PESOS_SALTO = {1: 0.35, 10: 0.4, 100: 0.25}
    CUANTOS_SALTOS = {1: (3, 12), 10: (2, 9), 100: (2, 5)}
    MARCAS = {1: 1, 10: 10, 100: 100}
    REGLAS = (S_CONFUNDIO, R_CONFUNDIO, S_SEMIRRECTA_REVES, R_SEMIRRECTA_REVES, S_SALTOS_COMO_UNO, R_SALTOS_COMO_UNO,
              S_SALTOS, R_SALTOS, S_RESTO, R_SUMO, S_UNO_MENOS, S_UNO_MAS, R_UNO_MENOS, R_UNO_MAS, S_DECENA, R_DECENA,
              S_COPIO, R_COPIO)

    def numeros(self, rng: random.Random, op: str) -> tuple[int, int, int]:
        salto = rng.choices(list(self.PESOS_SALTO), weights=list(self.PESOS_SALTO.values()))[0]
        cuantos = rng.randint(*self.CUANTOS_SALTOS[salto])
        b = salto * cuantos
        # El menor de los dos extremos: desde 100, o desde 0 con saltos de 100
        tope = self.MAXIMO // salto - cuantos
        menor = salto * rng.randint(-(-100 // salto) if salto < 100 else 1, tope)
        return (menor if op == SUMA else menor + b), b, salto

    def ventana(self, inicio, llegada, salto):
        if salto == 10:            # 2 centenas bastan, y así cabe el conteo de cada salto (10, 20, 30…)
            desde = min(min(inicio, llegada) // 100 * 100, 800)
            return desde, min(desde + 200, 990), 100
        desde, hasta = ventana([inicio, llegada], self.MARCAS[salto])
        return desde, hasta, 10 if salto == 1 else 100

    def rango_numeros_ok(self, a, b, salto):
        if salto not in self.CUANTOS_SALTOS or a % salto:
            return False
        lo, hi = self.CUANTOS_SALTOS[salto]
        return lo <= b // salto <= hi and a >= 100


class CompararHasta999(GeneradorMixto):
    leccion_id = LECCION
    version = VERSION                      # fase 8b: suma y resta en la semirrecta
    PROPORCION_OPERACIONES = 0.3

    def __init__(self):
        super().__init__(_Comparar(), _SemirrectaConSaltos())
