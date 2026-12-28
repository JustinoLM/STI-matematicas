"""
g2-u09-l02 "Reconozcamos patrones y secuencias numéricas" (2.º grado, unidad 9).

Primera lección del camino naturales.secuencias. Panamáticas 2.º, U9 L2: secuencias que suben o bajan
siempre lo mismo (0, 3, 6…; 19, 23, 27…; 212, 202, 192…; 821, 828…), con huecos en distintas
posiciones, y reconocer el patrón. Solo patrones numéricos: los de figuras o colores quedan fuera.

- "secuencia" (75 %): `19, 23, _, 31, 35`. El hueco va en cualquier posición, también la primera; dos
  huecos en un 25 %. Nunca faltan tantos que no se vean dos términos seguidos.
- "patron" (25 %): `5, 9, 13, 17 · Cada vez _ _`: elige el signo y cuánto cambia.
- Paso: 1 (5 %), 2 (15 %), 3 (15 %), 4 (15 %), 5 (15 %), 7 (10 %), 10 (20 %) y 20 (5 %). No empieza
  siempre en un múltiplo del paso. Descendentes en un 40 %.
- Rango: hasta 99 en un 60 % (6 términos) y de 100 a 999 en un 40 % (5 términos).

A diferencia de 1.º (g1-u04-l03) y de g2-u01-l04, el enunciado no dice de cuánto en cuánto se cuenta.
"""

from __future__ import annotations

import random
from decimal import Decimal

from app.nucleo.errores import ReglaError
from app.nucleo.lecciones.naturales.comun import (
    HUECO_OPERADOR,
    HUECO_PASO,
    OPCION_DE_SIGNO,
    OPCION_RESTA,
    OPCION_SUMA,
    OPCIONES_SUMA_RESTA,
    RESTA,
    SUMA,
)
from app.nucleo.lecciones.naturales.numeracion import (
    SECUENCIA,
    GeneradorNumeracion,
    PlanteoNum,
    _hn,
    _n,
    indice_termino,
    secuencia,
    terminos,
)
from app.nucleo.problema import HuecoOpcion, RefHueco, Texto

CAMINO = "naturales.secuencias"
PATRON = "patron"


# ─── Reglas de error ─────────────────────────────────────────────────────────

class _S:
    """`vecino` es el término de al lado que sirve de partida (el anterior; para el primero, el siguiente)
    y `cambio` lo que hay que sumarle para llegar a la respuesta."""

    def __init__(self, p, hueco_id: str):
        d = p.datos
        self.salto, self.terminos = d["salto"], terminos(d)
        self.correcta = int(p.huecos[hueco_id].correcta) if hueco_id != HUECO_OPERADOR else 0
        i = indice_termino(hueco_id)
        if i is not None:
            self.vecino = self.terminos[i - 1] if i else self.terminos[1]
            self.cambio = self.correcta - self.vecino
            self.signo = 1 if self.cambio > 0 else -1


def _regla(nombre: str, descripcion: str, forma: str, fn, hueco: str = "") -> ReglaError:
    def candidatos(p, hueco_id: str) -> list:
        if p.datos["forma"] != forma or hueco_id not in p.huecos or (hueco and hueco_id != hueco):
            return []
        return [x if isinstance(x, str) else Decimal(x) for x in fn(_S(p, hueco_id)) if isinstance(x, str) or x >= 0]
    return ReglaError(f"{CAMINO}.{nombre}", descripcion, candidatos)


def _otros_pasos(paso: int) -> list[int]:
    """Los que se confunden con el paso: uno más, uno menos, y 5, 10 o 20 entre sí."""
    salida = [paso + 1, paso - 1] if paso < 10 else {10: [5, 9, 11, 20], 20: [10, 2]}[paso]
    return [k for k in [*salida, *([10] if paso == 5 else [])] if k > 1]


def _otro_paso(c: _S) -> list[int]:
    return [c.vecino + c.signo * k for k in _otros_pasos(abs(c.salto))]


def _sin_cambiar(c: _S) -> list[int]:
    """39 + 3 → 32: hizo las unidades y no cambió la decena; o la centena (195 + 10 → 105)."""
    x = c.vecino // 100 * 100 + c.vecino // 10 % 10 * 10 + c.correcta % 10
    y = c.vecino // 100 * 100 + c.correcta % 100
    return [k for k in (x, y) if k not in (c.correcta, c.vecino)]


SUMO_1 = _regla("sumo_1_en_vez_del_paso", "Sumó o restó 1 en vez del paso de la secuencia", SECUENCIA,
                lambda c: [c.vecino + c.signo] if abs(c.salto) > 1 else [])
REPITIO = _regla("repitio_el_anterior", "Repitió el número de al lado", SECUENCIA, lambda c: [c.vecino])
AL_REVES = _regla("sentido_contrario", "Siguió en el sentido contrario", SECUENCIA, lambda c: [c.vecino - c.cambio])
OTRO_PASO = _regla("uso_otro_paso", "Usó otro paso: no contó bien cuánto cambia cada vez", SECUENCIA, _otro_paso)
SE_SALTO = _regla("se_salto_un_termino", "Se saltó un término de la secuencia", SECUENCIA,
                  lambda c: [c.vecino + 2 * c.cambio])
NO_CAMBIO = _regla("no_cambio_la_decena", "Al pasar de decena o de centena no la cambió", SECUENCIA, _sin_cambiar)

PATRON_SENTIDO = _regla("patron_al_reves", "Dijo que la secuencia baja cuando sube, o al revés", PATRON,
                        lambda c: [OPCION_RESTA.id if c.salto > 0 else OPCION_SUMA.id], HUECO_OPERADOR)
PATRON_TERMINO = _regla("patron_copio_un_termino", "Escribió un número de la secuencia en vez de cuánto cambia", PATRON,
                        lambda c: [t for t in c.terminos[:2]], HUECO_PASO)
PATRON_CUENTA = _regla("patron_mal_contado", "Contó uno de más o de menos entre un término y el siguiente", PATRON,
                       lambda c: [c.correcta + 1, *([c.correcta - 1] if c.correcta > 1 else [])], HUECO_PASO)
PATRON_DOBLE = _regla("patron_entre_no_vecinos", "Comparó dos términos que no están seguidos", PATRON,
                      lambda c: [2 * c.correcta], HUECO_PASO)

REGLAS_SECUENCIAS = (SUMO_1, REPITIO, AL_REVES, OTRO_PASO, SE_SALTO, NO_CAMBIO, PATRON_SENTIDO, PATRON_CUENTA,
                     PATRON_DOBLE, PATRON_TERMINO)
PREFERIDAS_SECUENCIAS = frozenset(r.codigo for r in (SUMO_1, REPITIO, AL_REVES, OTRO_PASO))


# ─── Generador ───────────────────────────────────────────────────────────────

def patron(inicio: int, salto: int, largo: int) -> PlanteoNum:
    """`5, 9, 13, 17 · Cada vez _ _` (el signo y cuánto cambia)."""
    segs = []
    for i in range(largo):
        segs += [*([Texto(",")] if i else []), _n(inicio + salto * i)]
    segs += [Texto("."), Texto("Cada vez"), RefHueco(HUECO_OPERADOR), RefHueco(HUECO_PASO)]
    huecos = {HUECO_OPERADOR: HuecoOpcion(HUECO_OPERADOR, OPCIONES_SUMA_RESTA, OPCION_DE_SIGNO[SUMA if salto > 0 else RESTA]),
              HUECO_PASO: _hn(HUECO_PASO, abs(salto))}
    return PlanteoNum(PATRON, segs, huecos, {"inicio": inicio, "salto": salto, "largo": largo}, situacion="patron_cuanto")


class PatronesYSecuencias(GeneradorNumeracion):
    leccion_id = "g2-u09-l02"
    caminos = (CAMINO,)
    version = 1
    FORMAS = {SECUENCIA: 0.75, PATRON: 0.25}
    PASOS = {1: 0.05, 2: 0.15, 3: 0.15, 4: 0.15, 5: 0.15, 7: 0.1, 10: 0.2, 20: 0.05}
    PROPORCION_DESCENDENTE = 0.4
    PROPORCION_TRES_CIFRAS = 0.4
    PROPORCION_DOS_HUECOS = 0.25
    REGLAS = REGLAS_SECUENCIAS
    reglas_preferidas = PREFERIDAS_SECUENCIAS

    def datos(self, rng: random.Random, largo_corto: int, largo_grande: int) -> tuple[int, int, int]:
        paso = rng.choices(list(self.PASOS), weights=list(self.PASOS.values()))[0]
        grande = rng.random() < self.PROPORCION_TRES_CIFRAS
        largo = largo_grande if grande else largo_corto
        if not grande and paso * (largo - 1) > 99:
            largo = 99 // paso + 1                    # de 20 en 20 hasta 99 caben 5
        lo, hi = (100, 999) if grande else (0, 99)
        inicio = rng.randint(lo, hi - paso * (largo - 1))
        if rng.random() < self.PROPORCION_DESCENDENTE:
            return inicio + paso * (largo - 1), -paso, largo
        return inicio, paso, largo

    def forma_secuencia(self, rng: random.Random) -> PlanteoNum:
        inicio, salto, largo = self.datos(rng, 6, 5)
        cuantos = 2 if rng.random() < self.PROPORCION_DOS_HUECOS else 1
        while True:
            en = sorted(rng.sample(range(largo), cuantos))
            if any(i not in en and i + 1 not in en for i in range(largo - 1)):
                break
        pl = secuencia(inicio, salto, largo, en, desde_el_primero=True)
        pl.situacion, pl.cantidades = "patron_completar", []
        return pl

    def forma_patron(self, rng: random.Random) -> PlanteoNum:
        return patron(*self.datos(rng, 4, 4))

    def rango_ok(self, datos, forma):
        return (forma in self.FORMAS and abs(datos["salto"]) in self.PASOS
                and all(0 <= t <= 999 for t in terminos(datos)))

    def coherente(self, problema):
        if problema.datos["forma"] != PATRON:
            return super().coherente(problema)
        salto = problema.datos["salto"]
        return (problema.huecos[HUECO_PASO].correcta == abs(salto)
                and problema.huecos[HUECO_OPERADOR].correcta == OPCION_DE_SIGNO[SUMA if salto > 0 else RESTA])

    def pista(self, problema, nivel: int) -> str:
        d = problema.datos
        ts, paso, sube = terminos(d), abs(d["salto"]), d["salto"] > 0
        # Dos términos seguidos que se ven
        ocultos = {indice_termino(h) for h in problema.huecos}
        i = next(k for k in range(len(ts) - 1) if k not in ocultos and k + 1 not in ocultos)
        x, y = ts[i], ts[i + 1]
        if nivel == 1:
            return "Mira dos números seguidos: ¿el segundo es mayor o menor?, ¿cuánto cambia?"
        if d["forma"] == PATRON:
            return (f"De {x} a {y}: los números {'suben' if sube else 'bajan'}." if nivel == 2 else
                    f"Las unidades no cambian. ¿Cuántas decenas hay de {min(x, y)} a {max(x, y)}?" if paso % 10 == 0
                    else f"Cuenta de uno en uno desde {min(x, y)} hasta {max(x, y)}: ¿cuántos números avanzas?")
        if nivel == 2:
            return f"De {x} a {y}, los números {'suben' if sube else 'bajan'} de {paso} en {paso}."
        k = min(j for j in ocultos if j is not None)
        if k == 0:
            return f"El número que falta va antes del {ts[1]}: {ts[1]} {RESTA if sube else SUMA} {paso}." \
                if 1 not in ocultos else f"Vuelve atrás de {paso} en {paso} desde el {ts[2]}."
        return f"Después del {ts[k - 1]}: {ts[k - 1]} {SUMA if sube else RESTA} {paso}. ¿Qué número es?"
