"""
g2-u06-l02 "Sumemos y restemos longitudes" (2.º grado, unidad 6).

Panamáticas 2.º, U6 L2: juntar y cortar cintas medidas en centímetros y milímetros. Se suman cm con cm y
mm con mm. Es la primera lección con el hueco de cantidad con unidad: en modo banco se arrastra la
cantidad completa ("13 cm 9 mm"); en modo teclado se escribe un número por unidad.

El libro usa cm y mm, no metros. Como dice el catálogo, no se lleva ni se pide prestado en los cm, y los mm
nunca pasan de 9 (en el libro, unas pocas sumas de cm sí llevan).

| tipo       | ejemplo                          | proporción |
|------------|----------------------------------|------------|
| cm         | 25 cm + 13 cm = _ cm             | 30 %       |
| completas  | 10 cm 5 mm + 3 cm 4 mm = _ cm _ mm | 45 %     |
| una_unidad | 10 cm 5 mm − 2 cm, 9 cm 7 mm − 4 mm | 25 %    |

- Suma y resta por mitades. En cm, totales de 11 a 60; con mm, hasta 29 cm.
- Con el signo oculto: `10 cm 5 mm _ 3 cm 4 mm = 13 cm 9 mm`.

Datos: medidas (los dos [cm, mm]), unidades (las que se escriben) y numeros, las mismas medidas en la
unidad más pequeña que se usa, para la suma y la resta de la base.
"""

from __future__ import annotations

import random
from decimal import Decimal
from typing import Any, Optional, Sequence

from app.nucleo.errores import ReglaError
from app.nucleo.lecciones.naturales.comun import (
    CALCULO,
    HUECO_OPERADOR,
    HUECO_RESULTADO,
    OPCION_DE_SIGNO,
    OPCIONES_SUMA_RESTA,
    RESTA,
    SUMA,
    GeneradorNaturales,
    Planteo,
    lleva,
    operar,
    pide_prestado,
    valor,
)
from app.nucleo.lecciones.naturales.reglas import R_CONFUNDIO, S_CONFUNDIO
from app.nucleo.modos import ModosProblema
from app.nucleo.problema import (
    HuecoCantidad,
    HuecoOpcion,
    Numero,
    ProblemaExpresion,
    RefHueco,
    Segmento,
    Simbolo,
    Texto,
)

CM, MM = "cm", "mm"
Medida = tuple[int, int]            # (cm, mm)


def segmentos_medida(m: Sequence[int]) -> list[Segmento]:
    """`10 cm 5 mm`; las unidades en 0 no se escriben."""
    segs: list[Segmento] = []
    for x, unidad in zip(m, (CM, MM)):
        if x:
            segs += [Numero(Decimal(x)), Texto(unidad)]
    return segs


def texto_medida(m: Sequence[int]) -> str:
    return " ".join(f"{x} {u}" for x, u in zip(m, (CM, MM)) if x)


def operar_medidas(a: Sequence[int], op: str, b: Sequence[int]) -> Medida:
    return operar(a[0], op, b[0]), operar(a[1], op, b[1])


# ─── Reglas de error ─────────────────────────────────────────────────────────

class _M:
    def __init__(self, p: ProblemaExpresion):
        d = p.datos
        self.a, self.b = (tuple(m) for m in d["medidas"])
        self.op = d["operaciones"][0]
        self.con_mm = d["unidades"] == [CM, MM]
        self.r = operar_medidas(self.a, self.op, self.b)


def _regla(nombre: str, descripcion: str, op: str, fn) -> ReglaError:
    camino = "naturales.suma" if op == SUMA else "naturales.resta"

    def candidatos(p: ProblemaExpresion, hueco_id: str) -> list:
        if hueco_id != HUECO_RESULTADO or hueco_id not in p.huecos:
            return []
        c = _M(p)
        if c.op != op:
            return []
        return [tuple(Decimal(x) for x in (m if c.con_mm else m[:1]))
                for m in fn(c) if min(m) >= 0 and (c.con_mm or m[1] == 0)]
    return ReglaError(f"{camino}.{nombre}", descripcion, candidatos)


def _otra_operacion(c: _M) -> list[Medida]:
    return [operar_medidas(c.a, RESTA if c.op == SUMA else SUMA, c.b)]


def _mezclo(c: _M) -> list[Medida]:
    """10 cm 5 mm − 2 cm → 10 cm 3 mm: operó los cm con los mm (cruzados)."""
    return [operar_medidas(c.a, c.op, c.b[::-1])] if c.con_mm else []


def _solo_una(c: _M) -> list[Medida]:
    """Operó solo una unidad y copió la otra."""
    return [(c.r[0], c.a[1]), (c.a[0], c.r[1])] if c.con_mm else []


def _intercambio(c: _M) -> list[Medida]:
    return [c.r[::-1]] if c.con_mm and c.r[0] < 100 else []


def _mas_menos(k: int):
    return lambda c: [(c.r[0] + k, c.r[1]), *([(c.r[0], c.r[1] + k)] if c.con_mm and c.r[1] + k <= 9 else [])]


def _reglas(op: str) -> tuple[ReglaError, ...]:
    suma = op == SUMA
    return (
        _regla("mezclo_las_unidades", "Operó centímetros con milímetros", op, _mezclo),
        _regla("opero_solo_una_unidad", "Operó solo los cm o solo los mm", op, _solo_una),
        _regla("resto" if suma else "sumo", "Restó en vez de sumar" if suma else "Sumó en vez de restar", op,
               _otra_operacion),
        _regla("cambio_las_unidades", "Cambió los centímetros por los milímetros", op, _intercambio),
        # Como en las demás lecciones: al restar, quitar uno de menos deja uno más
        _regla("conto_uno_menos", "Contó uno de menos" if suma else "Quitó uno de menos", op, _mas_menos(-1 if suma else 1)),
        _regla("conto_uno_mas", "Contó uno de más" if suma else "Quitó uno de más", op, _mas_menos(1 if suma else -1)),
        _regla("error_de_decena", "Se equivocó en las decenas (10 de más o de menos)", op,
               lambda c: [(c.r[0] - 10, c.r[1]), (c.r[0] + 10, c.r[1])]),
        _regla("copio_sumando" if suma else "copio_numero", "Escribió una de las dos medidas", op, lambda c: [c.a, c.b]),
    )


REGLAS_LONGITUD = (S_CONFUNDIO, R_CONFUNDIO, *_reglas(SUMA), *_reglas(RESTA))
PREFERIDAS_LONGITUD = frozenset(r.codigo for r in REGLAS_LONGITUD
                                if r.codigo.endswith(("mezclo_las_unidades", "opero_solo_una_unidad")))


# ─── Generador ───────────────────────────────────────────────────────────────

class SumemosYRestemosLongitudes(GeneradorNaturales):
    leccion_id = "g2-u06-l02"
    caminos = ("naturales.suma", "naturales.resta")
    version = 1
    admite_iconos = False
    TIPOS = {"cm": 0.3, "completas": 0.45, "una_unidad": 0.25}
    REGLAS = REGLAS_LONGITUD
    reglas_preferidas = PREFERIDAS_LONGITUD

    def medidas(self, rng: random.Random, tipo: str) -> tuple[Medida, Medida]:
        if tipo == "cm":
            return (rng.randint(11, 58), 0), (rng.randint(2, 48), 0)
        a = (rng.randint(2, 28), rng.randint(1, 9))
        if tipo == "completas":
            return a, (rng.randint(1, 18), rng.randint(1, 9))
        b = (rng.randint(1, 18), 0) if rng.random() < 0.6 else (0, rng.randint(1, 8))
        return a, b

    def tipo_ok(self, a: Medida, op: str, b: Medida, tipo: str) -> bool:
        cm, mm = operar_medidas(a, op, b)
        cruza = lleva if op == SUMA else pide_prestado
        if cm < 1 or not 0 <= mm <= 9 or (op == RESTA and b[0] > a[0]) or cruza(a[0], b[0]):
            return False
        if tipo == "cm":
            return a[1] == b[1] == 0 and min(a[0], b[0]) >= 2 and 1 <= cm <= 60 and max(a[0], cm) >= 11
        if a[1] == 0 or a[0] < 1 or max(a[0], b[0], cm) > 29:
            return False
        return (b[0] > 0 and b[1] > 0) if tipo == "completas" else (b[0] > 0) != (b[1] > 0)

    def plantear(self, rng: random.Random, modos: ModosProblema) -> Planteo:
        tipo = rng.choices(list(self.TIPOS), weights=list(self.TIPOS.values()))[0]
        op = rng.choice((SUMA, RESTA))
        while True:
            a, b = self.medidas(rng, tipo)
            if self.tipo_ok(a, op, b, tipo):
                break
        if op == SUMA and tipo == "una_unidad" and rng.random() < 0.4:
            a, b = b, a                                   # 2 cm + 10 cm 5 mm
        unidades = [CM] if tipo == "cm" else [CM, MM]
        base = [m[0] if tipo == "cm" else 10 * m[0] + m[1] for m in (a, b)]
        situacion = rng.choice(("longitud_unir", "longitud_camino") if op == SUMA else ("longitud_cortar",
                                                                                          "longitud_comparar"))
        return Planteo(base, [op], forma=CALCULO, situacion=situacion,
                       extra={"tipo": tipo, "medidas": [list(a), list(b)], "unidades": unidades})

    def _armar(self, pl: Planteo, modos: ModosProblema, rng: random.Random) -> ProblemaExpresion:
        a, b = pl.extra["medidas"]
        op, unidades = pl.operaciones[0], tuple(pl.extra["unidades"])
        r = operar_medidas(a, op, b)
        huecos: dict[str, Any]
        if modos.mostrar_signo:
            segmentos = [*segmentos_medida(a), Simbolo(op), *segmentos_medida(b), Simbolo("="), RefHueco(HUECO_RESULTADO)]
            huecos = {HUECO_RESULTADO: HuecoCantidad(HUECO_RESULTADO, unidades,
                                                     tuple(Decimal(x) for x in r[:len(unidades)]))}
        else:
            segmentos = [*segmentos_medida(a), RefHueco(HUECO_OPERADOR), *segmentos_medida(b), Simbolo("="),
                         *segmentos_medida(r)]
            huecos = {HUECO_OPERADOR: HuecoOpcion(HUECO_OPERADOR, OPCIONES_SUMA_RESTA, OPCION_DE_SIGNO[op])}
        return ProblemaExpresion(
            leccion_id=self.leccion_id, generador_version=self.version, segmentos=segmentos, huecos=huecos, modos=modos,
            datos={"numeros": list(pl.numeros), "operaciones": [op], "forma": CALCULO, **pl.extra},
            enunciado={"situacion": pl.situacion or "longitud_unir", "variante": rng.randrange(1000),
                       "cantidades": [x for m in (a, b) for x in m if x],
                       "medidas": [texto_medida(a), texto_medida(b)]},
        )

    def en_rango(self, problema) -> bool:
        if not isinstance(problema, ProblemaExpresion):
            return False
        d = problema.datos
        (a, b), op, tipo = (tuple(m) for m in d["medidas"]), d["operaciones"][0], d["tipo"]
        en_orden = self.tipo_ok(a, op, b, tipo) or (op == SUMA and tipo == "una_unidad" and self.tipo_ok(b, op, a, tipo))
        r: Medida = operar_medidas(a, op, b)
        h: Optional[Any] = problema.huecos.get(HUECO_RESULTADO)
        if h is None:
            return en_orden and problema.huecos[HUECO_OPERADOR].correcta == OPCION_DE_SIGNO[op]
        total = valor(d["numeros"], d["operaciones"])
        return (en_orden and tuple(h.correcta) == r[:len(d["unidades"])]
                and total == (r[0] if tipo == "cm" else 10 * r[0] + r[1]))

    def pista(self, problema, nivel: int) -> str:
        d = problema.datos
        a, b = d["medidas"]
        op = d["operaciones"][0]
        r = operar_medidas(a, op, b)
        if not problema.modos.mostrar_signo:
            return {1: "Compara la primera medida con el resultado: ¿quedó más larga o más corta?",
                    2: f"Empieza con {texto_medida(a)} y termina con {texto_medida(r)}.",
                    3: "Quedó más larga: ¿qué signo usamos para juntar?" if op == SUMA else
                       "Quedó más corta: ¿qué signo usamos para quitar?"}[nivel]
        verbo = "Suma" if op == SUMA else "Resta"
        if d["tipo"] == "cm":
            (x, _), (y, _) = a, b
            return {1: f"{verbo} como siempre: los dos números son centímetros.",
                    2: f"Unidades: {x % 10} {op} {y % 10}. Decenas: {x // 10} {op} {y // 10}.",
                    3: f"Las unidades dan {r[0] % 10} y las decenas {r[0] // 10}. ¿Cuántos centímetros son?"
                       if r[0] >= 10 else "Las decenas se van todas. Cuenta solo las unidades que quedan."}[nivel]
        return {1: f"{verbo} centímetros con centímetros y milímetros con milímetros.",
                2: f"Centímetros: {a[0]} {op} {b[0]}. Milímetros: {a[1]} {op} {b[1]}.",
                3: ("Empieza por los milímetros: " + (f"a {a[1]} {'agrégale' if op == SUMA else 'quítale'} {b[1]}." if b[1]
                    else f"son {a[1]} y no cambian.") + " Haz lo mismo con los centímetros.")}[nivel]
