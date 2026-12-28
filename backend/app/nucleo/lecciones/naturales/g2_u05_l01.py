"""
g2-u05-l01 "Conozcamos la multiplicación" (2.º grado, unidad 5).

Panamáticas 2.º, U5 L1: grupos con la misma cantidad, cuántos hay en cada uno, cuántos grupos son y el
total; la suma de sumandos iguales y su paso a multiplicación. Siempre con los grupos dibujados: todavía no
hay que saberse las tablas.

- "describir" (20 %): cuántos en cada grupo y cuántos grupos (dos huecos rotulados).
- "suma_repetida" (25 %): `3 + 3 + 3 + 3 = _`.
- "paso" (25 %): `3 + 3 + 3 + 3 = 3 × _`.
- "planteo" (30 %): `_ × _ = _`, con los huecos rotulados.

De 2 a 8 en cada grupo, de 2 a 6 grupos y hasta 30 en total. Las 4 formas salen siempre entre los 10
problemas que mira el dominio, y no se repite un producto reciente.
"""

from __future__ import annotations

from app.nucleo.lecciones.naturales.formas_multiplicacion import (
    DESCRIBIR,
    PASO,
    PLANTEO,
    SUMA_REPETIDA,
    cabe_en_recipientes,
    describir,
    paso,
    planteo,
    suma_repetida,
)
from app.nucleo.lecciones.naturales.multiplicacion import GeneradorMultiplicacion

PARES_DE_NUMEROS = tuple((a, b) for a in range(2, 9) for b in range(2, 7) if cabe_en_recipientes(a, b))


class ConozcamosLaMultiplicacion(GeneradorMultiplicacion):
    leccion_id = "g2-u05-l01"
    version = 1
    ESTRATOS = {DESCRIBIR: 0.2, SUMA_REPETIDA: 0.25, PASO: 0.25, PLANTEO: 0.3}

    def estrato(self, datos):
        return datos.get("forma")

    def planteo_de(self, rng, estrato, recientes):
        usados = {(d.get("en_cada"), d.get("grupos")) for d in recientes.datos}
        # Con 4 grupos de 4 no se ve si cambió el orden
        a, b = rng.choice([x for x in PARES_DE_NUMEROS
                           if x not in usados and (x[0] != x[1] or estrato not in (DESCRIBIR, PLANTEO))])
        if estrato == PLANTEO:
            return planteo(a, b, dibujo=True)
        return {DESCRIBIR: describir, SUMA_REPETIDA: suma_repetida, PASO: paso}[estrato](a, b)

    def rango_ok(self, datos, forma):
        return forma in self.ESTRATOS and (datos["en_cada"], datos["grupos"]) in PARES_DE_NUMEROS
