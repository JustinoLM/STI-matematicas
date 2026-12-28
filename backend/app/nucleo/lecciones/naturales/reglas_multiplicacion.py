"""
Reglas de error del camino naturales.multiplicacion (2.º grado, fase 8c).

Cada regla devuelve lo que respondería un estudiante con ese error; sirve para armar el banco y para
clasificar. El orden de REGLAS_MULTIPLICACION es la prioridad. Cuando dos errores dan el mismo número:

- 5 × 0 → 5: multiplicar por 0 da el número (también es 5 + 0 y copiar el 5). 5 × 1 → 6: "por 1 suma 1"
  (también es 5 + 1). Van primero por ser las más específicas.
- 3 × 3 → 6 y 2 × 4 → 6: sumó, aunque también es un grupo de menos (3 × 2, 2 × 3).
- 5 × 2 → 5: copió un factor, aunque también es contar un solo grupo.
- 6 × 6 → 30 o 42: contó mal los grupos, aunque también es la tabla vecina (5 × 6, 7 × 6).
- `8 × 6 = 8 × 5 + _ = _` → 40: no agregó el grupo, aunque también es contar un grupo de menos.

Invertir el orden (poner los grupos donde va "en cada grupo") tiene su propia regla: no es un error de
cálculo, es leer mal el dibujo o el enunciado.
"""

from decimal import Decimal
from typing import Callable

from app.nucleo.errores import ReglaError
from app.nucleo.lecciones.naturales.formas_multiplicacion import (
    ARREGLO,
    CALCULO,
    CAMINO,
    CONMUTATIVA,
    DESCRIBIR,
    DOBLE,
    FALTANTE,
    HUECO_EN_CADA,
    HUECO_FALTANTE,
    HUECO_GRUPOS,
    HUECO_OPERADOR,
    HUECO_PARIDAD,
    HUECO_PASO,
    HUECO_RESULTADO,
    LONGITUD,
    OPCION_IMPAR,
    OPCION_PAR,
    PARES,
    PARTES,
    PASO,
    PLANTEO,
    SEMIRRECTA,
    SIGNO,
    SIGNO_SUMA,
    SUMA_REPETIDA,
    UN_GRUPO_MAS,
)
from app.nucleo.problema import ProblemaExpresion

PRODUCTOS = (CALCULO, SEMIRRECTA, ARREGLO, PLANTEO, SUMA_REPETIDA, DOBLE, LONGITUD)
# Formas donde se cuenta sobre el dibujo
CONTANDO = (SEMIRRECTA, ARREGLO, SUMA_REPETIDA, PLANTEO)


class _M:
    def __init__(self, p: ProblemaExpresion):
        d = p.datos
        self.a, self.b = d.get("en_cada", 0), d.get("grupos", 0)
        self.total = self.a * self.b
        self.vecino = self.b - d.get("cambio", 0)       # el producto que ya se sabe: 8 × 5
        self.signo = d.get("cambio", 0)
        self.partes = d.get("partes", [])
        self.n = d.get("n", 0)


Candidatos = Callable[[_M], list]


def _regla(nombre: str, descripcion: str, *casos: tuple[tuple[str, ...], str, Candidatos]) -> ReglaError:
    """Cada caso es (formas, hueco, función)."""
    def candidatos(p: ProblemaExpresion, hueco_id: str) -> list:
        if hueco_id not in p.huecos:
            return []
        salida = []
        for formas, hueco, fn in casos:
            if p.datos["forma"] in formas and hueco == hueco_id:
                salida += [x if isinstance(x, str) else Decimal(x) for x in fn(_M(p)) if isinstance(x, str) or x >= 0]
        return [x for x in salida if x != p.huecos[hueco_id].correcta]
    return ReglaError(f"{CAMINO}.{nombre}", descripcion, candidatos)


POR_CERO = _regla("por_cero_da_el_numero", "Creyó que multiplicar por 0 da el mismo número",
                  (PRODUCTOS, HUECO_RESULTADO, lambda c: [c.a + c.b] if c.total == 0 else []))
POR_UNO = _regla("por_uno_suma_1", "Al multiplicar por 1 sumó 1",
                 (PRODUCTOS, HUECO_RESULTADO, lambda c: [c.a + c.b] if 1 in (c.a, c.b) else []))
SUMO = _regla("sumo_en_vez_de_multiplicar", "Sumó los factores en vez de multiplicar",
              (PRODUCTOS, HUECO_RESULTADO, lambda c: [c.a + c.b]),
              ((SIGNO,), HUECO_OPERADOR, lambda c: ["suma"]),
              ((FALTANTE,), HUECO_FALTANTE, lambda c: [c.total + c.a]),
              ((UN_GRUPO_MAS,), HUECO_RESULTADO, lambda c: [c.a + c.b]),
              ((PARTES,), HUECO_RESULTADO, lambda c: [sum(x + y for x, y in c.partes)]))
RESTO = _regla("resto_en_vez_de_multiplicar", "Restó en vez de multiplicar",
               ((SIGNO,), HUECO_OPERADOR, lambda c: ["resta"]),
               ((FALTANTE,), HUECO_FALTANTE, lambda c: [c.total - c.a]))
MULTIPLICO = _regla("multiplico_en_vez_de_sumar", "Eligió multiplicar cuando había que sumar",
                    ((SIGNO_SUMA,), HUECO_OPERADOR, lambda c: ["por"]))
RESTO_SUMA = _regla("resto_en_vez_de_sumar", "Eligió restar cuando había que sumar",
                    ((SIGNO_SUMA,), HUECO_OPERADOR, lambda c: ["resta"]))
INVIRTIO = _regla("invirtio_grupos_y_elementos", "Cambió de lugar cuántos hay en cada grupo y cuántos grupos son",
                  ((DESCRIBIR, PLANTEO), HUECO_EN_CADA, lambda c: [c.b]),
                  ((DESCRIBIR, PLANTEO), HUECO_GRUPOS, lambda c: [c.a]))
PUSO_TOTAL = _regla("puso_el_total", "Escribió el total en lugar de un factor",
                    ((FALTANTE, CONMUTATIVA), HUECO_FALTANTE, lambda c: [c.total]),
                    ((DESCRIBIR, PLANTEO), HUECO_EN_CADA, lambda c: [c.total]),
                    ((DESCRIBIR, PLANTEO, PASO), HUECO_GRUPOS, lambda c: [c.total]),
                    ((UN_GRUPO_MAS,), HUECO_PASO, lambda c: [c.total]))
AGREGO_UNO = _regla("agrego_1_en_vez_de_un_grupo", "Agregó o quitó 1 en vez de un grupo entero",
                    ((UN_GRUPO_MAS,), HUECO_PASO, lambda c: [1]),
                    ((UN_GRUPO_MAS,), HUECO_RESULTADO, lambda c: [c.a * c.vecino + c.signo]))
NO_AGREGO = _regla("no_agrego_el_grupo", "Dejó el producto vecino sin agregar ni quitar el grupo",
                   ((UN_GRUPO_MAS,), HUECO_RESULTADO, lambda c: [c.a * c.vecino]))
AL_REVES = _regla("agrego_en_vez_de_quitar", "Agregó un grupo cuando había que quitarlo, o al revés",
                  ((UN_GRUPO_MAS,), HUECO_RESULTADO, lambda c: [c.a * (c.vecino - c.signo)]))
OLVIDO_PARTE = _regla("olvido_una_parte", "Calculó solo una de las dos partes",
                      ((PARTES,), HUECO_RESULTADO, lambda c: [x * y for x, y in c.partes]))
DE_CORRIDO = _regla("opero_de_corrido", "Hizo las operaciones de corrido, sin separar los dos productos",
                    ((PARTES,), HUECO_RESULTADO,
                     lambda c: [(c.partes[0][0] * c.partes[0][1] + c.partes[1][0]) * c.partes[1][1]]))
RECTANGULO = _regla("conto_el_espacio_vacio", "Multiplicó como si el arreglo fuera un solo rectángulo",
                    ((PARTES,), HUECO_RESULTADO,
                     lambda c: [max(x for x, _ in c.partes) * sum(y for _, y in c.partes)]))
COPIO = _regla("copio_un_factor", "Escribió uno de los factores",
               (PRODUCTOS, HUECO_RESULTADO, lambda c: [c.b, c.a]),
               ((FALTANTE,), HUECO_FALTANTE, lambda c: [c.a]),
               ((CONMUTATIVA,), HUECO_FALTANTE, lambda c: [c.b]),
               ((PASO,), HUECO_GRUPOS, lambda c: [c.a]),
               ((UN_GRUPO_MAS,), HUECO_PASO, lambda c: [c.b, c.vecino]))
GRUPOS = _regla("conto_mal_los_grupos", "Contó un grupo de más o de menos",
                ((*PRODUCTOS, UN_GRUPO_MAS), HUECO_RESULTADO, lambda c: [c.a * (c.b - 1), c.a * (c.b + 1)] if c.a else []),
                ((FALTANTE,), HUECO_FALTANTE, lambda c: [c.b - 1, c.b + 1]),
                ((DESCRIBIR, PLANTEO, PASO), HUECO_GRUPOS, lambda c: [c.b - 1, c.b + 1]),
                ((PARTES,), HUECO_RESULTADO,
                 lambda c: [sum(x * y for x, y in c.partes) + s * x for x, _ in c.partes for s in (-1, 1)]))
ELEMENTOS = _regla("conto_mal_cada_grupo", "Contó uno de más o de menos en cada grupo",
                   ((DESCRIBIR, PLANTEO), HUECO_EN_CADA, lambda c: [c.a - 1, c.a + 1]))
VECINA = _regla("tabla_vecina", "Usó la tabla de al lado (la del 5 o la del 7 en vez de la del 6)",
                ((*PRODUCTOS, UN_GRUPO_MAS), HUECO_RESULTADO, lambda c: [(c.a - 1) * c.b, (c.a + 1) * c.b]),
                ((CONMUTATIVA,), HUECO_FALTANTE, lambda c: [c.a - 1, c.a + 1]),
                ((UN_GRUPO_MAS,), HUECO_PASO, lambda c: [c.a - 1, c.a + 1]))
CONTEO = _regla("conto_uno_mas_o_menos", "Contó uno de más o de menos sobre el dibujo",
                (CONTANDO, HUECO_RESULTADO, lambda c: [c.total - 1, c.total + 1]))


def _paridad(c: _M) -> list[str]:
    return [OPCION_PAR.id if c.n % 2 else OPCION_IMPAR.id]


PRIMERA_CIFRA = _regla("paridad_por_la_primera_cifra", "Para saber si es par miró las decenas y no las unidades",
                       ((PARES,), HUECO_PARIDAD,
                        lambda c: _paridad(c) if c.n >= 10 and (c.n // 10) % 2 != c.n % 2 else []))
PARIDAD = _regla("confundio_par_e_impar", "Confundió los números pares con los impares",
                 ((PARES,), HUECO_PARIDAD, _paridad))

REGLAS_MULTIPLICACION = (
    POR_CERO, POR_UNO, SUMO, INVIRTIO, PUSO_TOTAL, AGREGO_UNO, NO_AGREGO, AL_REVES, OLVIDO_PARTE, DE_CORRIDO,
    RECTANGULO, COPIO, GRUPOS, ELEMENTOS, VECINA, RESTO, CONTEO, PRIMERA_CIFRA, PARIDAD,
    MULTIPLICO, RESTO_SUMA,
)
# Copiar un número y contar mal sobre el dibujo pasan en cualquier lección: no cuentan como propios
PREFERIDAS_MULTIPLICACION = frozenset(
    r.codigo for r in REGLAS_MULTIPLICACION if r not in (COPIO, PUSO_TOTAL, CONTEO, RESTO, MULTIPLICO, RESTO_SUMA))
