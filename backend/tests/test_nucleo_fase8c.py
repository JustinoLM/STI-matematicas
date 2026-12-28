"""
Multiplicación de 2.º grado (fase 8c): U5 L1 y L2, U7 L1 y L2.

Las propiedades generales las comprueba la prueba parametrizada de test_nucleo_lecciones_g1.py. Aquí:
proporciones, rangos, dibujos, el orden de los factores, el reparto equilibrado de las tablas, los errores
propios, las pistas y el recorrido completo de 2.º (catálogo, medallas y "Mi camino").
"""

import random
from collections import Counter
from decimal import Decimal as D

import pytest

from app.nucleo.equilibrio import Recientes, elegir_equilibrado, plazos
from app.nucleo.lecciones.naturales import formas_multiplicacion as fm
from app.nucleo.lecciones.naturales.multiplicacion import otro_factor
from app.nucleo.modos import ModoRespuesta, ModosProblema
from app.nucleo.parametros import ParametrosNucleo
from app.nucleo.problema import HuecoNumero
from app.nucleo.registro import GENERADORES, obtener_generador
from app.nucleo.servicios.habilitacion import ServicioHabilitacion
from app.nucleo.servicios.motivacion import ServicioMotivacion
from app.nucleo.servicios.practica import ServicioPractica
from tests.conftest import TestSessionLocal
from tests.test_nucleo_fase8b import cerca
from tests.test_nucleo_lecciones_g1 import BANCO, armar_num
from tests.test_nucleo_lecciones_g2 import error, proporciones, texto, visibles
from tests.test_nucleo_practica import Reloj, preparar, respuesta_bien, respuesta_mal
from tests.test_nucleo_segundo_grado import NUEVAS

U5L1, U5L2, U7L1, U7L2 = LECCIONES = ("g2-u05-l01", "g2-u05-l02", "g2-u07-l01", "g2-u07-l02")
MUL = "naturales.multiplicacion."
SIN_ICONOS = ModosProblema(mostrar_signo=True, mostrar_iconos=False, respuesta=ModoRespuesta.BANCO)
SIN_DIAGNOSTICO = ParametrosNucleo(diagnostico_activo=False)


def seguidos(leccion_id, n=1500, ventana=10, semilla=5, modos=BANCO):
    """Lo que ve un estudiante: cada problema se crea conociendo los anteriores."""
    gen, rng, datos = obtener_generador(leccion_id), random.Random(semilla), []
    for _ in range(n):
        datos.append(gen.crear(rng, modos, Recientes(tuple(datos[-ventana:]), ventana)).datos)
    return datos


# ─── Proporciones y rangos ───────────────────────────────────────────────────

@pytest.mark.parametrize("leccion_id", LECCIONES)
def test_proporciones_sin_historial(leccion_id):
    gen = obtener_generador(leccion_id)
    assert sum(gen.ESTRATOS.values()) == pytest.approx(1)
    cerca(proporciones(leccion_id, lambda p: gen.estrato(p.datos)), gen.ESTRATOS)
    formas = proporciones(leccion_id, lambda p: p.datos["forma"])
    if leccion_id == U7L1:                  # la tabla del 0 va toda en "calculo"
        cerca(formas, {f: x * 0.9 + (0.1 if f == fm.CALCULO else 0) for f, x in gen.FORMAS.items()})
    elif leccion_id != U5L1:
        sin_tabla = {U5L2: fm.PARES, U7L2: fm.PARTES}[leccion_id]
        cerca(formas, {**gen.FORMAS, sin_tabla: gen.ESTRATOS[None]})


def test_rangos():
    for p in visibles(U5L1):
        a, b = p.datos["en_cada"], p.datos["grupos"]
        assert 2 <= a <= 8 and 2 <= b <= 6 and a * b <= 30
        assert p.presentacion["tipo"] == "grupos"                       # siempre con los grupos dibujados
        assert (p.presentacion["en_cada"], p.presentacion["grupos"]) == (a, b)
    productos = [p.datos for p in visibles(U5L2) if p.datos["forma"] != fm.PARES]
    assert {d["tabla"] for d in productos} == {2, 3, 4, 5} and max(d["en_cada"] * d["grupos"] for d in productos) == 50
    assert {p.datos["n"] for p in visibles(U5L2) if "n" in p.datos} <= set(range(2, 100))
    datos = [p.datos for p in visibles(U7L1)]
    assert {d["tabla"] for d in datos} == {0, 1, 6, 7, 8, 9, 10}
    assert max(d["en_cada"] * d["grupos"] for d in datos) == 100
    assert {(d["en_cada"] == 0, d["grupos"] == 0) for d in datos if d["tabla"] == 0} == {(True, False), (False, True)}
    for p in visibles(U7L2):
        d = p.datos
        if d["forma"] == fm.UN_GRUPO_MAS:
            assert 1 <= d["grupos"] - d["cambio"] <= 10
        if d["forma"] == fm.PARTES:
            assert sum(b for _, b in d["partes"]) <= 10 and max(a for a, _ in d["partes"]) <= 5


# ─── Dibujos ─────────────────────────────────────────────────────────────────

def test_limite_de_los_dibujos():
    """Recipientes hasta 6 grupos, 10 en cada uno y 30 en total; pasado el límite, sin dibujo."""
    for leccion_id in (U5L2, U7L1, U7L2):
        for p in visibles(leccion_id):
            if p.datos["forma"] == fm.CALCULO:
                a, b = p.datos["en_cada"], p.datos["grupos"]
                cabe = b <= 10 if a == 0 else (b <= 6 and a <= 10 and a * b <= 30)
                assert (p.presentacion is not None) == cabe
    with pytest.raises(ValueError):
        fm.dibujo_grupos(8, 4)
    with pytest.raises(ValueError):
        fm.dibujo_arreglo([(5, 6), (5, 5)])
    assert fm.dibujo_arreglo([(10, 10)])["partes"] == [{"en_cada": 10, "grupos": 10}]


def test_sin_iconos_quedan_solo_los_dibujos_que_son_el_problema():
    for leccion_id in (U5L2, U7L1, U7L2):
        gen, rng = obtener_generador(leccion_id), random.Random(3)
        for p in (gen.crear(rng, SIN_ICONOS) for _ in range(400)):
            if p.datos["forma"] in (fm.CALCULO, fm.FALTANTE, fm.CONMUTATIVA, fm.UN_GRUPO_MAS):
                assert p.presentacion is None
            if p.datos["forma"] in (fm.SEMIRRECTA, fm.ARREGLO, fm.LONGITUD, fm.PARTES):
                assert p.presentacion is not None


def test_la_semirrecta_no_escribe_el_resultado():
    for leccion_id in (U5L2, U7L1):
        for p in visibles(leccion_id):
            if p.datos["forma"] != fm.SEMIRRECTA:
                continue
            s = p.presentacion
            assert (s["inicio"], s["salto"], s["saltos"]) == (0, p.datos["en_cada"], p.datos["grupos"])
            # Sobre los saltos va cuántos van (1, 2, 3…), no hasta dónde llegan
            assert s["conteo"] == "saltos" and "llegada" not in s and s["salto"] * s["saltos"] <= s["hasta"] <= 100


# ─── Orden de los factores ───────────────────────────────────────────────────

def test_el_orden_es_en_cada_grupo_por_grupos():
    """3 grupos de 8: 8 × 3, en la expresión, el dibujo, el enunciado y los huecos rotulados."""
    p = armar_num(U7L2, fm.producto(8, 3, tabla=8))
    assert texto(p) == "8 × 3 = _" and p.enunciado["cantidades"] == [8, 3]
    d = fm.dibujo_grupos(8, 3)
    assert (d["en_cada"], d["grupos"]) == (8, 3)
    p = armar_num(U5L1, fm.planteo(8, 3, dibujo=True))
    assert texto(p) == "_ × _ = _"
    assert p.presentacion["rotulos"] == {"en_cada": "en cada grupo", "grupos": "grupos", "resultado": "en total"}
    assert [h.correcta for h in p.huecos.values()] == [8, 3, 24]
    assert texto(armar_num(U5L1, fm.paso(3, 4))) == "3 + 3 + 3 + 3 = 3 × _"


def test_todo_planteo_lleva_rotulos():
    for leccion_id in (U5L1, U7L2):
        for p in visibles(leccion_id):
            if p.datos["forma"] in (fm.PLANTEO, fm.DESCRIBIR):
                assert set(p.presentacion["rotulos"]) == set(p.huecos)
                assert p.datos["en_cada"] != p.datos["grupos"]          # si no, no se ve el orden


def test_invertir_el_orden_no_es_error_de_calculo():
    p = armar_num(U5L1, fm.planteo(8, 3, dibujo=True))
    r = obtener_generador(U5L1).corregir(p, {"en_cada": "3", "grupos": "8", "resultado": "24"})
    assert not r.correcto and r.huecos["resultado"].correcto
    assert {r.huecos[h].error for h in ("en_cada", "grupos")} == {MUL + "invirtio_grupos_y_elementos"}


# ─── Reparto de las tablas ───────────────────────────────────────────────────

@pytest.mark.parametrize("leccion_id", LECCIONES)
@pytest.mark.parametrize("semilla", [5, 6, 7])
def test_en_10_problemas_seguidos_salen_todas_las_tablas(leccion_id, semilla):
    """El dominio mira los últimos 10: ninguna ventana de 10 puede dejar fuera una tabla."""
    gen = obtener_generador(leccion_id)
    estratos = {e for e in gen.ESTRATOS if e is not None}
    vistos = [gen.estrato(d) for d in seguidos(leccion_id, semilla=semilla)]
    for i in range(len(vistos) - 9):
        assert estratos <= set(vistos[i:i + 10])


def test_las_tablas_dificiles_y_los_factores_altos_no_quedan_atras():
    datos = seguidos(U7L1, 3000)
    veces = Counter(d["tabla"] for d in datos)
    assert sum(veces[t] for t in (6, 7, 8, 9)) / 3000 > 0.58
    assert all(veces[t] / 3000 > 0.13 for t in (6, 7, 8, 9)) and max(veces[t] for t in (0, 1, 10)) < min(
        veces[t] for t in (6, 7, 8, 9))
    for leccion_id, tablas in ((U5L2, (2, 3, 4, 5)), (U7L1, (6, 7, 8, 9)), (U7L2, (6, 7, 8, 9))):
        for t in tablas:
            factores = [otro_factor(d) for d in seguidos(leccion_id, 3000)
                        if d.get("tabla") == t and d["forma"] != fm.DOBLE]
            assert sum(k >= 6 for k in factores) / len(factores) > 0.55
            assert not any(x < 6 and y < 6 for x, y in zip(factores, factores[1:])) or leccion_id != U7L1


def test_no_repite_un_producto_reciente():
    datos = seguidos(U7L1, 1000)
    for i in range(10, len(datos)):
        d = datos[i]
        if d["tabla"] > 1:
            assert (d["en_cada"], d["grupos"]) not in {(x["en_cada"], x["grupos"]) for x in datos[i - 10:i]
                                                       if x["tabla"] == d["tabla"]}


def test_plazos_y_ventana_corta():
    assert plazos("ab", [], 10) == {"a": 10, "b": 10}
    assert plazos("ab", ["a", None, None], 10) == {"a": 8, "b": 7}
    assert plazos("ab", ["a"] * 12, 10) == {"a": 10, "b": 1}
    # "c" no salió en los últimos 9: toca ahora aunque pese poco
    rng = random.Random(1)
    pesos = {"a": 0.9, "b": 0.09, "c": 0.01}
    assert {elegir_equilibrado(rng, pesos, ["b", *"aaaaaaaa"], 10) for _ in range(50)} != {"a"}
    assert {elegir_equilibrado(rng, pesos, ["c", *"aaaaaaab"], 9) for _ in range(50)} == {"c"}
    # Si el parámetro baja a menos lugares que tablas, no falla: va la más atrasada
    assert elegir_equilibrado(rng, dict.fromkeys(range(7), 1), [0, 1, 2, 3, 4, 5], 3) in range(7)


def test_los_demas_generadores_ignoran_el_historial():
    assert {k for k, g in GENERADORES.items() if g.usa_recientes} == set(LECCIONES)
    gen = obtener_generador("g2-u04-l02")
    con = gen.crear(random.Random(4), BANCO, Recientes(({"tabla": 1},), 10))
    assert con == gen.crear(random.Random(4), BANCO)


# ─── Signo oculto ────────────────────────────────────────────────────────────

def test_signo_oculto():
    assert not fm.signo_unico(2, 2) and not fm.signo_unico(0, 0)
    assert fm.signo_unico(5, 0) and fm.signo_unico(5, 1) and fm.signo_unico(3, 2)
    with pytest.raises(ValueError):
        fm.signo(2, 2)
    p = armar_num(U5L2, fm.signo(3, 7, tabla=3))
    assert texto(p) == "3 _ 7 = 21"
    assert error(U5L2, p, "operador", "suma") == MUL + "sumo_en_vez_de_multiplicar"
    assert error(U5L2, p, "operador", "resta") == MUL + "resto_en_vez_de_multiplicar"
    assert not obtener_generador(U5L1).admite_signo_oculto


# ─── Errores ─────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("leccion_id, a, b, respuesta, regla", [
    (U5L2, 3, 4, 7, "sumo_en_vez_de_multiplicar"),
    (U5L2, 3, 4, 4, "copio_un_factor"),
    (U7L1, 6, 7, 36, "conto_mal_los_grupos"),
    (U7L1, 6, 7, 48, "conto_mal_los_grupos"),
    (U7L1, 6, 7, 35, "tabla_vecina"),
    (U7L1, 6, 7, 49, "tabla_vecina"),
    (U7L1, 5, 0, 5, "por_cero_da_el_numero"),
    (U7L1, 0, 5, 5, "por_cero_da_el_numero"),
    (U7L1, 7, 1, 8, "por_uno_suma_1"),
    (U7L1, 1, 7, 8, "por_uno_suma_1"),
    # Cuando dos errores dan lo mismo
    (U5L2, 3, 3, 6, "sumo_en_vez_de_multiplicar"),          # y 3 × 2
    (U5L2, 5, 2, 5, "copio_un_factor"),                     # y un grupo de menos
    (U7L1, 6, 6, 30, "conto_mal_los_grupos"),               # y 5 × 6
    (U7L1, 6, 7, 40, "no_clasificado"),
])
def test_errores_de_un_producto(leccion_id, a, b, respuesta, regla):
    tabla = a if a in obtener_generador(leccion_id).ESTRATOS else b
    p = armar_num(leccion_id, fm.producto(a, b, tabla=tabla))
    assert error(leccion_id, p, "resultado", respuesta) == (regla if regla == "no_clasificado" else MUL + regla)


@pytest.mark.parametrize("leccion_id, planteo, escrito, hueco, errores", [
    (U5L1, fm.paso(3, 4), "3 + 3 + 3 + 3 = 3 × _", "grupos",
     {3: "copio_un_factor", 12: "puso_el_total", 5: "conto_mal_los_grupos"}),
    (U5L1, fm.suma_repetida(3, 4), "3 + 3 + 3 + 3 = _", "resultado",
     {9: "conto_mal_los_grupos", 7: "sumo_en_vez_de_multiplicar", 13: "conto_uno_mas_o_menos"}),
    (U5L1, fm.describir(6, 4), "_ _", "en_cada",
     {4: "invirtio_grupos_y_elementos", 5: "conto_mal_cada_grupo", 24: "puso_el_total"}),
    (U5L2, fm.faltante(3, 4, tabla=3), "3 × _ = 12", "faltante",
     {12: "puso_el_total", 9: "resto_en_vez_de_multiplicar", 15: "sumo_en_vez_de_multiplicar", 3: "copio_un_factor",
      5: "conto_mal_los_grupos"}),
    (U5L2, fm.doble(4, 3), "El triple de 4 es _", "resultado",
     {7: "sumo_en_vez_de_multiplicar", 8: "conto_mal_los_grupos"}),
    (U5L2, fm.pares(36), "36 es _", "paridad", {"impar": "paridad_por_la_primera_cifra"}),
    (U5L2, fm.pares(48), "48 es _", "paridad", {"impar": "confundio_par_e_impar"}),
    (U7L2, fm.longitud(4, 3, tabla=4), "4 cm × 3 = _ cm", "resultado",
     {7: "sumo_en_vez_de_multiplicar", 8: "conto_mal_los_grupos", 9: "tabla_vecina"}),
    (U7L2, fm.conmutativa(3, 9, tabla=9), "3 × 9 = 9 × _", "faltante",
     {9: "copio_un_factor", 27: "puso_el_total", 4: "tabla_vecina"}),
    (U7L2, fm.un_grupo_mas(8, 6, 1, tabla=6), "8 × 6 = 8 × 5 + _ = _", "paso",
     {1: "agrego_1_en_vez_de_un_grupo", 6: "copio_un_factor", 48: "puso_el_total"}),
    (U7L2, fm.un_grupo_mas(8, 6, 1, tabla=6), "8 × 6 = 8 × 5 + _ = _", "resultado",
     {40: "no_agrego_el_grupo", 41: "agrego_1_en_vez_de_un_grupo", 32: "agrego_en_vez_de_quitar"}),
    (U7L2, fm.un_grupo_mas(9, 4, -1, tabla=9), "9 × 4 = 9 × 5 − _ = _", "resultado",
     {45: "no_agrego_el_grupo", 44: "agrego_1_en_vez_de_un_grupo", 54: "agrego_en_vez_de_quitar"}),
    (U7L2, fm.partes((2, 3), (4, 5)), "2 × 3 + 4 × 5 = _", "resultado",
     {6: "olvido_una_parte", 20: "olvido_una_parte", 14: "sumo_en_vez_de_multiplicar", 50: "opero_de_corrido",
      32: "conto_el_espacio_vacio", 30: "conto_mal_los_grupos"}),
])
def test_expresion_y_errores_de_cada_forma(leccion_id, planteo, escrito, hueco, errores):
    p = armar_num(leccion_id, planteo)
    assert texto(p) == escrito
    for respuesta, regla in errores.items():
        assert error(leccion_id, p, hueco, respuesta) == MUL + regla, respuesta


@pytest.mark.parametrize("leccion_id", LECCIONES)
def test_el_banco_siempre_trae_un_error_propio(leccion_id):
    gen, rng = obtener_generador(leccion_id), random.Random(9)
    for _ in range(1500):
        p = gen.crear(rng, BANCO)                       # con 3 opciones, el caso más justo
        for h in p.huecos.values():
            if isinstance(h, HuecoNumero):
                assert any(o.regla in gen.reglas_preferidas for o in h.banco), (p.datos, h.id)


# ─── Pistas ──────────────────────────────────────────────────────────────────

def test_pistas():
    gen = obtener_generador(U7L1)
    p = armar_num(U7L1, fm.producto(6, 7, tabla=6))
    assert [gen.texto_pista(p, n) for n in (1, 2, 3)] == [
        "Son 7 grupos con 6 en cada uno: 6 + 6 + 6 + …", "Cuenta de 6 en 6, 7 veces: 6, 12, 18…",
        "6 × 6 = 36. Agrega un grupo más de 6."]
    assert "vacío" in gen.texto_pista(armar_num(U7L1, fm.producto(0, 3, tabla=0)), 1)
    assert "0 grupos" in gen.texto_pista(armar_num(U7L1, fm.producto(3, 0, tabla=0)), 1)


@pytest.mark.parametrize("leccion_id", LECCIONES)
def test_las_pistas_no_dicen_el_resultado(leccion_id):
    for p in visibles(leccion_id):
        d = p.datos
        if d["forma"] not in (fm.CALCULO, fm.SEMIRRECTA, fm.ARREGLO, fm.SUMA_REPETIDA, fm.LONGITUD, fm.DOBLE):
            continue
        total, (a, b) = d["en_cada"] * d["grupos"], (d["en_cada"], d["grupos"])
        if total <= 10 or total in (a, b):
            continue                                    # 5 × 1 = 5: el 5 tiene que aparecer
        for nivel in (1, 2, 3):
            numeros = obtener_generador(leccion_id).texto_pista(p, nivel).replace(".", " ").replace(",", " ").replace(
                "…", " ").split()
            assert str(total) not in numeros, (d, nivel)


# ─── En el servicio ──────────────────────────────────────────────────────────

@pytest.mark.db
@pytest.mark.asyncio
async def test_no_se_domina_sin_ver_todas_las_tablas():
    """Con el servicio real, en varios días: al dominar U7 L1, los 10 problemas que cuentan traen las 7 tablas."""
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, grado=2, habilitar=(U7L1,))
        reloj = Reloj()
        serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(2), reloj=reloj)
        tablas: list[int] = []
        for dia in range(3):
            sesion = await serv.iniciar_sesion(est.id)
            while (ps := await serv.siguiente(est.id, sesion.id)) is not None:
                tablas.append(ps.problema["datos"]["tabla"])
                reloj.avanzar(minutes=1)
                r = await serv.responder(est.id, sesion.id, ps.id, respuesta_bien(ps), 1000)
                assert all({0, 1, 6, 7, 8, 9, 10} <= set(tablas[i:i + 10]) for i in range(len(tablas) - 9))
                if r["evento_dominio"] == "dominada":
                    assert dia >= 1 and len(tablas) >= 10
                    return
            reloj.avanzar(days=1)
        pytest.fail("no llegó a dominar la lección")


@pytest.mark.db
@pytest.mark.asyncio
async def test_un_problema_descartado_no_cuenta_para_el_reparto():
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, grado=2, habilitar=(U7L1,))
        reloj = Reloj()
        serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(2), reloj=reloj)
        sesion = await serv.iniciar_sesion(est.id)
        ps = await serv.siguiente(est.id, sesion.id)
        await serv.responder(est.id, sesion.id, ps.id, respuesta_mal(ps), 1000)
        await serv.descartar(est.id, sesion.id)
        p = await serv.parametros()
        assert (await serv._recientes(est.id, U7L1, "practica", p)).datos == ()
        sesion = await serv.iniciar_sesion(est.id)
        hechos = []
        while (ps := await serv.siguiente(est.id, sesion.id)) is not None:
            hechos.append(ps.problema["datos"])
            await serv.responder(est.id, sesion.id, ps.id, respuesta_bien(ps), 1000)
            reloj.avanzar(minutes=1)
        recientes = await serv._recientes(est.id, U7L1, "practica", p)
        assert len(hechos) == recientes.ventana == 10 and list(recientes.datos) == hechos


@pytest.mark.db
@pytest.mark.asyncio
async def test_segundo_completo_en_catalogo_medallas_y_mi_camino():
    async with TestSessionLocal() as db:
        est, prof, al = await preparar(db, grado=2, habilitar=NUEVAS)
        catalogo = [x for x in await ServicioHabilitacion(db).catalogo(al.id, prof.id) if x["id"].startswith("g2")]
        assert {x["id"] for x in catalogo if x["tiene_generador"] and x["habilitada"]} == set(NUEVAS)
        mot = ServicioMotivacion(db, SIN_DIAGNOSTICO, Reloj())
        prog = await mot.progreso(est.id)
        assert {x["leccion_id"] for u in prog["unidades"] for x in u["lecciones"]} == set(NUEVAS)
        camino = next(c for c in prog["caminos"] if c["camino"] == "naturales.multiplicacion")
        assert camino["total"] == 4
        medallas = {(m["tipo"], m["clave"]) for m in (await mot.medallas(est.id))["medallas"]}
        assert ("camino", "naturales.multiplicacion@2") in medallas
        assert {("leccion", x) for x in NUEVAS} <= medallas


def test_decimales_enteros_en_los_datos():
    """Los datos se guardan como JSON: enteros, no Decimal."""
    for leccion_id in LECCIONES:
        for p in visibles(leccion_id)[:200]:
            assert all(not isinstance(v, D) for v in p.datos.values())
