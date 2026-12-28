"""
Base de los generadores de multiplicación (2.º grado, fase 8c): qué tabla y qué factor toca, según los
problemas recientes del estudiante, y las comprobaciones comunes. Las formas y los dibujos están en
formas_multiplicacion.py, los errores en reglas_multiplicacion.py y las pistas en pistas_multiplicacion.py.
"""

from __future__ import annotations

import random
from decimal import Decimal
from typing import Any, Optional

from app.nucleo.equilibrio import SIN_RECIENTES, Recientes, elegir_equilibrado
from app.nucleo.lecciones.naturales.comun import (
    HUECO_FALTANTE,
    HUECO_OPERADOR,
    HUECO_PASO,
    HUECO_RESULTADO,
    elegir,
)
from app.nucleo.lecciones.naturales.formas_multiplicacion import (
    ARREGLO,
    CALCULO,
    CAMINO,
    CONMUTATIVA,
    DOBLE,
    FALTANTE,
    HUECO_EN_CADA,
    HUECO_GRUPOS,
    HUECO_PARIDAD,
    OPCION_POR,
    OPCION_SUMA,
    PARES,
    PARTES,
    SEMIRRECTA,
    SIGNO,
    SIGNO_SUMA,
    cabe_en_recipientes,
    dibujo_arreglo,
    dibujo_grupos,
    dibujo_saltos,
    doble,
    faltante,
    producto,
    signo,
    signo_suma,
    signo_suma_unico,
    signo_unico,
)
from app.nucleo.lecciones.naturales.numeracion import GeneradorNumeracion, PlanteoNum
from app.nucleo.lecciones.naturales.pistas_multiplicacion import pista_multiplicacion
from app.nucleo.lecciones.naturales.reglas_multiplicacion import (
    PREFERIDAS_MULTIPLICACION,
    REGLAS_MULTIPLICACION,
)
from app.nucleo.modos import ModosProblema
from app.nucleo.problema import Problema, ProblemaExpresion

# ─── Base de los generadores ─────────────────────────────────────────────────

FACTORES = tuple(range(1, 11))
# El 1 y el 10 salen menos: son los fáciles de cada tabla
PESOS_FACTOR = {1: 0.05, 2: 0.08, 3: 0.1, 4: 0.1, 5: 0.1, 6: 0.12, 7: 0.13, 8: 0.13, 9: 0.12, 10: 0.07}
FACTOR_ALTO = 6
# Con el signo oculto, de cada tres problemas uno es una suma (fase 8d)
PROPORCION_SUMAS = 1 / 3
EMPUJE = 4


def otro_factor(datos: dict[str, Any]) -> int:
    """El factor que no es el de la tabla."""
    a, b = datos["en_cada"], datos["grupos"]
    return b if a == datos["tabla"] else a


class GeneradorMultiplicacion(GeneradorNumeracion):
    """Cada lección define:

    - ESTRATOS: {estrato: peso}; lo que tiene que aparecer siempre entre los problemas que mira el dominio
      (una tabla, un grupo de tablas o, en U5 L1, una forma). None: problemas sin estrato;
    - planteo_de(rng, estrato, recientes) → PlanteoNum, y estrato(datos), su inversa;
    - rango_ok(datos, forma)."""

    caminos = (CAMINO,)
    usa_recientes = True
    ESTRATOS: dict[Any, float] = {}
    # ¿Los prerrequisitos traen "completar a 10" (1.º U5 L2)? Si no, las sumas del signo oculto no llevan
    SUMAS_LLEVANDO = False

    REGLAS = REGLAS_MULTIPLICACION
    reglas_preferidas = PREFERIDAS_MULTIPLICACION

    def pista(self, problema: Problema, nivel: int) -> str:
        return pista_multiplicacion(problema, nivel)

    # --- Lo propio de la lección ---

    def planteo_de(self, rng: random.Random, estrato: Any, recientes: Recientes) -> PlanteoNum:   # pragma: no cover
        raise NotImplementedError

    def estrato(self, datos: dict[str, Any]) -> Any:
        return datos.get("tabla")

    # --- Generación ---

    def generar(self, rng: random.Random, modos: ModosProblema) -> Problema:
        return self.generar_equilibrado(rng, modos, SIN_RECIENTES)

    def generar_equilibrado(self, rng: random.Random, modos: ModosProblema, recientes: Recientes) -> Problema:
        pesos = self.ESTRATOS
        oculto = self.admite_signo_oculto and not modos.mostrar_signo
        if oculto:
            # La suma ocupa el lugar de "un problema sin tabla": gasta un puesto de la ventana, y
            # elegir_equilibrado solo la admite si las tablas que faltan todavía caben.
            tablas = {e: x for e, x in pesos.items() if e is not None}
            pesos = {**tablas, None: sum(tablas.values()) * self.peso_sumas(recientes)}
        estrato = elegir_equilibrado(rng, pesos, [self.estrato(d) for d in recientes.datos], recientes.ventana)
        if oculto and estrato is None:
            return self._armar(self.suma_oculta(rng, recientes), modos, rng)
        pl = self.planteo_de(rng, estrato, recientes)
        if oculto:
            # En "el triple de 4" la tabla no es el primer factor: no sirve para `4 _ 3 = 12`
            while pl.forma == DOBLE or not signo_unico(pl.datos["en_cada"], pl.datos["grupos"]):
                pl = self.planteo_de(rng, estrato, recientes)
            pl = signo(pl.datos["en_cada"], pl.datos["grupos"], tabla=pl.datos["tabla"])
        elif pl.forma == CALCULO and modos.mostrar_iconos and self.admite_iconos:
            a, b = pl.datos["en_cada"], pl.datos["grupos"]
            if cabe_en_recipientes(a, b):
                pl.presentacion = dibujo_grupos(a, b)
        return self._armar(pl, modos, rng)

    @staticmethod
    def peso_sumas(recientes: Recientes) -> float:
        """Cuánto pesa la suma frente a todas las tablas juntas. A veces no cabe (tiene que salir una tabla): para
        acercarse al tercio, pesa más mientras vaya atrasada entre los últimos problemas con el signo oculto."""
        formas = [d.get("forma") for d in recientes.datos if d.get("forma") in (SIGNO, SIGNO_SUMA)]
        atrasada = formas.count(SIGNO_SUMA) < len(formas) * PROPORCION_SUMAS
        return PROPORCION_SUMAS / (1 - PROPORCION_SUMAS) * (EMPUJE if atrasada else 1)

    def suma_conocida(self, a: int, b: int) -> bool:
        """6 + 3, 6 + 4 y 10 + 7 son de 1.º U3 y U5 L1; 6 + 7 pide saber completar a 10."""
        return self.SUMAS_LLEVANDO or a + b <= 10 or 10 in (a, b)

    def suma_oculta(self, rng: random.Random, recientes: Recientes) -> PlanteoNum:
        """`6 _ 4 = 10`, con los mismos números que tendría una multiplicación de la lección: así los números
        no dicen qué signo es."""
        tablas = {e: x for e, x in self.ESTRATOS.items() if e is not None}
        while True:
            pl = self.planteo_de(rng, elegir(rng, list(tablas), list(tablas.values())), recientes)
            a, b = pl.datos["en_cada"], pl.datos["grupos"]
            # El doble tiene la tabla en segundo lugar: sus números no son los de `4 _ 3 = 12`
            if pl.forma != DOBLE and signo_suma_unico(a, b) and self.suma_conocida(a, b):
                return signo_suma(a, b)

    def factor(self, rng: random.Random, tabla: int, recientes: Recientes,
               pesos: Optional[dict[int, float]] = None) -> int:
        """El otro factor: distinto de los recientes de esa tabla y, si el último fue de 5 o menos, alto.
        Así cada tabla se practica también con 6, 7, 8 y 9, que son los difíciles."""
        pesos = pesos or PESOS_FACTOR
        usados = [otro_factor(d) for d in recientes.datos if d.get("tabla") == tabla]
        posibles = [k for k in pesos if k not in usados] or list(pesos)
        if usados and usados[-1] < FACTOR_ALTO:
            posibles = [k for k in posibles if k >= FACTOR_ALTO] or posibles
        return elegir(rng, posibles, [pesos[k] for k in posibles])

    # --- Comprobaciones ---

    def en_rango(self, problema: Problema) -> bool:
        if problema.datos.get("forma") != SIGNO_SUMA:
            return super().en_rango(problema)
        a, b = problema.datos["numeros"]
        # Los mismos números que `a _ b` con la respuesta ×
        return (self.admite_signo_oculto and self.coherente(problema) and self.suma_conocida(a, b)
                and any(self.rango_ok({"en_cada": a, "grupos": b, "tabla": t}, SIGNO) for t in (a, b)))

    def coherente(self, problema: ProblemaExpresion) -> bool:
        """Los huecos salen de los datos."""
        d, forma = problema.datos, problema.datos["forma"]
        correctas = {h.id: h.correcta for h in problema.huecos.values()}
        if forma == PARES:
            return correctas == {HUECO_PARIDAD: "impar" if d["n"] % 2 else "par"}
        if forma == PARTES:
            return correctas == {HUECO_RESULTADO: sum(a * b for a, b in d["partes"])}
        if forma == SIGNO_SUMA:
            return signo_suma_unico(*d["numeros"]) and correctas == {HUECO_OPERADOR: OPCION_SUMA.id}
        a, b = d["en_cada"], d["grupos"]
        if forma == SIGNO:
            return signo_unico(a, b) and correctas == {HUECO_OPERADOR: OPCION_POR.id}
        esperadas = {HUECO_EN_CADA: a, HUECO_GRUPOS: b, HUECO_RESULTADO: a * b, HUECO_PASO: a,
                     HUECO_FALTANTE: a if forma == CONMUTATIVA else b}
        return bool(correctas) and all(esperadas[h] == v for h, v in correctas.items())

    def es_valido(self, valor_: Decimal) -> bool:
        return 0 <= valor_ <= 199 and valor_ == valor_.to_integral_value()


class GeneradorTablas(GeneradorMultiplicacion):
    """U5 L2 y U7 L1: `tabla × n`, con las formas de FORMAS."""

    admite_signo_oculto = True
    admite_iconos = True

    def planteo_de(self, rng, estrato, recientes):
        if estrato is None:
            return self.sin_tabla(rng, recientes)
        formas = self.formas_de(estrato)
        forma = elegir(rng, list(formas), list(formas.values()))
        a, b = self.factores(rng, estrato, forma, recientes)
        if forma == FALTANTE:
            return faltante(a, b, tabla=estrato)
        if forma == DOBLE:
            return doble(a, b)
        dibujo = {SEMIRRECTA: dibujo_saltos, ARREGLO: lambda x, y: dibujo_arreglo([(x, y)])}.get(forma)
        situacion = {SEMIRRECTA: "saltos_iguales", ARREGLO: "arreglo_columnas"}.get(forma, "grupos_iguales")
        return producto(a, b, forma, tabla=estrato, presentacion=dibujo(a, b) if dibujo else None, situacion=situacion)

    def formas_de(self, tabla: int) -> dict[str, float]:
        return self.FORMAS

    def factores(self, rng, tabla, forma, recientes) -> tuple[int, int]:
        return tabla, self.factor(rng, tabla, recientes)

    def sin_tabla(self, rng, recientes) -> PlanteoNum:      # pragma: no cover
        raise NotImplementedError
