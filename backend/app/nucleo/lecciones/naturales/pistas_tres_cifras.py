"""
Pistas de numeración con 3 cifras (2.º grado, fase 8a). Nivel 1: estrategia; 2: paso a paso; 3: casi
la respuesta. Mirar siempre de izquierda a derecha: centenas, decenas y unidades.
"""

from app.nucleo.lecciones.naturales.comun import cuenta
from app.nucleo.lecciones.naturales.numeracion import (
    COMPARAR,
    FORMAR_FALTANTE,
    LEER,
    NOMBRE,
    ORDENAR,
    UBICAR,
)
from app.nucleo.lecciones.naturales.pistas_numeracion import pista_numeracion
from app.nucleo.lecciones.naturales.tres_cifras import (
    BLOQUES,
    CENTENAS,
    COMPONER_CENTENAS,
    DESCOMPONER_CENTENAS,
    EQUIVALENCIA,
    ESCALAS,
    FORMAR_PARTES,
    cifras,
    valores,
)
from app.nucleo.problema import Problema


def _partes(n: int) -> str:
    """"300, 50 y 2", "300 y 5", "400"."""
    vs = [str(v) for v in valores(n)]
    return vs[0] if len(vs) == 1 else f"{', '.join(vs[:-1])} y {vs[-1]}"


def _lugares(n: int) -> str:
    c, d, u = cifras(n)
    return f"{cuenta(c, 'centena', 'centenas')}, {cuenta(d, 'decena', 'decenas')} y {cuenta(u, 'unidad', 'unidades')}"


def _escribir(n: int) -> str:
    _, d, u = cifras(n)
    if d == u == 0:
        # Decir la cifra y los ceros sería dar el número entero
        return "Solo hay centenas. ¿Qué cifra se escribe en las decenas y en las unidades cuando no hay ninguna?"
    if d == 0 or u == 0:
        cuales = "decenas sueltas" if d == 0 else "unidades sueltas"
        return f"Son {_partes(n)}. No hay {cuales}: ahí se escribe 0."
    return f"Son {_partes(n)}. Escribe una cifra en cada lugar."


def _comparar(a: int, b: int) -> dict[int, str]:
    if len(str(a)) != len(str(b)):
        return {1: "Mira cuántas cifras tiene cada número.",
                2: "Un número de 3 cifras tiene centenas; uno de 2 cifras no.",
                3: "El de 3 cifras es mayor. El símbolo abre su boca hacia el mayor."}
    (ca, da, ua), (cb, db, ub) = cifras(a), cifras(b)
    pistas = {1: "Mira primero las centenas; si son iguales, las decenas; al final, las unidades."}
    if ca != cb:
        pistas[2] = f"{a} tiene {cuenta(ca, 'centena', 'centenas')} y {b} tiene {cb}."
    elif da != db:
        pistas[2] = f"Las centenas son iguales. Compara las decenas: {da} y {db}."
    else:
        pistas[2] = f"Las centenas y las decenas son iguales. Compara las unidades: {ua} y {ub}."
    pistas[3] = "El símbolo abre su boca hacia el número mayor. Si son iguales, usa =."
    return pistas


def pista_tres_cifras(p: Problema, nivel: int) -> str:
    d = p.datos
    forma = d["forma"]
    if forma == BLOQUES:
        c, dec, u = cifras(d["n"])
        if d["n"] == 100:
            return {1: "Mira qué bloques hay: ¿placas, barras o cubos?",
                    2: "La placa tiene 10 filas y cada fila tiene 10 cubitos.",
                    3: "Cuenta los cubitos de 10 en 10, una vez por cada fila."}[nivel]
        return {1: "Cada placa vale 100, cada barra vale 10 y cada cubo vale 1.",
                2: f"Hay {cuenta(c, 'placa', 'placas')}, {cuenta(dec, 'barra', 'barras')} y {cuenta(u, 'cubo', 'cubos')}.",
                3: _escribir(d["n"])}[nivel]
    if forma == NOMBRE:
        c, _, _ = cifras(d["n"])
        return {1: "Primero se dicen las centenas, luego las decenas y las unidades.",
                2: "Busca primero la parte que dice las centenas: esa cifra va a la izquierda.",
                3: _escribir(d["n"])}[nivel]
    if forma in (COMPONER_CENTENAS, FORMAR_PARTES):
        return {1: "Las centenas van primero, luego las decenas y al final las unidades.",
                2: f"Son {_lugares(d['n'])}." if forma == FORMAR_PARTES else
                   "Haz tres casitas: centenas, decenas y unidades. Escribe una cifra en cada una.",
                3: _escribir(d["n"])}[nivel]
    if forma == CENTENAS:
        return {1: "La primera cifra dice las centenas; la segunda, las decenas; la tercera, las unidades.",
                2: f"Lee {d['n']} cifra por cifra, de izquierda a derecha.",
                3: "Copia cada cifra en su lugar, en el mismo orden. El 0 también se escribe."}[nivel]
    if forma == DESCOMPONER_CENTENAS:
        n = d["n"]
        return {1: "Separa el número en centenas completas, decenas completas y unidades.",
                2: f"En {n}, la primera cifra son las centenas, la segunda las decenas y la tercera las unidades.",
                3: "Cada centena vale 100, cada decena vale 10 y cada unidad vale 1. ¿Cuánto vale cada parte?"}[nivel]
    if forma == EQUIVALENCIA:
        if d["tipo"] == "centena_en_unidades":
            return {1: "Imagina una placa cuadrada llena de cubitos: es una centena.",
                    2: "La placa tiene 10 filas y cada fila tiene 10 cubitos.",
                    3: "Cuenta los cubitos de 10 en 10, una vez por cada fila."}[nivel]
        if d["tipo"] == "diez_decenas":
            return {1: "Una decena son 10 unidades.", 2: "Cuenta de 10 en 10. Levanta un dedo cada vez.",
                    3: "Cuando levantes todos los dedos, ¿a qué número llegaste?"}[nivel]
        return {1: "Piensa cuántas decenas hacen falta para formar 100.",
                2: "Cuenta de 10 en 10 hasta llegar a 100. Levanta un dedo cada vez.",
                3: "¿Cuántos dedos levantaste para llegar a 100?"}[nivel]
    if forma == FORMAR_FALTANTE:
        a, falta = d["numeros"]
        if falta % 10 == 0:
            return {1: f"Cuenta de 10 en 10 desde {a} hasta {a + falta}.",
                    2: f"{a} {'es' if a == 10 else 'son'} {cuenta(a // 10, 'decena', 'decenas')} y {a + falta} son "
                       f"{(a + falta) // 10} decenas.",
                    3: f"{'Falta' if falta == 10 else 'Faltan'} {cuenta(falta // 10, 'decena', 'decenas')}. "
                       "¿Cuánto es?"}[nivel]
        decena = -(-a // 10) * 10
        if decena in (a, a + falta):
            return {1: f"Tienes {a}. ¿Cuántos faltan para llegar a {a + falta}?",
                    2: f"Cuenta uno por uno desde {a}. Levanta un dedo cada vez.",
                    3: f"Al llegar a {a + falta}, ¿cuántos dedos levantaste?"}[nivel]
        return {1: "Primero llega a la decena completa.",
                2: f"De {a} a {decena} faltan {decena - a}.",
                3: f"De {decena} a {a + falta} faltan {a + falta - decena}. Junta las dos partes."}[nivel]
    if forma == COMPARAR:
        return _comparar(d["a"], d["b"])[nivel]
    if forma in (LEER, UBICAR):
        n, m = d["n"], d["marcas"]
        if m == 100:
            return {1: "Aquí los números van de 100 en 100.",
                    2: "Empieza en 0 y suma 100 en cada marca.",
                    3: f"Está entre {n - 100} y {n + 100}."}[nivel]
        base = n // ESCALAS[m][0] * ESCALAS[m][0]
        if n == base:
            return {1: f"Cada marca vale {m}.", 2: "Mira solo los números escritos: no hace falta contar marcas.",
                    3: f"Está entre {n - ESCALAS[m][0]} y {n + ESCALAS[m][0]}."}[nivel]
        return {1: f"Cada marca vale {m}. Busca el número escrito antes de la flecha." if forma == LEER else
                   f"Cada marca vale {m}. Busca primero el {base}.",
                2: f"Empieza en el {base} y avanza de {m} en {m}.",
                3: f"Desde el {base} {'es' if n - base == m else 'son'} {cuenta((n - base) // m, 'marca', 'marcas')} "
                   "hacia la derecha."}[nivel]
    if forma == ORDENAR:
        return {1: "Compara primero las centenas; si son iguales, las decenas.",
                2: "Ordena de menor a mayor: el menor va primero." if d["ascendente"] else
                   "Ordena de mayor a menor: el mayor va primero.",
                3: f"Busca el número {'más pequeño' if d['ascendente'] else 'más grande'} y ponlo primero. "
                   "Haz lo mismo con los que quedan."}[nivel]
    return pista_numeracion(p, nivel)          # secuencia: igual que en 1.º
