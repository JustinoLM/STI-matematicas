"""
Formas y dibujos de las lecciones de multiplicación (camino naturales.multiplicacion, 2.º grado, fase 8c).

Convención del libro, en todo: **cantidad en cada grupo × cantidad de grupos**. 3 grupos de 8 son 8 × 3.
En los datos del problema `en_cada` es el primer factor y `grupos` el segundo; `tabla` es la tabla que
practica (la del 6 es 6 × 1, 6 × 2…) y sirve para repartirlas.

Formas (cada lección elige las suyas):
- calculo `6 × 7 = _`; semirrecta y arreglo, lo mismo con su dibujo; signo `6 _ 7 = 42`;
- signo_suma `6 _ 7 = 13` (fase 8d): con el signo oculto, una suma entre las multiplicaciones, para que la
  respuesta no sea siempre ×; faltante `6 × _ = 42`; planteo `_ × _ = _` con los huecos rotulados;
- describir (cuántos en cada grupo y cuántos grupos), suma_repetida `3 + 3 + 3 = _` y paso
  `3 + 3 + 3 = 3 × _` (U5 L1);
- pares `26 es _` y doble "El triple de 4 es _" (U5 L2);
- longitud `4 cm × 3 = _ cm`, conmutativa `3 × 9 = 9 × _`, un_grupo_mas `8 × 6 = 8 × 5 + _ = _` (o de
  menos) y partes `2 × 3 + 2 × 6 = _` (U7 L2).

Dibujos (presentacion):
- grupos: recipientes con sus objetos. Límite: 6 grupos, 10 en cada uno y 30 en total; vacíos, hasta 10.
- arreglo: filas y columnas de puntos, hasta 10 × 10. Cada **columna** es un grupo, como en el libro.
- semirrecta desde 0, con saltos iguales, hasta 100.
- tira: un pedazo repetido.
Pasado el límite de los recipientes, `calculo` no lleva dibujo: quedan las pistas y las otras formas.
"""

from __future__ import annotations

from typing import Any, Optional, Sequence

from app.nucleo.lecciones.naturales.comun import (
    HUECO_FALTANTE,
    HUECO_OPERADOR,
    HUECO_PASO,
    HUECO_RESULTADO,
    OPCION_RESTA,
    OPCION_SUMA,
    RESTA,
    SUMA,
    semirrecta,
)
from app.nucleo.lecciones.naturales.numeracion import PlanteoNum, _hn, _n
from app.nucleo.problema import HuecoOpcion, Opcion, RefHueco, Segmento, Simbolo, Texto

CAMINO = "naturales.multiplicacion"
POR = "×"

# Formas
CALCULO = "calculo"
SIGNO = "signo"
SIGNO_SUMA = "signo_suma"
SEMIRRECTA = "semirrecta"
ARREGLO = "arreglo"
FALTANTE = "faltante"
PLANTEO = "planteo"
DESCRIBIR = "describir"
SUMA_REPETIDA = "suma_repetida"
PASO = "paso"
PARES = "pares"
DOBLE = "doble"
LONGITUD = "longitud"
CONMUTATIVA = "conmutativa"
UN_GRUPO_MAS = "un_grupo_mas"
PARTES = "partes"

# Huecos (además de resultado, faltante, paso y operador)
HUECO_EN_CADA = "en_cada"
HUECO_GRUPOS = "grupos"
HUECO_PARIDAD = "paridad"

ROTULOS = {HUECO_EN_CADA: "en cada grupo", HUECO_GRUPOS: "grupos", HUECO_RESULTADO: "en total"}

OPCION_POR = Opcion("por", POR)
OPCIONES_SIGNO = (OPCION_SUMA, OPCION_RESTA, OPCION_POR)
OPCION_PAR = Opcion("par", "par")
OPCION_IMPAR = Opcion("impar", "impar")
OPCIONES_PARIDAD = (OPCION_PAR, OPCION_IMPAR)

VECES = {2: "doble", 3: "triple", 4: "cuádruple", 5: "quíntuple"}

# Límite de los recipientes dibujados
MAX_GRUPOS = 6
MAX_EN_CADA = 10
MAX_TOTAL = 30
MAX_VACIOS = 10


# ─── Dibujos ─────────────────────────────────────────────────────────────────

def cabe_en_recipientes(en_cada: int, grupos: int) -> bool:
    if en_cada == 0:
        return grupos <= MAX_VACIOS
    return grupos <= MAX_GRUPOS and en_cada <= MAX_EN_CADA and en_cada * grupos <= MAX_TOTAL


def dibujo_grupos(en_cada: int, grupos: int, rotulos: Sequence[str] = ()) -> dict[str, Any]:
    if not cabe_en_recipientes(en_cada, grupos):
        raise ValueError(f"{grupos} grupos de {en_cada} no caben dibujados")
    return {"tipo": "grupos", "en_cada": en_cada, "grupos": grupos, **_rotulos(rotulos)}


def _rotulos(huecos: Sequence[str]) -> dict[str, Any]:
    return {"rotulos": {h: ROTULOS[h] for h in huecos}} if huecos else {}


def dibujo_arreglo(partes: Sequence[tuple[int, int]]) -> dict[str, Any]:
    """Cada parte es (filas, columnas); las columnas son los grupos."""
    if max(a for a, _ in partes) > 10 or sum(b for _, b in partes) > 10 or min(min(x) for x in partes) < 1:
        raise ValueError("El arreglo llega hasta 10 × 10")
    return {"tipo": "arreglo", "partes": [{"en_cada": a, "grupos": b} for a, b in partes]}


def dibujo_saltos(en_cada: int, grupos: int) -> dict[str, Any]:
    """Saltos iguales desde el 0. Sobre cada salto va cuántos van (`conteo`), no hasta dónde llega."""
    total = en_cada * grupos
    hasta = min(100, max(20, (total // 10 + 1) * 10))
    return {**semirrecta(0, SUMA, total, en_cada, desde=0, hasta=hasta, etiquetas_cada=1 if hasta <= 20 else 10,
                         mostrar_llegada=False), "conteo": "saltos"}


# ─── Planteos ────────────────────────────────────────────────────────────────

def _datos(a: int, b: int, tabla: Optional[int]) -> dict[str, Any]:
    return {"en_cada": a, "grupos": b, "tabla": tabla}


def _por(a: int, b: int) -> list[Segmento]:
    return [_n(a), Simbolo(POR), _n(b)]


def _igual_a(hueco: str) -> list[Segmento]:
    return [Simbolo("="), RefHueco(hueco)]


def producto(a: int, b: int, forma: str = CALCULO, *, tabla: Optional[int] = None,
             presentacion: Optional[dict] = None, situacion: str = "grupos_iguales") -> PlanteoNum:
    """`6 × 7 = _`"""
    return PlanteoNum(forma, [*_por(a, b), *_igual_a(HUECO_RESULTADO)], {HUECO_RESULTADO: _hn(HUECO_RESULTADO, a * b)},
                      _datos(a, b, tabla), situacion=situacion, cantidades=[a, b], presentacion=presentacion)


def signo_unico(a: int, b: int) -> bool:
    """¿Solo la multiplicación da el resultado? 2 × 2 y 2 + 2 dan lo mismo."""
    return a * b not in (a + b, a - b)


def signo(a: int, b: int, *, tabla: Optional[int] = None) -> PlanteoNum:
    """`6 _ 7 = 42`: +, − o ×."""
    if not signo_unico(a, b):
        raise ValueError(f"{a} y {b}: otra operación da el mismo resultado")
    return PlanteoNum(SIGNO, [_n(a), RefHueco(HUECO_OPERADOR), _n(b), Simbolo("="), _n(a * b)],
                      {HUECO_OPERADOR: HuecoOpcion(HUECO_OPERADOR, OPCIONES_SIGNO, OPCION_POR.id)},
                      _datos(a, b, tabla), situacion="grupos_iguales", cantidades=[a, b])


def signo_suma_unico(a: int, b: int) -> bool:
    """¿Solo la suma da el resultado? 2 + 2 y 2 × 2 dan lo mismo, y con un 0 también resta."""
    return a > 0 and b > 0 and a + b not in (a * b, a - b)


def signo_suma(a: int, b: int) -> PlanteoNum:
    """`6 _ 7 = 13`. No lleva tabla: no cuenta como práctica de ninguna. La situación es "unir", que no dice
    "más" (el nombre del signo) y termina igual que la de grupos iguales: "En total hay 13"."""
    if not signo_suma_unico(a, b):
        raise ValueError(f"{a} y {b}: otra operación da el mismo resultado")
    return PlanteoNum(SIGNO_SUMA, [_n(a), RefHueco(HUECO_OPERADOR), _n(b), Simbolo("="), _n(a + b)],
                      {HUECO_OPERADOR: HuecoOpcion(HUECO_OPERADOR, OPCIONES_SIGNO, OPCION_SUMA.id)},
                      {"numeros": [a, b], "operaciones": [SUMA], "tabla": None}, situacion="unir", cantidades=[a, b])


def faltante(a: int, b: int, *, tabla: Optional[int] = None) -> PlanteoNum:
    """`6 × _ = 42`: ¿cuántos grupos?"""
    if a == 0:
        raise ValueError("0 × _ = 0 tiene más de una respuesta")
    return PlanteoNum(FALTANTE, [_n(a), Simbolo(POR), RefHueco(HUECO_FALTANTE), Simbolo("="), _n(a * b)],
                      {HUECO_FALTANTE: _hn(HUECO_FALTANTE, b)}, _datos(a, b, tabla),
                      situacion="grupos_faltante", cantidades=[a, a * b])


def planteo(a: int, b: int, *, dibujo: bool, tabla: Optional[int] = None) -> PlanteoNum:
    """`_ × _ = _`, con los huecos rotulados: el orden no se adivina. Con dibujo, los números se cuentan; sin
    dibujo, están en el enunciado."""
    huecos = {HUECO_EN_CADA: a, HUECO_GRUPOS: b, HUECO_RESULTADO: a * b}
    pres = dibujo_grupos(a, b, list(huecos)) if dibujo else {"tipo": "planteo", **_rotulos(list(huecos))}
    return PlanteoNum(PLANTEO, [RefHueco(HUECO_EN_CADA), Simbolo(POR), RefHueco(HUECO_GRUPOS), *_igual_a(HUECO_RESULTADO)],
                      {h: _hn(h, x) for h, x in huecos.items()}, _datos(a, b, tabla), presentacion=pres,
                      situacion="grupos_plantear" if dibujo else "grupos_iguales", cantidades=[] if dibujo else [a, b])


def describir(a: int, b: int) -> PlanteoNum:
    """Dos huecos rotulados: cuántos hay en cada grupo y cuántos grupos son."""
    huecos = {HUECO_EN_CADA: a, HUECO_GRUPOS: b}
    return PlanteoNum(DESCRIBIR, [RefHueco(HUECO_EN_CADA), RefHueco(HUECO_GRUPOS)],
                      {h: _hn(h, x) for h, x in huecos.items()}, _datos(a, b, None), situacion="grupos_mirar",
                      presentacion=dibujo_grupos(a, b, list(huecos)))


def _sumandos(a: int, b: int) -> list[Segmento]:
    return [s for i in range(b) for s in ([Simbolo(SUMA)] if i else []) + [_n(a)]]


def suma_repetida(a: int, b: int) -> PlanteoNum:
    """`3 + 3 + 3 + 3 = _`"""
    return PlanteoNum(SUMA_REPETIDA, [*_sumandos(a, b), *_igual_a(HUECO_RESULTADO)],
                      {HUECO_RESULTADO: _hn(HUECO_RESULTADO, a * b)}, _datos(a, b, None),
                      situacion="grupos_iguales", cantidades=[a, b], presentacion=dibujo_grupos(a, b))


def paso(a: int, b: int) -> PlanteoNum:
    """`3 + 3 + 3 + 3 = 3 × _`"""
    return PlanteoNum(PASO, [*_sumandos(a, b), Simbolo("="), _n(a), Simbolo(POR), RefHueco(HUECO_GRUPOS)],
                      {HUECO_GRUPOS: _hn(HUECO_GRUPOS, b)}, _datos(a, b, None), situacion="suma_a_producto",
                      presentacion=dibujo_grupos(a, b, [HUECO_GRUPOS]))


def pares(n: int) -> PlanteoNum:
    """`26 es _` (par o impar)."""
    correcta = OPCION_IMPAR if n % 2 else OPCION_PAR
    return PlanteoNum(PARES, [_n(n), Texto("es"), RefHueco(HUECO_PARIDAD)],
                      {HUECO_PARIDAD: HuecoOpcion(HUECO_PARIDAD, OPCIONES_PARIDAD, correcta.id)},
                      {"n": n, "tabla": None}, situacion="pares", cantidades=[n])


def doble(base: int, veces: int) -> PlanteoNum:
    """`El triple de 4 es _`: 3 grupos de 4, que es 4 × 3."""
    return PlanteoNum(DOBLE, [Texto(f"El {VECES[veces]} de"), _n(base), Texto("es"), RefHueco(HUECO_RESULTADO)],
                      {HUECO_RESULTADO: _hn(HUECO_RESULTADO, base * veces)}, _datos(base, veces, veces),
                      situacion=f"veces_{veces}", cantidades=[base])


def longitud(a: int, b: int, *, tabla: Optional[int] = None) -> PlanteoNum:
    """`4 cm × 3 = _ cm`: un pedazo de 4 cm, 3 veces."""
    return PlanteoNum(LONGITUD, [_n(a), Texto("cm"), Simbolo(POR), _n(b), *_igual_a(HUECO_RESULTADO), Texto("cm")],
                      {HUECO_RESULTADO: _hn(HUECO_RESULTADO, a * b)}, _datos(a, b, tabla),
                      situacion="veces_longitud", cantidades=[a, b],
                      presentacion={"tipo": "tira", "medida": a, "unidad": "cm", "veces": b})


def conmutativa(a: int, b: int, *, tabla: Optional[int] = None) -> PlanteoNum:
    """`3 × 9 = 9 × _`"""
    if a == b:
        raise ValueError("La propiedad conmutativa necesita dos factores distintos")
    return PlanteoNum(CONMUTATIVA, [*_por(a, b), Simbolo("="), _n(b), Simbolo(POR), RefHueco(HUECO_FALTANTE)],
                      {HUECO_FALTANTE: _hn(HUECO_FALTANTE, a)}, _datos(a, b, tabla), situacion="conmutativa_por",
                      cantidades=[a, b])


def un_grupo_mas(a: int, b: int, cambio: int, *, tabla: Optional[int] = None) -> PlanteoNum:
    """`8 × 6 = 8 × 5 + _ = _` (cambio 1) o `9 × 4 = 9 × 5 − _ = _` (cambio −1)."""
    vecino = b - cambio
    segs = [*_por(a, b), Simbolo("="), *_por(a, vecino), Simbolo(SUMA if cambio > 0 else RESTA), RefHueco(HUECO_PASO),
            *_igual_a(HUECO_RESULTADO)]
    return PlanteoNum(UN_GRUPO_MAS, segs, {HUECO_PASO: _hn(HUECO_PASO, a), HUECO_RESULTADO: _hn(HUECO_RESULTADO, a * b)},
                      {**_datos(a, b, tabla), "cambio": cambio},
                      situacion="un_grupo_mas" if cambio > 0 else "un_grupo_menos", cantidades=[a, vecino])


def partes(p1: tuple[int, int], p2: tuple[int, int]) -> PlanteoNum:
    """`2 × 3 + 2 × 6 = _`: el arreglo se separa en dos y se suman los productos."""
    return PlanteoNum(PARTES, [*_por(*p1), Simbolo(SUMA), *_por(*p2), *_igual_a(HUECO_RESULTADO)],
                      {HUECO_RESULTADO: _hn(HUECO_RESULTADO, p1[0] * p1[1] + p2[0] * p2[1])},
                      {"partes": [list(p1), list(p2)], "tabla": None}, situacion="arreglo_partes",
                      cantidades=[*p1, *p2], presentacion=dibujo_arreglo([p1, p2]))
