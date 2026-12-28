"""
Pistas de las lecciones de numeración (fase 5b). Nivel 1: estrategia; 2: paso a paso; 3: casi la
respuesta. Siguen las estrategias de Panamáticas 1.º: contar señalando uno a uno, agrupar de 10
en 10, descomponer en decenas y unidades, ubicar en la semirrecta desde la decena completa.
"""

from app.nucleo.lecciones.naturales.comun import cuenta
from app.nucleo.lecciones.naturales.numeracion import (
    COMPARAR,
    COMPONER,
    CONTAR,
    DECENAS,
    DESCOMPONER,
    FORMAR,
    FORMAR_FALTANTE,
    GRUPOS,
    LEER,
    NOMBRE,
    ORDENAR,
    SECUENCIA,
    UBICAR,
    indice_termino,
)
from app.nucleo.problema import Problema


def _contar(n: int) -> dict[int, str]:
    if n == 0:
        return {1: "Mira bien el recuadro: ¿hay algo dentro?",
                2: "Si no hay ningún objeto, decimos que hay cero.",
                3: "No hay ninguno. ¿Qué número dice «ninguno»?"}
    if n > 10:
        d, u = divmod(n, 10)
        return {1: "Cada barra tiene 10. Cuenta las barras de 10 en 10.",
                2: (f"Hay {cuenta(d, 'barra', 'barras')}: {', '.join(str(10 * k) for k in range(1, d + 1))}. "
                    "Luego sigue con las sueltas.") if u else "Toca cada barra y di: 10, 20… No hay sueltas.",
                3: f"{10 * d} y {cuenta(u, 'suelta', 'sueltas')}. ¿Qué número forman?" if u else
                   f"Son {d} barras de 10. ¿Cuántos son?"}
    return {1: "Toca cada objeto con el dedo mientras cuentas.",
            2: "Cuenta despacio: uno, dos, tres… un número por cada objeto.",
            3: "Hay una fila de 5. Sigue contando desde 5." if n > 5 else "Cuenta otra vez, sin saltarte ninguno."}


def pista_numeracion(p: Problema, nivel: int) -> str:
    d = p.datos
    forma = d["forma"]
    if forma == CONTAR:
        return _contar(d["n"])[nivel]
    if forma == NOMBRE:
        n = d["n"]
        if n >= 20 and n % 10:
            return {1: "Primero se dice la decena y luego las unidades.",
                    2: f"«{n // 10 * 10}» se escribe con la cifra {n // 10} delante.",
                    3: f"La decena es {n // 10 * 10} y las unidades {n % 10}. ¿Qué número forman?"}[nivel]
        paso = 10 if n >= 20 else 1
        return {1: "Lee el nombre en voz alta, despacio.",
                2: ("Cuenta de 10 en 10 hasta decir ese nombre." if paso == 10 else
                    "Cuenta desde el uno hasta decir ese nombre.") if n else "Es el que decimos cuando no hay nada.",
                3: f"Está entre {n - paso} y {n + paso}." if n else "Es el número de «ninguno»."}[nivel]
    if forma == FORMAR:
        a, b = d["numeros"]
        if b == 0:
            return {1: "Junta los dos números y cuenta cuántos hay en total.",
                    2: "El 0 quiere decir que no hay nada que agregar.",
                    3: f"Tienes {a} y no agregas nada. ¿Cuántos tienes?"}[nivel]
        return {1: "Junta los dos números y cuenta cuántos hay en total.",
                2: f"Empieza en {a} y cuenta {b} más.",
                3: f"Cuenta desde {a}: {', '.join(str(a + k) for k in range(1, b))}… ¿qué número sigue?"
                   if b > 1 else f"¿Qué número viene después del {a}?"}[nivel]
    if forma == FORMAR_FALTANTE:
        conocido, faltante = d["numeros"]
        total = conocido + faltante
        if faltante == 0:
            return {1: f"Tienes {conocido}. ¿Cuántos faltan para llegar a {total}?",
                    2: "Compara el número que tienes con el que hay que formar.",
                    3: "Son iguales: no falta ninguno. ¿Qué número dice «ninguno»?"}[nivel]
        return {1: f"Tienes {conocido}. ¿Cuántos faltan para llegar a {total}?",
                2: f"Cuenta desde {conocido} hasta {total} con los dedos.",
                3: f"De {conocido} a {total}: ¿cuántos números contaste?"}[nivel]
    if forma == SECUENCIA:
        salto = d["salto"]
        paso = abs(salto)
        sentido = "hacia adelante" if salto > 0 else "hacia atrás"
        hueco = next(iter(p.huecos)) if hasattr(p, "huecos") else None
        i = indice_termino(hueco) if hueco else None
        previo = d["inicio"] + salto * (i - 1) if i else d["inicio"]
        return {1: f"Los números van de {paso} en {paso}, {sentido}.",
                2: f"Mira el número antes del espacio: {previo}." if i else "Mira el primer número.",
                3: f"{previo} {'+' if salto > 0 else '−'} {paso}. ¿Qué número es?"}[nivel]
    if forma == GRUPOS:
        g = d["grupos"]
        if d["faltante"]:
            return {1: "Cuenta de 10 en 10 hasta llegar al número.",
                    2: f"10, 20, 30… ¿cuántas veces dijiste un número hasta llegar a {10 * g}?",
                    3: f"Mira la primera cifra de {10 * g}: dice cuántas decenas hay."}[nivel]
        return {1: "Cuenta de 10 en 10: un número por cada grupo.",
                2: f"Levanta {cuenta(g, 'dedo', 'dedos')}. Cada dedo vale 10.",
                3: f"{cuenta(g, 'grupo', 'grupos')} de 10 {'es' if g == 1 else 'son'} {cuenta(g, 'decena', 'decenas')}. "
                   "¿Qué número es?"}[nivel]
    if forma in (DECENAS, DESCOMPONER):
        n = d["n"]
        return {1: "Las decenas son los grupos de 10; las unidades, los que sobran.",
                2: f"En {n}, la primera cifra dice cuántas decenas hay.",
                3: "¿Cuánto valen esas decenas si cada una es 10? Lo que sobra son las unidades."
                   if forma == DESCOMPONER else "La segunda cifra dice cuántas unidades sueltas hay."}[nivel]
    if forma == COMPONER:
        n = d["n"]
        if n % 10 == 0:
            return {1: "Las decenas se escriben primero y las unidades después.",
                    2: f"Cuenta de 10 en 10, {cuenta(n // 10, 'vez', 'veces')}.",
                    3: "No hay unidades sueltas: la segunda cifra es 0."}[nivel]
        return {1: "Las decenas se escriben primero y las unidades después.",
                2: f"{cuenta(n // 10, 'decena', 'decenas')} {'es' if n // 10 == 1 else 'son'} {n // 10 * 10}.",
                3: f"{n // 10 * 10} y {n % 10} forman… ¿qué número?"}[nivel]
    if forma == COMPARAR:
        a, b = d["a"], d["b"]
        if a // 10 == b // 10:
            return {1: "Mira primero las decenas, luego las unidades.",
                    2: "Las decenas son iguales: compara las unidades.",
                    3: f"Compara {a % 10} y {b % 10}. El símbolo abre su boca hacia el mayor."}[nivel]
        return {1: "Mira primero las decenas: el que tiene más decenas es mayor.",
                2: f"{a} tiene {cuenta(a // 10, 'decena', 'decenas')} y {b} tiene {b // 10}.",
                3: "El símbolo abre su boca hacia el número mayor."}[nivel]
    if forma == LEER:
        n = d["n"]
        if n == 0:
            return {1: "Mira dónde está la flecha.", 2: "La flecha está al principio de la semirrecta.",
                    3: "Es el número de «ninguno»."}[nivel]
        return {1: "Busca el número escrito más cercano a la flecha.",
                2: f"La flecha está después del {n // 10 * 10}." if n % 10 and d["hasta"] - d["desde"] > 20
                   else "Cuenta las marcas desde un número escrito.",
                3: "Desde el 0, da un salto por cada marca hasta la flecha y cuenta los saltos." if n < 10 else
                   f"Desde el {n // 10 * 10}, cuenta {cuenta(n % 10, 'marca', 'marcas')} hacia la derecha."
                   if n % 10 else f"Está justo a la mitad entre {n - 10} y {n + 10}."}[nivel]
    if forma == UBICAR:
        n = d["n"]
        base, u = n // 10 * 10, n % 10
        return {1: f"Separa el {n} en decenas y unidades." if n >= 10 else "Empieza en el 0 de la semirrecta.",
                2: (f"{n} es {base} y {u}. Busca el {base} en la semirrecta." if u and base else
                    f"Busca {n - 1} y mira qué número va después." if u else
                    f"Al {n} no le sobran unidades. Cuenta de 10 en 10 en la semirrecta."),
                3: (f"Desde el {base}, cuenta {cuenta(u, 'marca', 'marcas')} hacia la derecha." if u else
                    f"Va después del {n - 10} y antes del {n + 10}." if n else "Es donde empieza la semirrecta.")}[nivel]
    if forma == ORDENAR:
        menor = "de menor a mayor" if d["ascendente"] else "de mayor a menor"
        return {1: f"Ordena {menor}. ¿Cuál va primero?",
                2: "Compara primero las decenas: el que tiene menos decenas es menor.",
                3: f"Busca el número {'más pequeño' if d['ascendente'] else 'más grande'} y ponlo primero. "
                   "Haz lo mismo con los que quedan."}[nivel]
    raise ValueError(f"Forma desconocida: {forma}")
