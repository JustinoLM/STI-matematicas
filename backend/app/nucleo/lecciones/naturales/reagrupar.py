"""
Reagrupar decenas y unidades (2.º grado, U1 L3, fase 8b): lo que después se usa al llevar y al pedir
prestado. Formas de numeración:

| forma            | expresión                                                    | datos          |
|------------------|--------------------------------------------------------------|----------------|
| reagrupar        | `2 decenas y 16 unidades = _` · `2 centenas, 15 decenas y 8 unidades = _` | n, partes |
| cuantas_unidades | `1 decena y 6 unidades = _ unidades`                         | n, partes      |
| cuantas_decenas  | `1 centena y 4 decenas = _ decenas`                          | n, partes      |

`partes` son las centenas, decenas y unidades tal como se escriben (sin reagrupar): n es su valor.
Presentación {"tipo": "bloques", "cantidades": [n], "partes": [c, d, u]}: los bloques de base diez sin
juntar (15 barras sueltas), como apoyo; se dibujan siempre.

Errores, con 2 decenas y 16 unidades = 36: escribió las cifras una tras otra → 216; no pasó la decena
nueva → 26; sumó las partes como si valieran lo mismo → 18; una decena de más o de menos. Al preguntar
cuántas decenas hay en 1 centena y 4 decenas (14): 140 (escribió el número), 5 (sumó), 104 o 4.
"""

from __future__ import annotations

from typing import Sequence

from app.nucleo.lecciones.naturales.comun import cuenta
from app.nucleo.lecciones.naturales.numeracion import HUECO_RESULTADO, PlanteoNum, _hn, _n
from app.nucleo.lecciones.naturales.reglas_numeracion import _regla
from app.nucleo.problema import RefHueco, Segmento, Simbolo, Texto

REAGRUPAR = "reagrupar"
CUANTAS_UNIDADES = "cuantas_unidades"
CUANTAS_DECENAS = "cuantas_decenas"
FORMAS_REAGRUPAR = (REAGRUPAR, CUANTAS_UNIDADES, CUANTAS_DECENAS)

VALOR = (100, 10, 1)
_NOMBRES = (("centena", "centenas"), ("decena", "decenas"), ("unidad", "unidades"))
_R = (HUECO_RESULTADO,)


def valor_de(partes: Sequence[int]) -> int:
    return sum(k * v for k, v in zip(partes, VALOR))


def nombres(partes: Sequence[int]) -> list[tuple[int, str]]:
    """Las partes que no son 0, con su nombre: [(2, "decenas"), (16, "unidades")]."""
    return [(k, uno if k == 1 else varios) for k, (uno, varios) in zip(partes, _NOMBRES) if k]


def _segmentos(partes: Sequence[int], despues: str = "") -> list[Segmento]:
    con_nombre = nombres(partes)
    segs: list[Segmento] = []
    for i, (k, palabra) in enumerate(con_nombre):
        resto = len(con_nombre) - 1 - i
        segs += [_n(k), Texto(palabra + ("," if resto > 1 else " y" if resto == 1 else ""))]
    return [*segs, Simbolo("="), RefHueco(HUECO_RESULTADO), *([Texto(despues)] if despues else [])]


def _planteo(forma: str, partes: Sequence[int], respuesta: int, despues: str = "") -> PlanteoNum:
    n = valor_de(partes)
    return PlanteoNum(forma, _segmentos(partes, despues), {HUECO_RESULTADO: _hn(HUECO_RESULTADO, respuesta)},
                      {"n": n, "partes": list(partes)}, situacion=forma, cantidades=list(partes),
                      presentacion={"tipo": "bloques", "cantidades": [n], "partes": list(partes)})


def reagrupar(*partes: int) -> PlanteoNum:
    return _planteo(REAGRUPAR, partes, valor_de(partes))


def cuantas_unidades(decenas: int, unidades: int) -> PlanteoNum:
    return _planteo(CUANTAS_UNIDADES, (0, decenas, unidades), 10 * decenas + unidades, "unidades")


def cuantas_decenas(centenas: int, decenas: int) -> PlanteoNum:
    return _planteo(CUANTAS_DECENAS, (centenas, decenas, 0), 10 * centenas + decenas, "decenas")


# ─── Reglas de error ─────────────────────────────────────────────────────────

def _una_tras_otra(c) -> list[int]:
    """2 decenas y 16 unidades → 216; 2 centenas, 15 decenas y 8 unidades → 2158."""
    if c.forma != REAGRUPAR:
        return []
    texto = "".join(str(k) for k in c.d["partes"]).lstrip("0")
    return [int(texto)] if int(texto) != c.n else []


def _sin_pasar(c) -> list[int]:
    """2 decenas y 16 unidades → 26; 2 centenas y 15 decenas → 250: no pasó el grupo nuevo."""
    ce, d, u = c.d["partes"]
    if c.forma != REAGRUPAR:
        return []
    return [x for x in (100 * ce + 10 * (d % 10) + u % 10,) if x != c.n]


def _grupo_vecino(c) -> list[int]:
    grande = 100 if c.d["partes"][1] >= 10 else 10
    paso = grande if c.forma == REAGRUPAR else 10
    return [x for x in (c.correcta - paso, c.correcta + paso) if x > 0]


UNA_TRAS_OTRA = _regla("escribio_una_cifra_tras_otra", "Escribió las cantidades una tras otra (2 decenas y 16 → 216)",
                       (REAGRUPAR,), _R, _una_tras_otra)
SIN_PASAR = _regla("no_paso_el_grupo_nuevo", "Formó 10 pero no lo pasó al lugar de la izquierda (2 decenas y 16 → 26)",
                   (REAGRUPAR,), _R, _sin_pasar)
SUMO_LAS_PARTES = _regla("sumo_sin_ver_el_lugar", "Sumó las cantidades sin ver si son decenas o unidades",
                         FORMAS_REAGRUPAR, _R, lambda c: [sum(c.d["partes"])])
ESCRIBIO_EL_NUMERO = _regla("escribio_el_numero", "Escribió el número (140) en vez de cuántas decenas hay (14)",
                            (CUANTAS_DECENAS,), _R, lambda c: [c.n])
CIEN_COMO_100 = _regla("conto_la_centena_como_100_decenas", "Contó la centena como 100 decenas o como 1",
                       (CUANTAS_DECENAS,), _R, lambda c: [100 * c.d["partes"][0] + c.d["partes"][1]])
SOLO_UNA_PARTE = _regla("conto_solo_una_parte", "Contó solo las que ya estaban sueltas", (CUANTAS_UNIDADES, CUANTAS_DECENAS),
                        _R, lambda c: [c.d["partes"][2 if c.forma == CUANTAS_UNIDADES else 1]])
AL_REVES = _regla("invirtio_cifras", "Escribió las cifras al revés", FORMAS_REAGRUPAR, _R,
                  lambda c: [int(str(c.correcta)[::-1])] if c.correcta % 10 and str(c.correcta) != str(c.correcta)[::-1]
                  else [])
GRUPO_DE_MAS_O_DE_MENOS = _regla("grupo_de_mas_o_de_menos", "Contó un grupo de más o de menos", FORMAS_REAGRUPAR, _R,
                                 _grupo_vecino)
UNO_MENOS_R = _regla("conto_uno_menos", "Contó uno de menos", FORMAS_REAGRUPAR, _R, lambda c: [c.correcta - 1])
UNO_MAS_R = _regla("conto_uno_mas", "Contó uno de más", FORMAS_REAGRUPAR, _R, lambda c: [c.correcta + 1])

REGLAS_REAGRUPAR = (UNA_TRAS_OTRA, SIN_PASAR, ESCRIBIO_EL_NUMERO, SUMO_LAS_PARTES, CIEN_COMO_100, SOLO_UNA_PARTE,
                    GRUPO_DE_MAS_O_DE_MENOS, AL_REVES, UNO_MENOS_R, UNO_MAS_R)
PREFERIDAS_REAGRUPAR = frozenset(r.codigo for r in (UNA_TRAS_OTRA, SIN_PASAR, ESCRIBIO_EL_NUMERO, SUMO_LAS_PARTES,
                                                    CIEN_COMO_100))


# ─── Pistas ──────────────────────────────────────────────────────────────────

def pista_reagrupar(datos: dict, nivel: int) -> str:
    forma, (c, d, u) = datos["forma"], datos["partes"]
    if forma == CUANTAS_UNIDADES:
        return {1: "Una barra de 10 son 10 cubos.",
                2: f"{cuenta(d, 'decena es', 'decenas son')} {10 * d} unidades.",
                3: f"Junta {10 * d} y {u}."}[nivel] if u else {
                    1: "Una barra de 10 son 10 cubos.", 2: "No hay cubos sueltos: cuenta solo las barras, de 10 en 10.",
                    3: f"Cuenta de 10 en 10, {cuenta(d, 'vez', 'veces')}."}[nivel]
    if forma == CUANTAS_DECENAS:
        return {1: "Una placa de 100 son 10 barras de 10.",
                2: f"{cuenta(c, 'centena es', 'centenas son')} {10 * c} decenas.",
                3: f"Junta {10 * c} decenas y {d}."}[nivel] if d else {
                    1: "Una placa de 100 está hecha de barras.",
                    2: "Cuenta de 10 en 10 hasta llegar a 100: así sabes cuántas barras hay en una placa.",
                    3: "Hay una sola placa. ¿Cuántas veces contaste para llegar a 100?" if c == 1 else
                       f"Hay {c} placas: suma {c} veces las barras de una placa."}[nivel]
    if d >= 10:                                    # 2 centenas y 15 decenas: 10 decenas son 1 centena
        return {1: "10 barras de 10 forman una placa de 100.",
                2: f"{d} decenas son {cuenta(d // 10, 'centena', 'centenas')} y {cuenta(d % 10, 'decena', 'decenas')}.",
                3: f"Ahora tienes {cuenta(c + d // 10, 'centena', 'centenas')}, {cuenta(d % 10, 'decena', 'decenas')} y "
                   f"{cuenta(u, 'unidad', 'unidades')}."}[nivel]
    return {1: "10 cubos forman una barra de 10.",
            2: f"{u} unidades son {cuenta(u // 10, 'decena', 'decenas')} y {cuenta(u % 10, 'unidad', 'unidades')}.",
            3: f"Ahora tienes {cuenta(d + u // 10, 'decena', 'decenas')} y {cuenta(u % 10, 'unidad', 'unidades')}."}[nivel]
