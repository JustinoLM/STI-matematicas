"""
g2-u01-l05 "Comparemos números menores de 1000" (2.º grado, unidad 1).

Panamáticas 2.º, U1 L5: comparar mirando primero las centenas, luego las decenas y luego las
unidades, con <, > e =, y ordenar. Fuera: las sumas y restas en la semirrecta de esa lección (clases
5.2 y 5.3), que se practican en las lecciones de suma y resta.

- Comparar (70 %): misma centena y distinta decena 25 %, misma centena y decena 20 %, centenas
  distintas 20 %, las mismas cifras en otro orden (958 y 985) 15 %, iguales 10 % y uno de menos cifras
  (98 y 982) 10 %. Con enunciado en un 30 %.
- Ordenar (30 %): 4 números de 3 cifras, dos de ellos con la misma centena; de menor a mayor en
  un 60 %.
"""

import random

from app.nucleo.lecciones.naturales.numeracion import COMPARAR, ORDENAR, comparar, ordenar
from app.nucleo.lecciones.naturales.reglas_tres_cifras import REGLAS_COMPARAR_3, REGLAS_ORDENAR_3
from app.nucleo.lecciones.naturales.tres_cifras import GeneradorTresCifras


class CompararHasta999(GeneradorTresCifras):
    leccion_id = "g2-u01-l05"
    version = 1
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
