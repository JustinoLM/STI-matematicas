"""
g2-u07-l02 "Utilicemos la multiplicación" (2.º grado, unidad 7).

Panamáticas 2.º, U7 L2: problemas de grupos iguales, cantidad de veces (una longitud repetida), la propiedad
conmutativa, un grupo más o menos y arreglos que se separan en partes. Usa las tablas del 2 al 9.

- "calculo" (32 %): la situación y `6 × 7 = _`.
- "planteo" (13 %): la situación y `_ × _ = _`, con los huecos rotulados.
- "longitud" (15 %): `4 cm × 3 = _ cm`, con la tira de pedazos iguales.
- "conmutativa" (12 %): `3 × 9 = 9 × _`.
- "un_grupo_mas" (18 %): `8 × 6 = 8 × 5 + _ = _`; la mitad, de menos (`9 × 4 = 9 × 5 − _ = _`).
- "partes" (10 %): `2 × 3 + 2 × 6 = _`, con el arreglo de dos colores; la mitad con distinta altura.

Tablas: del 2 al 5, 30 %; 6, 7, 8 y 9, 15 % cada una (partes no lleva tabla). Los 5 grupos salen siempre entre
los 10 problemas que mira el dominio. El otro factor va de 2 a 10, y la tabla puede ir en cualquier lugar.

Quedan fuera: los puntos en formas irregulares que se cuentan por grupos (5 × 6 en una cruz), buscar todas
las parejas de factores de un número (hay varias respuestas) y unir con líneas los productos iguales.
"""

from __future__ import annotations

from app.nucleo.lecciones.naturales.comun import elegir
from app.nucleo.lecciones.naturales.formas_multiplicacion import (
    CALCULO,
    CONMUTATIVA,
    LONGITUD,
    PARTES,
    PLANTEO,
    SIGNO,
    UN_GRUPO_MAS,
    conmutativa,
    longitud,
    partes,
    planteo,
    producto,
    un_grupo_mas,
)
from app.nucleo.lecciones.naturales.multiplicacion import GeneradorMultiplicacion

BAJAS = "2 a 5"
FACTORES_USO = {2: 0.08, 3: 0.11, 4: 0.11, 5: 0.1, 6: 0.14, 7: 0.14, 8: 0.14, 9: 0.12, 10: 0.06}


class UtilicemosLaMultiplicacion(GeneradorMultiplicacion):
    leccion_id = "g2-u07-l02"
    version = 2
    admite_signo_oculto = True
    admite_iconos = True
    SUMAS_LLEVANDO = True           # por 2.º U4 L1 → U2 L1 → 1.º U5 L2
    ESTRATOS = {BAJAS: 0.3, 6: 0.15, 7: 0.15, 8: 0.15, 9: 0.15, None: 0.1}     # None: partes
    FORMAS = {CALCULO: 0.32, PLANTEO: 0.13, LONGITUD: 0.15, CONMUTATIVA: 0.12, UN_GRUPO_MAS: 0.18}

    def estrato(self, datos):
        tabla = datos.get("tabla")
        return BAJAS if tabla is not None and tabla <= 5 else tabla

    def planteo_de(self, rng, estrato, recientes):
        if estrato is None:
            return self.en_partes(rng)
        tabla = rng.randint(2, 5) if estrato == BAJAS else estrato
        forma = elegir(rng, list(self.FORMAS), list(self.FORMAS.values()))
        otro = self.factor(rng, tabla, recientes, FACTORES_USO)
        while otro == tabla and forma in (CONMUTATIVA, PLANTEO):
            otro = elegir(rng, list(FACTORES_USO), list(FACTORES_USO.values()))
        a, b = (otro, tabla) if rng.random() < 0.5 else (tabla, otro)
        if forma == UN_GRUPO_MAS:
            cambio = rng.choice((1, -1))
            if not 1 <= b - cambio <= 10:
                cambio = -cambio
            return un_grupo_mas(a, b, cambio, tabla=tabla)
        if forma == PLANTEO:
            return planteo(a, b, dibujo=False, tabla=tabla)
        if forma == LONGITUD:
            return longitud(a, b, tabla=tabla)
        if forma == CONMUTATIVA:
            return conmutativa(a, b, tabla=tabla)
        return producto(a, b, tabla=tabla)

    def en_partes(self, rng):
        a1 = rng.randint(2, 5)
        a2 = a1 if rng.random() < 0.5 else rng.choice([x for x in range(2, 6) if x != a1])
        b1 = rng.randint(2, 6)
        b2 = rng.choice([x for x in range(2, 7) if x != b1 and b1 + x <= 10])
        return partes((a1, b1), (a2, b2))

    def rango_ok(self, datos, forma):
        if forma == PARTES:
            ps = datos["partes"]
            return (len(ps) == 2 and all(2 <= a <= 5 and 2 <= b <= 6 for a, b in ps) and sum(b for _, b in ps) <= 10
                    and ps[0][1] != ps[1][1])
        a, b, tabla = datos["en_cada"], datos["grupos"], datos["tabla"]
        if forma == UN_GRUPO_MAS and not (datos["cambio"] in (1, -1) and 1 <= b - datos["cambio"] <= 10):
            return False
        return (forma in self.FORMAS or forma == SIGNO) and 2 <= tabla <= 9 and tabla in (a, b) \
            and all(2 <= x <= 10 for x in (a, b))
