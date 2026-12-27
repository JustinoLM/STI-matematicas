"""
Lo común a las lecciones de numeración con 3 cifras (2.º grado, fase 8a): U1 L1, L2, L4 y L5.

Panamáticas 2.º, unidad 1. Reutiliza las formas de numeracion.py que sirven igual con 3 cifras
(nombre, formar_faltante, secuencia, comparar, leer, ubicar y ordenar) y añade:

| forma                | expresión                                        | datos             |
|----------------------|--------------------------------------------------|-------------------|
| bloques              | placas, barras y cubos · `Hay _`                  | n                 |
| centenas             | `305 = _ centenas, _ decenas y _ unidades`        | n                 |
| componer_centenas    | `3 centenas y 5 unidades = _`                     | n                 |
| formar_partes        | `400, 80 y 3 forman _`                            | n                 |
| descomponer_centenas | `568 = _, _ y _` (500, 60 y 8)                    | n                 |
| equivalencia         | `100 = _ decenas`, `1 centena = _ unidades`…      | n (respuesta), tipo |

Al componer y descomponer no se escriben las partes en cero (como en el libro: 900 y 4 forman 904):
ahí es donde se olvida el 0 intermedio. En "centenas" el 0 sí se pregunta.

Presentación {"tipo": "bloques", "cantidades": [n]}: bloques de base diez (placa de 100, barra de 10,
cubo de 1). Como el conteo de 1.º, son el problema mismo y se dibujan siempre. Los íconos de apoyo
de una cantidad de 100 o más también se dibujan con bloques (en la pantalla).

Semirrecta: tres escalas (ESCALAS), con marcas de 1 en 1, de 10 en 10 o de 100 en 100. El problema
guarda la escala en datos["marcas"], que leen las reglas y las pistas.
"""

from __future__ import annotations

import random
from decimal import Decimal
from typing import Any, Optional, Sequence

from app.nucleo.lecciones.naturales.numeracion import (
    HUECO_DECENA,
    HUECO_DECENAS,
    HUECO_RESULTADO,
    HUECO_UNIDAD,
    HUECO_UNIDADES,
    LEER,
    LETRAS,
    UBICAR,
    GeneradorNumeracion,
    PlanteoNum,
    _hn,
    _n,
    leer,
    presentacion_puntos,
    ubicar,
    ventana_decenas,
)
from app.nucleo.problema import ProblemaExpresion, RefHueco, Segmento, Simbolo, Texto

# Formas
BLOQUES = "bloques"
CENTENAS = "centenas"
COMPONER_CENTENAS = "componer_centenas"
FORMAR_PARTES = "formar_partes"
DESCOMPONER_CENTENAS = "descomponer_centenas"
EQUIVALENCIA = "equivalencia"

# Huecos
HUECO_CENTENAS = "centenas"
HUECO_CENTENA = "centena"

MAXIMO = 999


def cifras(n: int) -> tuple[int, int, int]:
    """305 → (3, 0, 5)."""
    return n // 100, n // 10 % 10, n % 10


def _con_y(partes: Sequence[list[Segmento]]) -> list[Segmento]:
    """Une las partes con "," y una "y" antes de la última: `400 , 80 y 3`."""
    salida: list[Segmento] = []
    for i, parte in enumerate(partes):
        if i:
            salida.append(Texto("y" if i == len(partes) - 1 else ","))
        salida += parte
    return salida


def bloques(n: int) -> PlanteoNum:
    """Bloques de base diez: ¿qué número forman?"""
    return PlanteoNum(
        BLOQUES, [Texto("Hay"), RefHueco(HUECO_RESULTADO)], {HUECO_RESULTADO: _hn(HUECO_RESULTADO, n)},
        {"n": n}, situacion="bloques", presentacion={"tipo": "bloques", "cantidades": [n]},
    )


def centenas_decenas_unidades(n: int) -> PlanteoNum:
    """`305 = _ centenas, _ decenas y _ unidades`."""
    c, d, u = cifras(n)
    segs = [_n(n), Simbolo("="), RefHueco(HUECO_CENTENAS), Texto("centenas,"), RefHueco(HUECO_DECENAS),
            Texto("decenas y"), RefHueco(HUECO_UNIDADES), Texto("unidades")]
    huecos = {HUECO_CENTENAS: _hn(HUECO_CENTENAS, c), HUECO_DECENAS: _hn(HUECO_DECENAS, d),
              HUECO_UNIDADES: _hn(HUECO_UNIDADES, u)}
    return PlanteoNum(CENTENAS, segs, huecos, {"n": n}, situacion="centenas_decenas_unidades",
                      cantidades=[n], iconos=[n])


def componer_centenas(n: int) -> PlanteoNum:
    """`3 centenas y 5 unidades = _` (sin las partes en cero)."""
    nombres = (("centena", "centenas"), ("decena", "decenas"), ("unidad", "unidades"))
    partes = [(k, uno if k == 1 else varios) for k, (uno, varios) in zip(cifras(n), nombres) if k]
    segs: list[Segmento] = []
    for i, (k, palabra) in enumerate(partes):
        resto = len(partes) - 1 - i
        segs += [_n(k), Texto(palabra + ("," if resto > 1 else " y" if resto == 1 else ""))]
    segs += [Simbolo("="), RefHueco(HUECO_RESULTADO)]
    return PlanteoNum(COMPONER_CENTENAS, segs, {HUECO_RESULTADO: _hn(HUECO_RESULTADO, n)}, {"n": n},
                      situacion="componer_centenas", cantidades=list(cifras(n)))


def valores(n: int) -> list[int]:
    """Valor de cada cifra que no es cero: 904 → [900, 4]."""
    c, d, u = cifras(n)
    return [v for v in (100 * c, 10 * d, u) if v]


def formar_partes(n: int) -> PlanteoNum:
    """`400, 80 y 3 forman _`."""
    segs = [*_con_y([[_n(v)] for v in valores(n)]), Texto("forman"), RefHueco(HUECO_RESULTADO)]
    c, d, u = cifras(n)
    return PlanteoNum(FORMAR_PARTES, segs, {HUECO_RESULTADO: _hn(HUECO_RESULTADO, n)}, {"n": n},
                      situacion="formar_partes", cantidades=[100 * c, 10 * d, u])


def descomponer_centenas(n: int) -> PlanteoNum:
    """`568 = _, _ y _` (500, 60 y 8); `904 = _ y _`."""
    c, d, u = cifras(n)
    partes = [(h, v) for h, v in ((HUECO_CENTENA, 100 * c), (HUECO_DECENA, 10 * d), (HUECO_UNIDAD, u)) if v]
    segs = [_n(n), Simbolo("="), *_con_y([[RefHueco(h)] for h, _ in partes])]
    return PlanteoNum(DESCOMPONER_CENTENAS, segs, {h: _hn(h, v) for h, v in partes}, {"n": n},
                      situacion="descomponer_centenas", cantidades=[n], iconos=[n])


# tipo: (segmentos antes del hueco, texto después, respuesta, cantidad que se ve)
_EQUIVALENCIAS: dict[str, tuple[list[Segmento], Optional[str], int, int]] = {
    "cien_en_decenas": ([_n(100), Simbolo("=")], "decenas", 10, 100),
    "diez_decenas": ([_n(10), Texto("decenas"), Simbolo("=")], None, 100, 10),
    "centena_en_decenas": ([_n(1), Texto("centena"), Simbolo("=")], "decenas", 10, 1),
    "centena_en_unidades": ([_n(1), Texto("centena"), Simbolo("=")], "unidades", 100, 1),
}
TIPOS_EQUIVALENCIA = tuple(_EQUIVALENCIAS)


def equivalencia(tipo: str) -> PlanteoNum:
    """`100 = _ decenas`, `10 decenas = _`, `1 centena = _ decenas` o `= _ unidades`."""
    antes, despues, respuesta, visible = _EQUIVALENCIAS[tipo]
    segs = [*antes, RefHueco(HUECO_RESULTADO), *([Texto(despues)] if despues else [])]
    return PlanteoNum(EQUIVALENCIA, segs, {HUECO_RESULTADO: _hn(HUECO_RESULTADO, respuesta)},
                      {"n": respuesta, "tipo": tipo}, situacion=f"equivalencia_{tipo}", cantidades=[visible])


# ─── Semirrecta con 3 cifras ─────────────────────────────────────────────────

# marcas: (cada cuánto se escribe el número, separación mínima entre flechas)
ESCALAS = {1: (10, 3), 10: (100, 30), 100: (100, 100)}


def ventana(valores_: Sequence[int], marcas: int) -> tuple[int, int]:
    """Tramo visible según la escala. Nunca pasa de 999: el 1000 no es de 2.º."""
    if marcas == 100:
        return 0, 900
    if marcas == 10:
        desde, hasta = ventana_decenas([v // 10 for v in valores_])
        return desde * 10, min(hasta * 10, MAXIMO // 10 * 10)
    desde, hasta = ventana_decenas(valores_, maximo=MAXIMO + 1)
    return desde, min(hasta, MAXIMO)


def leer_escala(n: int, marcas: int) -> PlanteoNum:
    """Leer el número de una flecha en una de las tres escalas."""
    desde, hasta = ventana([n], marcas)
    pl = leer(n, desde=desde, hasta=hasta, etiquetas_cada=ESCALAS[marcas][0],
              ocultas=[n] if marcas == 100 else ())
    assert pl.presentacion is not None
    pl.presentacion["marcas_cada"] = marcas
    pl.datos["marcas"] = marcas
    return pl


def ubicar_escala(n: int, distractores: Sequence[int], marcas: int, rng: random.Random) -> PlanteoNum:
    """Elegir entre tres flechas la que señala el n. Con marcas de 100 en 100 los tres números
    señalados no se escriben (si no, bastaría leerlos)."""
    desde, hasta = ventana([n, *distractores], marcas)
    pl = ubicar(n, distractores, desde=desde, hasta=hasta, etiquetas_cada=ESCALAS[marcas][0], rng=rng)
    todos = sorted([n, *distractores])
    pl.presentacion = presentacion_puntos(
        UBICAR, desde=desde, hasta=hasta, etiquetas_cada=ESCALAS[marcas][0], marcas_cada=marcas,
        flechas=list(zip(todos, LETRAS)), ocultas=todos if marcas == 100 else (),
    )
    pl.datos["marcas"] = marcas
    return pl


def separadas(valores_: Sequence[int], marcas: int) -> bool:
    vs = sorted(valores_)
    return all(b - a >= ESCALAS[marcas][1] for a, b in zip(vs, vs[1:]))


# ─── Base ────────────────────────────────────────────────────────────────────

class GeneradorTresCifras(GeneradorNumeracion):
    """Base de las lecciones de numeración hasta 999."""

    # Los errores de escribir por partes pasan de 999 (305 → 3005): son opciones válidas del banco
    MAXIMO_BANCO = 99_999

    def es_valido(self, valor_: Decimal) -> bool:
        return 0 <= valor_ <= self.MAXIMO_BANCO and valor_ == valor_.to_integral_value()

    def coherente(self, problema: ProblemaExpresion) -> bool:
        d, h = problema.datos, problema.huecos
        forma = d["forma"]
        if forma in (BLOQUES, COMPONER_CENTENAS, FORMAR_PARTES):
            return h[HUECO_RESULTADO].correcta == d["n"]
        if forma == EQUIVALENCIA:
            return h[HUECO_RESULTADO].correcta == d["n"] == _EQUIVALENCIAS[d["tipo"]][2]
        if forma == CENTENAS:
            return tuple(int(h[k].correcta) for k in (HUECO_CENTENAS, HUECO_DECENAS, HUECO_UNIDADES)) == cifras(d["n"])
        if forma == DESCOMPONER_CENTENAS:
            return [int(x.correcta) for x in h.values()] == valores(d["n"])
        return super().coherente(problema)

    def pista(self, problema, nivel: int) -> str:
        from app.nucleo.lecciones.naturales.pistas_tres_cifras import pista_tres_cifras
        return pista_tres_cifras(problema, nivel)


def numero_tres_cifras(rng: random.Random, *, con_cero: float, minimo_partes: int = 1) -> int:
    """Número de 101 a 999. `con_cero` es la proporción con un 0 en medio (305) o al final (350);
    `minimo_partes`: cuántas cifras distintas de cero debe tener como mínimo."""
    c = rng.randint(1, 9)
    if rng.random() < con_cero:
        x = rng.randint(1, 9)
        return 100 * c + (x if rng.random() < 0.6 else 10 * x)
    if minimo_partes < 2 and rng.random() < 0.05:
        return 100 * rng.randint(2, 9)
    return 100 * c + 10 * rng.randint(1, 9) + rng.randint(1, 9)


def rango_semirrecta(datos: dict[str, Any], forma: str) -> bool:
    """Rango de leer y ubicar con 3 cifras."""
    m, n = datos["marcas"], datos["n"]
    dentro = 0 <= datos["desde"] <= n <= datos["hasta"] <= MAXIMO and 100 <= n and n % m == 0
    if forma == LEER:
        return dentro and (m == 100 or n % ESCALAS[m][0] != 0)
    vs = list(datos["flechas"].values())
    return (dentro and len(vs) == 3 and n in vs and separadas(vs, m)
            and all(datos["desde"] <= v <= datos["hasta"] for v in vs))
