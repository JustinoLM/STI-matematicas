"""
Pistas de la multiplicación (fase 8c), sin dar nunca el resultado.

Nivel 1: los grupos o la suma repetida. Nivel 2: contar de cuánto en cuánto. Nivel 3: casi la respuesta, el
producto vecino y un grupo más. El orden es siempre "en cada grupo × grupos".
"""

from app.nucleo.lecciones.naturales.formas_multiplicacion import (
    CONMUTATIVA,
    DESCRIBIR,
    DOBLE,
    FALTANTE,
    LONGITUD,
    PARES,
    PARTES,
    PASO,
    PLANTEO,
    SIGNO,
    SIGNO_SUMA,
    UN_GRUPO_MAS,
)
from app.nucleo.problema import ProblemaExpresion


def grupos_de(b: int, a: int) -> str:
    return f"{b} {'grupo' if b == 1 else 'grupos'} de {a}"


def _suma(a: int, b: int, maximo: int = 5) -> str:
    """`6 + 6 + 6 + …` (completa si es corta)."""
    return " + ".join([str(a)] * b) if b <= maximo else " + ".join([str(a)] * 3) + " + …"


def _saltos(a: int, b: int) -> str:
    """Los primeros de la cuenta, sin llegar al resultado: `6, 12, 18…`"""
    vistos = [str(a * k) for k in range(1, min(3, b - 1) + 1)]
    return ", ".join(vistos) + "…"


def _producto(a: int, b: int) -> tuple[str, str, str]:
    if a == 0:
        return (f"{grupos_de(b, 0)}: cada grupo está vacío.", "Suma 0 las veces que quieras: 0 + 0 + 0…",
                f"Los {b} grupos están vacíos. ¿Cuántos hay en total?" if b > 1 else "El grupo está vacío. ¿Cuántos hay?")
    if b == 0:
        return (f"En cada grupo irían {a}, pero hay 0 grupos.", f"1 grupo de {a} son {a}. Aquí no hay ni un grupo.",
                "Si no hay ningún grupo, ¿cuántos hay en total?")
    if b == 1:
        return (f"Es un solo grupo con {a}.", "Con un solo grupo no hay nada que repetir.",
                f"2 grupos de {a} son {2 * a}. Aquí hay un grupo menos.")
    if a == 1:
        return (f"Son {b} grupos con 1 en cada uno.", f"Cuenta de 1 en 1, {b} veces.",
                f"1 × {b - 1} = {b - 1}. Agrega un grupo más de 1.")
    return (f"Son {b} grupos con {a} en cada uno: {_suma(a, b)}", f"Cuenta de {a} en {a}, {b} veces: {_saltos(a, b)}",
            f"{a} × {b - 1} = {a * (b - 1)}. Agrega un grupo más de {a}.")


def _faltante(a: int, b: int) -> tuple[str, str, str]:
    total = a * b
    if b == 1:
        return (f"¿Cuántos grupos de {a} caben en {total}?", f"Cuenta de {a} en {a} hasta llegar a {total}.",
                f"Con 2 grupos de {a} ya serían {2 * a}: es demasiado.")
    return (f"¿Cuántos grupos de {a} hacen {total}?",
            f"Cuenta de {a} en {a} hasta llegar a {total} y fíjate cuántas veces contaste: {_saltos(a, b)}",
            f"{a} × {b - 1} = {a * (b - 1)}. Para llegar a {total} falta un grupo.")


def _comparar_signo(a: int, b: int, resultado: int) -> str:
    return f"Compara {a} y {b} con {resultado}: ¿el resultado es mayor, menor o igual?"


def _textos(p: ProblemaExpresion) -> tuple[str, str, str]:
    d = p.datos
    forma = d["forma"]
    if forma == PARES:
        n = d["n"]
        return ("Un número es par si se puede repartir en parejas sin que sobre ninguno.",
                "Mira solo las unidades: con 0, 2, 4, 6 u 8 el número es par.",
                f"{n} termina en {n % 10}. ¿Está entre 0, 2, 4, 6 y 8?")
    if forma == PARTES:
        (a1, b1), (a2, b2) = d["partes"]
        return ("El arreglo tiene dos partes de distinto color. Calcula cada una y suma.",
                f"Una parte tiene {b1} columnas de {a1} y la otra {b2} columnas de {a2}.",
                f"{a1} × {b1} = {a1 * b1}. Falta sumarle {a2} × {b2}.")
    if forma == SIGNO_SUMA:
        a, b = d["numeros"]
        # Las mismas dos primeras que con ×, cada una descarta el otro signo: la pista tampoco delata cuál es
        return (_comparar_signo(a, b, a + b), f"Prueba multiplicando: {a} × {b} = {a * b}.",
                f"Prueba juntando {a} y {b}. ¿Cuántos son?")
    a, b = d["en_cada"], d["grupos"]
    base = _producto(a, b)
    if forma == DESCRIBIR:
        return ("Todos los grupos tienen la misma cantidad.", "Primero cuenta lo que hay dentro de un solo grupo.",
                "Después cuenta los grupos, no lo que tienen dentro.")
    if forma == PASO:
        return (f"Se suma {a} varias veces. Cada {a} es un grupo.", f"Cuenta cuántas veces está escrito el {a} en la suma.",
                f"{a} × {b - 1} sería sumar {a} solo {b - 1} {'vez' if b == 2 else 'veces'}. Aquí hay una más.")
    if forma == PLANTEO:
        return ("Primero va cuántos hay en cada grupo y después cuántos grupos son.",
                "Para el total, suma lo que hay en un grupo una vez por cada grupo.",
                f"Con un grupo menos, el total sería {a * (b - 1)}. Agrega el grupo que falta." if b > 2 else
                "Cuenta lo de un grupo y sigue contando con lo del otro.")
    if forma == SIGNO:
        return (_comparar_signo(a, b, a * b),
                f"Prueba sumando: {a} + {b} = {a + b}.", f"Prueba con {grupos_de(b, a)}. ¿Cuántos son?")
    if forma == FALTANTE:
        return _faltante(a, b)
    if forma == CONMUTATIVA:
        return ("Si cambias el orden de los factores, el resultado no cambia.",
                "A los dos lados del = van los mismos dos números.", f"De un lado están el {a} y el {b}. Del otro ya está el {b}.")
    if forma == UN_GRUPO_MAS:
        vecino, mas = b - d["cambio"], d["cambio"] > 0
        return (f"{b} grupos son {'uno más' if mas else 'uno menos'} que {vecino}.",
                f"No se {'suma' if mas else 'resta'} 1: se {'suma' if mas else 'resta'} un grupo entero. "
                "¿Cuántos hay en un grupo?",
                f"{a} × {vecino} = {a * vecino}. {'Agrégale' if mas else 'Quítale'} lo que hay en un grupo.")
    if forma == LONGITUD:
        return (f"El pedazo de {a} cm se repite {b} veces: {_suma(a, b)}", base[1], base[2])
    if forma == DOBLE:
        return (f"Es {b} veces {a}: {_suma(a, b)}", base[1], base[2])
    return base


def pista_multiplicacion(problema, nivel: int) -> str:
    return _textos(problema)[nivel - 1]
