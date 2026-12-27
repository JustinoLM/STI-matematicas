"""
Reglas de error de numeración con 3 cifras (2.º grado, fase 8a). Mismo camino
(naturales.numeracion) y mismas ideas que reglas_numeracion.py; cuando el error es el mismo que en
1.º conserva su nombre (conto_uno_mas, invirtio_cifras, confundio_decenas_unidades…).

Familias (con ejemplos):
- valor posicional: confundir centenas con decenas (352 → 532) o decenas con unidades (352 → 325),
  escribir por partes (305 → 3005, 352 → 30052), olvidar el 0 (305 → 35), un cero de más o de menos
  (100 → 10), invertir las cifras (352 → 253), olvidar las centenas (352 → 52);
- partes: escribir el valor en vez de la cifra (5 centenas → 500) o la cifra en vez del valor
  (568 = 5, 6 y 8), el número completo en vez de una parte;
- contar: los bloques como si todos valieran 1 (3 placas, 5 barras y 2 cubos → 10), una placa, una
  barra o un cubo de más o de menos;
- equivalencias: 100 = 1, 10 o 100 decenas;
- semirrecta: una marca de más o de menos, contar cada marca de 10 como 1 (270 → 207), contar desde
  la centena de la derecha (270 → 230), la centena o la decena vecina;
- secuencias: no cambiar la centena al cruzarla (290, 200), saltar de 10 en vez de 100;
- comparar y ordenar: mirar solo la primera cifra (35 > 158), solo las decenas o solo las unidades.
"""

from __future__ import annotations

from app.nucleo.lecciones.naturales.numeracion import (
    COMPARAR,
    FORMAR_FALTANTE,
    HUECO_DECENA,
    HUECO_DECENAS,
    HUECO_FALTANTE,
    HUECO_FLECHA,
    HUECO_ORDEN,
    HUECO_RELACION,
    HUECO_RESULTADO,
    HUECO_UNIDAD,
    HUECO_UNIDADES,
    LEER,
    NOMBRE,
    OPCION_IGUAL,
    ORDENAR,
    SECUENCIA,
    UBICAR,
    relacion,
)
from app.nucleo.lecciones.naturales.reglas_numeracion import (
    CAMBIO_VECINOS,
    DE_UNO_EN_UNO,
    FORMAR_FALTANTE_R,
    MARCO_IGUAL,
    NO_CAMBIO_DECENA,
    NO_VIO_IGUALES,
    ORDENO_AL_REVES,
    ORDENO_POR_UNIDADES,
    SE_SALTO,
    SENTIDO_CONTRARIO,
    SIMBOLO_AL_REVES,
    TERMINOS,
    _cambiar_6_y_9,
    _correcto_orden,
    _dec,
    _regla,
)
from app.nucleo.lecciones.naturales.tres_cifras import (
    BLOQUES,
    CENTENAS,
    COMPONER_CENTENAS,
    DESCOMPONER_CENTENAS,
    EQUIVALENCIA,
    ESCALAS,
    FORMAR_PARTES,
    HUECO_CENTENA,
    HUECO_CENTENAS,
    cifras,
)

_R = HUECO_RESULTADO
_ESCRIBIR = (BLOQUES, NOMBRE, COMPONER_CENTENAS, FORMAR_PARTES)
_TRES_HUECOS = (HUECO_CENTENAS, HUECO_DECENAS, HUECO_UNIDADES)
_VALORES = (HUECO_CENTENA, HUECO_DECENA, HUECO_UNIDAD)


def _numero(c: int, d: int, u: int) -> int:
    return 100 * c + 10 * d + u


def _si_cambia(x: int, n: int) -> list[int]:
    return [x] if x != n else []


# ─── Valor posicional ────────────────────────────────────────────────────────

def _confundio_cd(c) -> list[int]:
    x, y, z = cifras(c.n)
    if c.forma == CENTENAS:
        return {HUECO_CENTENAS: [y], HUECO_DECENAS: [x]}.get(c.hueco, [])
    return _si_cambia(_numero(y, x, z), c.n) if y else []


def _confundio_du(c) -> list[int]:
    x, y, z = cifras(c.n)
    if c.forma == CENTENAS:
        return {HUECO_DECENAS: [z], HUECO_UNIDADES: [y]}.get(c.hueco, [])
    return _si_cambia(_numero(x, z, y), c.n)


def _invirtio(c) -> list[int]:
    x, y, z = cifras(c.n)
    if c.forma == CENTENAS:
        return {HUECO_CENTENAS: [z], HUECO_UNIDADES: [x]}.get(c.hueco, [])
    return _si_cambia(_numero(z, y, x), c.n) if z else []


def _por_partes(c) -> list[int]:
    """305 → 3005; 350 → 30050; 352 → 30052 (trescientos · cincuenta y dos) o 3052."""
    x, y, z = cifras(c.n)
    resto = 10 * y + z
    if not resto:
        return []
    return [int(f"{100 * x}{resto}"), *([int(f"{x}0{resto}")] if y else [])]


def _olvido_el_cero(c) -> list[int]:
    x, y, z = cifras(c.n)
    if (y == 0) == (z == 0):
        return []                                        # sin ceros, o centena completa
    return [int(str(c.n).replace("0", ""))]


CONFUNDIO_CD = _regla("confundio_centenas_decenas", "Confundió las centenas con las decenas",
                      (*_ESCRIBIR, CENTENAS), (_R, *_TRES_HUECOS), _confundio_cd)
CONFUNDIO_DU = _regla("confundio_decenas_unidades", "Confundió las decenas con las unidades",
                      (*_ESCRIBIR, CENTENAS), (_R, *_TRES_HUECOS), _confundio_du)
INVIRTIO = _regla("invirtio_cifras", "Escribió las cifras al revés (352 → 253)", (*_ESCRIBIR, CENTENAS),
                  (_R, *_TRES_HUECOS), _invirtio)
POR_PARTES = _regla("escribio_por_partes", "Escribió el número por partes (300 y 5 → 3005)", _ESCRIBIR, (_R,),
                    _por_partes)
OLVIDO_EL_CERO = _regla("olvido_el_cero", "Olvidó el 0 que guarda el lugar (305 → 35)", _ESCRIBIR, (_R,),
                        _olvido_el_cero)
CERO_DE_MAS_O_DE_MENOS = _regla("cero_de_mas_o_de_menos", "Escribió un cero de más o de menos (100 → 10)",
                                _ESCRIBIR, (_R,), lambda c: [c.n // 10, c.n * 10] if c.n % 100 == 0 else [])
OLVIDO_LAS_CENTENAS = _regla("olvido_las_centenas", "Escribió solo las decenas y las unidades", _ESCRIBIR, (_R,),
                             lambda c: [c.n % 100] if c.n % 100 >= 10 else [])
SEIS_Y_NUEVE = _regla("confundio_6_y_9", "Confundió el 6 con el 9", (NOMBRE, BLOQUES), (_R,),
                      lambda c: _cambiar_6_y_9(c.n))
BLOQUES_COMO_UNIDADES = _regla("conto_los_bloques_como_unidades", "Contó cada placa y cada barra como si fuera 1",
                               (BLOQUES, COMPONER_CENTENAS), (_R,), lambda c: [sum(cifras(c.n))])
ESCRIBIO_EL_VALOR = _regla("escribio_el_valor", "Escribió el valor (500) en vez de cuántas centenas hay (5)",
                           (CENTENAS,), (HUECO_CENTENAS, HUECO_DECENAS),
                           lambda c: [c.correcta * (100 if c.hueco == HUECO_CENTENAS else 10)] if c.correcta else [])
POR_CIFRAS = _regla("descompuso_por_cifras", "Descompuso por cifras (568 → 5, 6 y 8, no 500, 60 y 8)",
                    (DESCOMPONER_CENTENAS,), (HUECO_CENTENA, HUECO_DECENA),
                    lambda c: [c.correcta // (100 if c.hueco == HUECO_CENTENA else 10)])
OTRO_LUGAR = _regla("valor_de_otro_lugar", "Le dio a la cifra el valor de otro lugar (60 → 600)",
                    (DESCOMPONER_CENTENAS,), _VALORES,
                    lambda c: {HUECO_CENTENA: [c.correcta // 10], HUECO_DECENA: [c.correcta * 10],
                               HUECO_UNIDAD: [c.correcta * 10]}[c.hueco])
ESCRIBIO_EL_TOTAL = _regla("escribio_el_total", "Escribió el número completo en vez de una parte",
                           (DESCOMPONER_CENTENAS,), None, lambda c: [c.n])
EQUIVALENCIA_MAL = _regla("confundio_la_equivalencia", "Confundió cuántas unidades o decenas hay en una centena",
                          (EQUIVALENCIA,), (_R,), lambda c: [x for x in (1, 10, 100, 1000) if x != c.n])

# ─── De más o de menos ───────────────────────────────────────────────────────

_CONTABLES = (*_ESCRIBIR, CENTENAS, SECUENCIA, FORMAR_FALTANTE)


def _es_de_1_en_1(c) -> bool:
    return not (c.forma == FORMAR_FALTANTE and c.correcta % 10 == 0)


UNO_MAS = _regla("conto_uno_mas", "Contó uno de más", _CONTABLES, None,
                 lambda c: [c.correcta + 1] if _es_de_1_en_1(c) else [])
UNO_MENOS = _regla("conto_uno_menos", "Contó uno de menos", _CONTABLES, None,
                   lambda c: [c.correcta - 1] if _es_de_1_en_1(c) else [])
DECENA_DE_MAS = _regla("decena_de_mas", "Se equivocó en una decena (10 de más)", (*_ESCRIBIR, FORMAR_FALTANTE),
                       (_R, HUECO_FALTANTE), lambda c: [c.correcta + 10])
DECENA_DE_MENOS = _regla("decena_de_menos", "Se equivocó en una decena (10 de menos)", (*_ESCRIBIR, FORMAR_FALTANTE),
                         (_R, HUECO_FALTANTE), lambda c: [c.correcta - 10] if c.correcta > 10 else [])
CENTENA_DE_MAS = _regla("centena_de_mas", "Se equivocó en una centena (100 de más)",
                        (*_ESCRIBIR, DESCOMPONER_CENTENAS), (_R, HUECO_CENTENA), lambda c: [c.correcta + 100])
CENTENA_DE_MENOS = _regla("centena_de_menos", "Se equivocó en una centena (100 de menos)",
                          (*_ESCRIBIR, DESCOMPONER_CENTENAS), (_R, HUECO_CENTENA),
                          lambda c: [c.correcta - 100] if c.correcta > 100 else [])
ESCRIBIO_LAS_DECENAS = _regla("escribio_cuantas_decenas", "Escribió cuántas decenas faltan (3) en vez del número (30)",
                              (FORMAR_FALTANTE,), (HUECO_FALTANTE,),
                              lambda c: [c.correcta // 10] if c.correcta % 10 == 0 else [])

# ─── Semirrecta ──────────────────────────────────────────────────────────────

_SEMIRRECTA = (LEER, UBICAR)
_HS = (_R, HUECO_FLECHA)


def _espejo(n: int, marcas: int) -> list[int]:
    """270 → 230 (marcas de 10) o 187 → 183 (marcas de 1): contó desde el número de la derecha."""
    entre = ESCALAS[marcas][0]
    r = n % entre
    return [] if r in (0, entre // 2) else [n - r + (entre - r)]


def _marcas_como_unidades(n: int, marcas: int) -> list[int]:
    if marcas == 100:
        return [n // 100]
    return [n // 100 * 100 + n % 100 // 10] if marcas == 10 and n % 100 else []


ESPEJO = _regla("conto_desde_la_derecha", "Contó las marcas desde el número de la derecha (270 → 230)",
                _SEMIRRECTA, _HS, lambda c: _espejo(c.n, c.d["marcas"]))
MARCAS_COMO_UNIDADES = _regla("conto_las_marcas_de_uno_en_uno", "Contó cada marca de 10 como si fuera 1 (270 → 207)",
                              _SEMIRRECTA, _HS, lambda c: _marcas_como_unidades(c.n, c.d["marcas"]))
MARCA_VECINA = _regla("conto_una_marca_de_mas_o_de_menos", "Contó una marca de más o de menos", _SEMIRRECTA, _HS,
                      lambda c: [c.n - c.d["marcas"], c.n + c.d["marcas"]])
NUMERO_VECINO = _regla("partio_de_otro_numero", "Partió de la decena o la centena vecina", _SEMIRRECTA, _HS,
                       lambda c: [c.n - ESCALAS[c.d["marcas"]][0], c.n + ESCALAS[c.d["marcas"]][0]]
                       if c.d["marcas"] < 100 else [])


def posiciones_erroneas_3(n: int, marcas: int) -> list[int]:
    """Dónde ubicaría el n un estudiante con un error típico, de 100 a 999."""
    paso = ESCALAS[marcas][0]
    return [x for x in dict.fromkeys([*_espejo(n, marcas), n - paso, n + paso]) if 100 <= x <= 999]


# ─── Secuencias ──────────────────────────────────────────────────────────────

def _sin_cambiar_centena(c) -> list[int]:
    previo = c.correcta - c.salto
    if abs(c.salto) >= 100 or previo // 100 == c.correcta // 100:
        return []
    return [previo // 100 * 100 + c.correcta % 100]


def _otro_salto(c) -> list[int]:
    signo = 1 if c.salto > 0 else -1
    otro = {100: 10, 10: 100}.get(abs(c.salto))
    return [c.correcta - c.salto + signo * otro] if otro else []


NO_CAMBIO_CENTENA = _regla("no_cambio_la_centena", "Al cruzar la centena no la cambió (290, 200)",
                           (SECUENCIA,), (TERMINOS,), _sin_cambiar_centena)
OTRO_SALTO = _regla("confundio_el_salto", "Saltó de 10 en 10 en vez de 100 en 100, o al revés",
                    (SECUENCIA,), (TERMINOS,), _otro_salto)

# ─── Comparar y ordenar ──────────────────────────────────────────────────────

def _relacion_erronea(a: int, b: int, x: int, y: int) -> list[str]:
    """La relación de x con y, si es una respuesta incorrecta para a y b."""
    r = relacion(x, y)
    return [r] if r != OPCION_IGUAL.id and r != relacion(a, b) else []


def _primera_cifra(c) -> list[str]:
    a, b = c.d["a"], c.d["b"]
    if len(str(a)) == len(str(b)):
        return []
    return _relacion_erronea(a, b, int(str(a)[0]), int(str(b)[0]))


COMPARO_PRIMERA_CIFRA = _regla("comparo_la_primera_cifra", "Comparó la primera cifra sin ver cuántas cifras hay",
                               (COMPARAR,), (HUECO_RELACION,), _primera_cifra)
COMPARO_DECENAS = _regla("comparo_las_decenas", "Comparó las decenas sin mirar las centenas",
                         (COMPARAR,), (HUECO_RELACION,),
                         lambda c: _relacion_erronea(c.d["a"], c.d["b"], c.d["a"] // 10 % 10, c.d["b"] // 10 % 10))
COMPARO_UNIDADES = _regla("comparo_las_unidades", "Comparó solo las unidades", (COMPARAR,), (HUECO_RELACION,),
                          lambda c: _relacion_erronea(c.d["a"], c.d["b"], c.d["a"] % 10, c.d["b"] % 10))


def _por_decenas(c) -> list:
    orden = sorted(c.d["numeros"], key=lambda x: (x // 10 % 10, x), reverse=not c.d["ascendente"])
    return [_dec(orden)] if orden != _correcto_orden(c) else []


ORDENO_POR_DECENAS = _regla("ordeno_por_las_decenas", "Ordenó por la cifra de las decenas", (ORDENAR,),
                            (HUECO_ORDEN,), _por_decenas)

# ─── Listas ──────────────────────────────────────────────────────────────────

REGLAS_ESCRIBIR = (POR_PARTES, OLVIDO_EL_CERO, CERO_DE_MAS_O_DE_MENOS, CONFUNDIO_CD, CONFUNDIO_DU, INVIRTIO,
                   BLOQUES_COMO_UNIDADES, OLVIDO_LAS_CENTENAS, SEIS_Y_NUEVE)
REGLAS_PARTES = (ESCRIBIO_EL_VALOR, POR_CIFRAS, OTRO_LUGAR, ESCRIBIO_EL_TOTAL)
REGLAS_DE_MAS = (UNO_MENOS, UNO_MAS, DECENA_DE_MENOS, DECENA_DE_MAS, CENTENA_DE_MENOS, CENTENA_DE_MAS)
REGLAS_SECUENCIA_3 = (DE_UNO_EN_UNO, SENTIDO_CONTRARIO, SE_SALTO, NO_CAMBIO_DECENA, NO_CAMBIO_CENTENA, OTRO_SALTO)
REGLAS_SEMIRRECTA_3 = (ESPEJO, MARCAS_COMO_UNIDADES, NUMERO_VECINO, MARCA_VECINA)
REGLAS_COMPARAR_3 = (COMPARO_PRIMERA_CIFRA, COMPARO_DECENAS, COMPARO_UNIDADES, SIMBOLO_AL_REVES, MARCO_IGUAL,
                     NO_VIO_IGUALES)
REGLAS_ORDENAR_3 = (ORDENO_AL_REVES, ORDENO_POR_UNIDADES, ORDENO_POR_DECENAS, CAMBIO_VECINOS)
REGLAS_COMPLETAR = (FORMAR_FALTANTE_R, ESCRIBIO_LAS_DECENAS)

# El banco lleva al menos un error de valor posicional, si aplica
PREFERIDAS_VALOR_POSICIONAL = frozenset(r.codigo for r in (
    POR_PARTES, OLVIDO_EL_CERO, CERO_DE_MAS_O_DE_MENOS, CONFUNDIO_CD, CONFUNDIO_DU, ESCRIBIO_EL_VALOR, POR_CIFRAS,
    OTRO_LUGAR, NO_CAMBIO_DECENA, NO_CAMBIO_CENTENA, ESPEJO, MARCAS_COMO_UNIDADES,
))
