"""
g2-u01-l04 "Usemos la semirrecta numérica con números de 3 cifras" (2.º grado, unidad 1).

Panamáticas 2.º, U1 L4: leer el número que señala una flecha, encontrar el que falta contando de 1
en 1, de 2, 5, 10, 20 y 100, hacia adelante y hacia atrás, y cruzar la centena (199, 200).

- Leer (35 %) y ubicar con flechas A, B y C (25 %), en tres escalas: marcas de 10 en 10 con números
  cada 100 (50 %), marcas de 1 en 1 con números cada 10 (30 %) y marcas de 100 en 100 (20 %). La
  semirrecta nunca pasa de 999.
- Secuencia (40 %): saltos de 1 (20 %), 2 (10 %), 5 (15 %), 10 (25 %), 20 (10 %) y 100 (20 %); hacia
  atrás en un 35 %. De 1 en 1 siempre cruza una decena, y la mitad de las veces una centena.
"""

import random

from app.nucleo.lecciones.naturales.numeracion import (
    LEER,
    SECUENCIA,
    UBICAR,
    huecos_secuencia,
    secuencia,
    terminos,
)
from app.nucleo.lecciones.naturales.reglas_tres_cifras import (
    PREFERIDAS_VALOR_POSICIONAL,
    REGLAS_SECUENCIA_3,
    REGLAS_SEMIRRECTA_3,
    UNO_MAS,
    UNO_MENOS,
    posiciones_erroneas_3,
)
from app.nucleo.lecciones.naturales.tres_cifras import (
    ESCALAS,
    GeneradorTresCifras,
    leer_escala,
    rango_semirrecta,
    separadas,
    ubicar_escala,
)


class SemirrectaHasta999(GeneradorTresCifras):
    leccion_id = "g2-u01-l04"
    version = 1
    FORMAS = {LEER: 0.35, UBICAR: 0.25, SECUENCIA: 0.4}
    PESOS_ESCALA = {10: 0.5, 1: 0.3, 100: 0.2}
    SALTOS = {1: 0.2, 2: 0.1, 5: 0.15, 10: 0.25, 20: 0.1, 100: 0.2}
    PROPORCION_REGRESIVA = 0.35
    REGLAS = (*REGLAS_SEMIRRECTA_3, *REGLAS_SECUENCIA_3, UNO_MENOS, UNO_MAS)
    reglas_preferidas = PREFERIDAS_VALOR_POSICIONAL

    def escala(self, rng: random.Random) -> int:
        return rng.choices(list(self.PESOS_ESCALA), weights=list(self.PESOS_ESCALA.values()))[0]

    @staticmethod
    def numero(rng: random.Random, marcas: int) -> int:
        """Un número en una marca que no lleva escrito su número."""
        if marcas == 100:
            return 100 * rng.randint(1, 8)
        while True:
            n = marcas * rng.randint(100 // marcas, 998 // marcas)
            if n % ESCALAS[marcas][0]:
                return n

    def forma_leer(self, rng: random.Random):
        marcas = self.escala(rng)
        return leer_escala(self.numero(rng, marcas), marcas)

    def forma_ubicar(self, rng: random.Random):
        marcas = self.escala(rng)
        n = self.numero(rng, marcas)
        tope = 900 if marcas == 100 else 999
        candidatos = [x for x in posiciones_erroneas_3(n, marcas) if x <= tope]
        rng.shuffle(candidatos)
        minima = ESCALAS[marcas][1]
        cercanos = [n + s * k * marcas for k in range(minima // marcas, 9) for s in (1, -1)]
        elegidas: list[int] = []
        for x in [*candidatos, *cercanos]:
            if len(elegidas) < 2 and 100 <= x <= tope and separadas([n, *elegidas, x], marcas):
                elegidas.append(x)
        return ubicar_escala(n, elegidas, marcas, rng)

    def forma_secuencia(self, rng: random.Random):
        largo = 5
        salto = rng.choices(list(self.SALTOS), weights=list(self.SALTOS.values()))[0]
        ancho = salto * (largo - 1)
        if salto == 1:
            corte = 100 * rng.randint(2, 9) if rng.random() < 0.5 else 10 * rng.randint(11, 99)
            inicio = corte - rng.randint(1, 3)
        elif salto == 100:
            inicio = rng.randint(1, 5) * 100 + 10 * rng.choice((0, 0, rng.randint(1, 9)))
        else:
            inicio = salto * rng.randint(-(-100 // salto), (999 - ancho) // salto)
        if rng.random() < self.PROPORCION_REGRESIVA:
            inicio, salto = inicio + ancho, -salto
        return secuencia(inicio, salto, largo, huecos_secuencia(rng, largo))

    def rango_ok(self, datos, forma):
        if forma == SECUENCIA:
            return abs(datos["salto"]) in self.SALTOS and all(100 <= t <= 999 for t in terminos(datos))
        return forma in (LEER, UBICAR) and rango_semirrecta(datos, forma)
