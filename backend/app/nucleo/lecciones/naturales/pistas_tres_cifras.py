"""
Pistas de numeración con 3 cifras (2.º grado, fase 8a). Nivel 1: estrategia; 2: paso a paso; 3: casi
la respuesta. Mirar siempre de izquierda a derecha: centenas, decenas y unidades.
"""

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


def _k(n: int, uno: str, varios: str) -> str:
    return f"{n} {uno if n == 1 else varios}"


def _partes(n: int) -> str:
    """"300, 50 y 2", "300 y 5", "400"."""
    vs = [str(v) for v in valores(n)]
    return vs[0] if len(vs) == 1 else f"{', '.join(vs[:-1])} y {vs[-1]}"


def _lugares(n: int) -> str:
    c, d, u = cifras(n)
    return f"{_k(c, 'centena', 'centenas')}, {_k(d, 'decena', 'decenas')} y {_k(u, 'unidad', 'unidades')}"


def _escribir(n: int) -> str:
    c, d, u = cifras(n)
    if d == 0 or u == 0:
        cuales = "decenas ni unidades" if d == u == 0 else "decenas sueltas" if d == 0 else "unidades sueltas"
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
        pistas[2] = f"{a} tiene {_k(ca, 'centena', 'centenas')} y {b} tiene {cb}."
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
        return {1: "Cada placa vale 100, cada barra vale 10 y cada cubo vale 1.",
                2: f"Hay {_k(c, 'placa', 'placas')}, {_k(dec, 'barra', 'barras')} y {_k(u, 'cubo', 'cubos')}.",
                3: _escribir(d["n"])}[nivel]
    if forma == NOMBRE:
        c, _, _ = cifras(d["n"])
        return {1: "Primero se dicen las centenas, luego las decenas y las unidades.",
                2: f"Empieza con {100 * c}: la cifra de las centenas es {c}.",
                3: _escribir(d["n"])}[nivel]
    if forma in (COMPONER_CENTENAS, FORMAR_PARTES):
        return {1: "Las centenas van primero, luego las decenas y al final las unidades.",
                2: f"Son {_lugares(d['n'])}.",
                3: _escribir(d["n"])}[nivel]
    if forma == CENTENAS:
        return {1: "La primera cifra dice las centenas; la segunda, las decenas; la tercera, las unidades.",
                2: f"Lee {d['n']} cifra por cifra, de izquierda a derecha.",
                3: f"{d['n']} es {_partes(d['n'])}."}[nivel]
    if forma == DESCOMPONER_CENTENAS:
        n = d["n"]
        return {1: "Separa el número en centenas completas, decenas completas y unidades.",
                2: f"{n} tiene {_lugares(n)}.",
                3: f"{_k(cifras(n)[0], 'centena', 'centenas')} son {100 * cifras(n)[0]}. ¿Y las otras cifras?"}[nivel]
    if forma == EQUIVALENCIA:
        return {1: "Piensa en los bloques: una placa es una centena.",
                2: "Una placa se arma con 10 barras.",
                3: "10 barras de 10 son 100 cubos."}[nivel]
    if forma == FORMAR_FALTANTE:
        a, falta = d["numeros"]
        if falta % 10 == 0:
            return {1: f"Cuenta de 10 en 10 desde {a} hasta {a + falta}.",
                    2: f"{a} son {a // 10} decenas y {a + falta} son {(a + falta) // 10} decenas.",
                    3: f"De {a // 10} a {(a + falta) // 10} decenas faltan {falta // 10}. ¿Cuánto es?"}[nivel]
        decena = -(-a // 10) * 10
        return {1: "Primero llega a la decena completa.",
                2: f"De {a} a {decena} faltan {decena - a}.",
                3: (f"De {a} a {a + falta}: cuenta uno por uno." if decena == a + falta else
                    f"De {decena} a {a + falta} faltan {a + falta - decena}. Junta las dos partes.")}[nivel]
    if forma == COMPARAR:
        return _comparar(d["a"], d["b"])[nivel]
    if forma in (LEER, UBICAR):
        n, m = d["n"], d["marcas"]
        if m == 100:
            return {1: "Aquí los números van de 100 en 100.",
                    2: "Empieza en 0 y cuenta: 100, 200, 300…",
                    3: f"Está entre {n - 100} y {n + 100}."}[nivel]
        base = n // ESCALAS[m][0] * ESCALAS[m][0]
        return {1: f"Cada marca vale {m}. Busca el número escrito antes de la flecha." if forma == LEER else
                   f"Cada marca vale {m}. Busca primero el {base}.",
                2: f"Empieza en el {base} y avanza de {m} en {m}.",
                3: f"Desde el {base} son {(n - base) // m} marcas hacia la derecha."}[nivel]
    if forma == ORDENAR:
        return {1: "Compara primero las centenas; si son iguales, las decenas.",
                2: "Ordena de menor a mayor: el menor va primero." if d["ascendente"] else
                   "Ordena de mayor a menor: el mayor va primero.",
                3: f"Empieza con el {min(d['numeros']) if d['ascendente'] else max(d['numeros'])}."}[nivel]
    return pista_numeracion(p, nivel)          # secuencia: igual que en 1.º
