"""
g2-u07-l01 "Conozcamos las tablas de multiplicar del 6, 7, 8, 9 y 10" (2.º grado, unidad 7).

Panamáticas 2.º, U7 L1: las tablas del 6 al 9, la del 1, la del 10 y la multiplicación por 0 (canastas
vacías, o ninguna canasta).

- "calculo" (55 %): `7 × 8 = _`; con íconos, los grupos dibujados si caben (los productos por 0, siempre).
- "faltante" (18 %): `7 × _ = 56`.
- "arreglo" (15 %): lo mismo con filas y columnas, hasta 10 × 10.
- "semirrecta" (12 %): saltos iguales desde el 0, hasta 100.

Tablas: 7 y 8, 19 % cada una; 6, 17 %; 9, 15 %; 10, 1 y 0, 10 % cada una. Las 7 salen siempre entre los 10
problemas que mira el dominio. Las del 1 y el 0 salen en los dos órdenes (1 × 6 y 6 × 1; 0 × 3 son 3 grupos
vacíos y 3 × 0, ningún grupo de 3). El 0 solo va en "calculo", y 0 × 0 no sale: todos los errores dan 0.
"""

from __future__ import annotations

from app.nucleo.lecciones.naturales.formas_multiplicacion import (
    ARREGLO,
    CALCULO,
    FALTANTE,
    SEMIRRECTA,
    SIGNO,
)
from app.nucleo.lecciones.naturales.multiplicacion import FACTORES, GeneradorTablas

SIN_FORMAS = {CALCULO: 1.0}


class TablasDel6Al10(GeneradorTablas):
    leccion_id = "g2-u07-l01"
    version = 2
    TABLAS = {6: 0.17, 7: 0.19, 8: 0.19, 9: 0.15, 10: 0.1, 1: 0.1, 0: 0.1}
    ESTRATOS = TABLAS
    FORMAS = {CALCULO: 0.55, FALTANTE: 0.18, ARREGLO: 0.15, SEMIRRECTA: 0.12}

    def formas_de(self, tabla):
        return SIN_FORMAS if tabla == 0 else self.FORMAS

    def factores(self, rng, tabla, forma, recientes):
        otro = self.factor(rng, tabla, recientes)
        return (otro, tabla) if tabla in (0, 1) and rng.random() < 0.5 else (tabla, otro)

    def rango_ok(self, datos, forma):
        a, b, tabla = datos["en_cada"], datos["grupos"], datos["tabla"]
        if tabla not in self.TABLAS or tabla not in (a, b) or (tabla > 1 and a != tabla):
            return False
        otro = b if a == tabla else a
        return forma in (SIGNO, *self.formas_de(tabla)) and otro in FACTORES
