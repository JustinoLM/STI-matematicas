"""
Simula el diagnóstico inicial con las lecciones de 2.º (fase 8c). No toca la base de datos: usa el algoritmo
real (app/nucleo/diagnostico.py) y el grafo de programa_meduca.yaml.

    poetry run python scripts/simular_diagnostico.py [--estudiantes 400]

Cada estudiante simulado sabe un conjunto de lecciones cerrado (si sabe una, sabe sus prerrequisitos). Al
probar una que sabe, falla el 10 % por descuido; en una que no sabe, acierta el 20 % (adivina entre 3
opciones, pero sus errores están en el banco). El tiempo por problema depende del perfil. Son supuestos, no
medidas de estudiantes reales.
"""

import argparse
import random
import statistics
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.nucleo import diagnostico as alg  # noqa: E402
from app.nucleo.diagnostico import Respuesta, ancestros, calcular  # noqa: E402
from app.nucleo.parametros import ParametrosNucleo  # noqa: E402
from app.nucleo.reparto import Grafo  # noqa: E402
from app.services.curriculo_service import leer_programa  # noqa: E402

DESCUIDO, ADIVINA = 0.1, 0.2
# (perfil, lecciones de 2.º que sabe, segundos por problema)
PERFILES = [("flojo", (0, 5), 50), ("medio", (6, 12), 35), ("avanzado", (14, 18), 25)]


def grafo_y_lecciones() -> tuple[Grafo, list[str], list[str]]:
    lecciones = [x for x in leer_programa().lecciones if x.incluida and x.grado <= 2]
    grafo = Grafo({x.id: tuple(x.prerrequisitos or ()) for x in lecciones}, {x.id: x.orden_programa for x in lecciones})
    return grafo, [x.id for x in lecciones if x.grado == 1], [x.id for x in lecciones if x.grado == 2]


def conocimiento(rng: random.Random, grafo: Grafo, primero: list[str], segundo: list[str], cuantas: int) -> set[str]:
    """`cuantas` lecciones de 2.º, agregadas de una en una entre las que ya tienen sus prerrequisitos. El que
    sabe pocas de 2.º tampoco trae todo 1.º."""
    sabe: set[str] = set(primero)
    if cuantas <= 5:
        for lec in rng.sample(primero, 3):
            sabe = {x for x in sabe if x != lec and lec not in ancestros(grafo, x)}
    for _ in range(cuantas):
        listas = [x for x in segundo if x not in sabe and set(grafo.prerrequisitos[x]) <= sabe]
        if not listas:
            break
        sabe.add(rng.choice(listas))
    return sabe


def diagnosticar(rng: random.Random, grafo: Grafo, lecciones: list[str], sabe: set[str], segundos: float,
                 p: ParametrosNucleo) -> alg.EstadoDiagnostico:
    respuestas: list[Respuesta] = []
    while True:
        estado = calcular(lecciones, set(), grafo, respuestas, p)
        if estado.terminado:
            return estado
        bien = rng.random() < (1 - DESCUIDO if estado.siguiente in sabe else ADIVINA)
        respuestas.append(Respuesta(estado.siguiente, bien, int(1000 * segundos * rng.uniform(0.6, 1.4))))


def fila(nombre: str, grafo: Grafo, lecciones: list[str], primero: list[str], segundo: list[str], rango, segundos: float,
         p: ParametrosNucleo, n: int) -> str:
    rng = random.Random(82)
    sin, problemas, minutos, topes, de_mas, de_menos = [], [], [], 0, [], []
    for _ in range(n):
        sabe = conocimiento(rng, grafo, primero, segundo, rng.randint(*rango))
        e = diagnosticar(rng, grafo, lecciones, sabe, segundos, p)
        sin.append(len(e.sin_decidir))
        problemas.append(e.problemas)
        minutos.append(e.tiempo_ms / 60000)
        topes += e.motivo_fin != alg.FIN_COMPLETO
        de_mas.append(len(set(e.sabidas) - sabe))
        de_menos.append(sum(1 for lec, d in e.decisiones.items() if d.decision == alg.NO_SABIDA and lec in sabe))
    m = statistics.mean
    return (f"  {nombre:<9} {m(sin):5.1f} de {len(lecciones)}  (máx. {max(sin):2d})  llega al tope {topes / n:4.0%}  "
            f"problemas {m(problemas):4.1f}  minutos {m(minutos):4.1f}  de más {m(de_mas):.1f}  de menos {m(de_menos):.1f}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Simula el diagnóstico con las lecciones de 2.º.")
    parser.add_argument("--estudiantes", type=int, default=400)
    n = parser.parse_args().estudiantes
    grafo, primero, segundo = grafo_y_lecciones()
    unidades = [x for x in segundo if x < "g2-u05"]
    actual = ParametrosNucleo()
    print(f"{n} estudiantes por fila. Sin decidir (promedio y máximo), y lecciones dadas por sabidas de más o de menos.")
    for titulo, lecciones, p in [
        ("2.º completo (18), tope actual: 16 problemas y 12 minutos", segundo, actual),
        ("2.º antes de la multiplicación (14), tope actual", [x for x in segundo if x[:6] not in ("g2-u05", "g2-u07")], actual),
        ("2.º completo, 20 problemas y 15 minutos",
         segundo, replace(actual, diagnostico_max_problemas=20, diagnostico_max_minutos=15)),
        ("2.º completo, 24 problemas y 18 minutos",
         segundo, replace(actual, diagnostico_max_problemas=24, diagnostico_max_minutos=18)),
        ("Solo U1 a U4 de 2.º (el comienzo del año), tope actual", unidades, actual),
        ("1.º y 2.º completos (39), tope actual", primero + segundo, actual),
    ]:
        print(titulo)
        for nombre, rango, segundos in PERFILES:
            print(fila(nombre, grafo, lecciones, primero, segundo, rango, segundos, p, n))
    return 0


if __name__ == "__main__":
    sys.exit(main())
