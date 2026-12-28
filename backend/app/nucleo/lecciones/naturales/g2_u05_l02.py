"""
g2-u05-l02 "Conozcamos las tablas de multiplicar del 2 al 5" (2.º grado, unidad 5).

Panamáticas 2.º, U5 L2: las tablas en el orden 2, 5, 3 y 4, hasta × 10, con arreglos de puntos (cada columna
es un grupo) y contando de cuánto en cuánto; al final, pares e impares, y doble, triple, cuádruple y quíntuple.

- "calculo" (45 %): `3 × 7 = _`; con íconos, los grupos dibujados si caben.
- "semirrecta" (17 %): lo mismo con saltos de 2, 3, 4 y 5 desde el 0.
- "arreglo" (12 %): lo mismo con filas y columnas.
- "faltante" (11 %): `3 × _ = 12`.
- "doble" (7 %): `El triple de 4 es _` (4 × 3); el doble llega hasta el de 10 y los demás hasta el de 5.
- "pares" (8 %): `26 es _`, del 2 al 99 (3 cifras se aprende en otra rama).

Tablas: 2 y 5, 20 % cada una; 3 y 4, 26 % (pares e impares no lleva tabla). Las 4 salen siempre entre los 10
problemas que mira el dominio; tras un factor de 5 o menos, la siguiente vez la tabla sale con uno alto.
"""

from __future__ import annotations

from app.nucleo.lecciones.naturales.formas_multiplicacion import (
    ARREGLO,
    CALCULO,
    DOBLE,
    FALTANTE,
    PARES,
    SEMIRRECTA,
    SIGNO,
    pares,
)
from app.nucleo.lecciones.naturales.multiplicacion import GeneradorTablas


class TablasDel2Al5(GeneradorTablas):
    leccion_id = "g2-u05-l02"
    version = 2
    TABLAS = (2, 5, 3, 4)
    ESTRATOS = {2: 0.2, 5: 0.2, 3: 0.26, 4: 0.26, None: 0.08}      # None: pares e impares
    FORMAS = {CALCULO: 0.45, SEMIRRECTA: 0.17, ARREGLO: 0.12, FALTANTE: 0.11, DOBLE: 0.07}

    def factores(self, rng, tabla, forma, recientes):
        if forma == DOBLE:
            return rng.randint(2, 10 if tabla == 2 else 5), tabla
        return super().factores(rng, tabla, forma, recientes)

    def sin_tabla(self, rng, recientes):
        usados = {d.get("n") for d in recientes.datos}
        # La mitad con decenas y unidades de distinta paridad (36, 52): hay que mirar las unidades
        distinta = rng.random() < 0.5
        return pares(rng.choice([n for n in range(2, 100) if n not in usados
                                 and (n >= 10 and n // 10 % 2 != n % 2) == distinta]))

    def rango_ok(self, datos, forma):
        if forma == PARES:
            return 2 <= datos["n"] <= 99
        a, b, tabla = datos["en_cada"], datos["grupos"], datos["tabla"]
        if forma == DOBLE:
            return b == tabla and tabla in self.TABLAS and 2 <= a <= (10 if b == 2 else 5)
        return (forma in self.FORMAS or forma == SIGNO) and a == tabla in self.TABLAS and 1 <= b <= 10
