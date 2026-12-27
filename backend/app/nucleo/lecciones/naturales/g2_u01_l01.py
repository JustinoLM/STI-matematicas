"""
g2-u01-l01 "Analicemos el número 100" (2.º grado, unidad 1).

Panamáticas 2.º, U1 L1: 100 es 1 centena, 10 decenas o 100 unidades; completar a 100; los números
de 101 a 200 con bloques, por su nombre, por centenas y decenas, y en secuencia.

- Bloques (25 %): números de 100 a 200, con un tercio de 101 a 109 (el 0 en medio).
- Completar a 100 (20 %): `70 y _ forman 100`; decenas completas en un 60 %, múltiplos de 5 en un
  20 % y del 91 al 99 en un 20 %. El hueco va primero en un 30 %.
- Nombre (15 %): "ciento cinco".
- Componer (15 %): `1 centena y 3 decenas = _`.
- Secuencia (15 %): de 1 en 1 o de 10 en 10, entre 100 y 200; hacia atrás en un 40 %.
- Equivalencias (10 %): `100 = _ decenas`, `10 decenas = _`, `1 centena = _ decenas` o `_ unidades`.
"""

import random

from app.nucleo.lecciones.naturales.numeracion import (
    FORMAR_FALTANTE,
    NOMBRE,
    SECUENCIA,
    formar,
    huecos_secuencia,
    nombre,
    secuencia,
    terminos,
)
from app.nucleo.lecciones.naturales.reglas_tres_cifras import (
    EQUIVALENCIA_MAL,
    PREFERIDAS_VALOR_POSICIONAL,
    REGLAS_COMPLETAR,
    REGLAS_DE_MAS,
    REGLAS_ESCRIBIR,
    REGLAS_SECUENCIA_3,
)
from app.nucleo.lecciones.naturales.tres_cifras import (
    BLOQUES,
    COMPONER_CENTENAS,
    EQUIVALENCIA,
    TIPOS_EQUIVALENCIA,
    GeneradorTresCifras,
    bloques,
    componer_centenas,
    equivalencia,
)


class ElNumero100(GeneradorTresCifras):
    leccion_id = "g2-u01-l01"
    version = 1
    FORMAS = {BLOQUES: 0.25, FORMAR_FALTANTE: 0.2, NOMBRE: 0.15, COMPONER_CENTENAS: 0.15, SECUENCIA: 0.15,
              EQUIVALENCIA: 0.1}
    PROPORCION_CERO_EN_MEDIO = 0.33
    PROPORCION_REGRESIVA = 0.4
    REGLAS = (EQUIVALENCIA_MAL, *REGLAS_COMPLETAR, *REGLAS_ESCRIBIR, *REGLAS_SECUENCIA_3, *REGLAS_DE_MAS)
    reglas_preferidas = PREFERIDAS_VALOR_POSICIONAL

    def numero(self, rng: random.Random, minimo: int = 100) -> int:
        if rng.random() < self.PROPORCION_CERO_EN_MEDIO:
            return rng.randint(101, 109)
        x = rng.random()
        if x < 0.1:
            return 200
        if x < 0.2 and minimo <= 100:
            return 100
        if x < 0.45:
            return 100 + 10 * rng.randint(1, 9)
        return rng.randint(111, 199)

    def forma_bloques(self, rng):
        return bloques(self.numero(rng))

    def forma_nombre(self, rng):
        return nombre(self.numero(rng))

    def forma_componer_centenas(self, rng):
        n = self.numero(rng, minimo=101)
        return componer_centenas(n if n % 100 else 100 + rng.randint(1, 9) * rng.choice((1, 10)))

    def forma_formar_faltante(self, rng):
        x = rng.random()
        a = (10 * rng.randint(1, 9) if x < 0.6 else 5 * rng.randrange(11, 20, 2) if x < 0.8 else rng.randint(91, 99))
        if rng.random() < 0.3:
            return formar(100 - a, a, falta=0)
        return formar(a, 100 - a, falta=1)

    def forma_secuencia(self, rng):
        largo = 5
        salto = rng.choice((1, 10))
        inicio = rng.randint(100, 196) if salto == 1 else 10 * rng.randint(10, 16)
        if rng.random() < self.PROPORCION_REGRESIVA:
            inicio, salto = inicio + salto * (largo - 1), -salto
        return secuencia(inicio, salto, largo, huecos_secuencia(rng, largo))

    def forma_equivalencia(self, rng):
        return equivalencia(rng.choice(TIPOS_EQUIVALENCIA))

    def rango_ok(self, datos, forma):
        if forma in (BLOQUES, NOMBRE):
            return 100 <= datos["n"] <= 200
        if forma == COMPONER_CENTENAS:
            return 101 <= datos["n"] <= 199
        if forma == FORMAR_FALTANTE:
            return sum(datos["numeros"]) == 100 and min(datos["numeros"]) >= 1
        if forma == SECUENCIA:
            return abs(datos["salto"]) in (1, 10) and all(100 <= t <= 200 for t in terminos(datos))
        return forma == EQUIVALENCIA and datos["tipo"] in TIPOS_EQUIVALENCIA
