"""
Generadores de 2.º grado de la fase 8a: numeración hasta 999 (U1 L1, L2, L4 y L5) y suma llevando
(U2 L1 a L3), más la forma en columnas (también en g1-u07-l01 y l02).

Las propiedades generales (respuesta correcta, banco de 3 o 4 opciones con una sola correcta, rango,
signo oculto, JSON, pistas) las comprueba la prueba parametrizada de test_nucleo_lecciones_g1.py, que
recorre todos los generadores. Aquí: formas y proporciones decididas, presentación y errores propios.
"""

import random
from collections import Counter
from decimal import Decimal

import pytest

from app.nucleo.banco import armar_banco
from app.nucleo.lecciones.naturales import comun
from app.nucleo.lecciones.naturales import numeracion as num
from app.nucleo.lecciones.naturales import reglas_llevar as ll
from app.nucleo.lecciones.naturales import reglas_tres_cifras as r3
from app.nucleo.lecciones.naturales import tres_cifras as t3
from app.nucleo.lecciones.naturales.comun import (
    ANOTAR,
    ASOCIATIVA,
    CALCULO,
    CONMUTATIVA,
    FALTANTE,
    RESTA,
    SEMIRRECTA,
    SUMA,
    Planteo,
    lleva,
)
from app.nucleo.modos import ModoRespuesta, ModosProblema
from app.nucleo.problema import problema_a_dict, solucion
from app.nucleo.registro import obtener_generador
from tests.test_nucleo_lecciones_g1 import BANCO, armar, armar_num, muestra

N1, N2, N4, N5 = "g2-u01-l01", "g2-u01-l02", "g2-u01-l04", "g2-u01-l05"
S1, S2, S3 = "g2-u02-l01", "g2-u02-l02", "g2-u02-l03"
NUM, SUM = "naturales.numeracion.", "naturales.suma."
_CACHE: dict = {}


def visibles(leccion_id, n=3000):
    """Problemas con el signo a la vista y banco de 4 (la configuración donde salen todas las formas)."""
    if leccion_id not in _CACHE:
        rng, gen = random.Random(8), obtener_generador(leccion_id)
        modos = ModosProblema(mostrar_signo=True, mostrar_iconos=True, respuesta=ModoRespuesta.BANCO, opciones_banco=4)
        _CACHE[leccion_id] = [gen.crear(rng, modos) for _ in range(n)]
    return _CACHE[leccion_id]


def proporciones(leccion_id, clave):
    ps = visibles(leccion_id)
    return {k: v / len(ps) for k, v in Counter(clave(p) for p in ps).items()}


def texto(p) -> str:
    return " ".join(s.get("valor") or s.get("texto") or s.get("simbolo") or "_" for s in problema_a_dict(p)["segmentos"])


def error(leccion_id, p, hueco, respuesta) -> str:
    gen = obtener_generador(leccion_id)
    assert gen.en_rango(p), p.datos
    r = gen.corregir(p, {**solucion(p), hueco: str(respuesta)})
    assert not r.correcto
    return r.huecos[hueco].error


# ─── Formas y proporciones ───────────────────────────────────────────────────

@pytest.mark.parametrize("leccion_id", [N1, N2, N4, N5])
def test_proporcion_de_cada_forma_de_numeracion(leccion_id):
    gen = obtener_generador(leccion_id)
    esperadas = gen.FORMAS if leccion_id != N5 else {
        **{f: x * (1 - gen.PROPORCION_OPERACIONES) for f, x in gen.numeracion.FORMAS.items()},
        SEMIRRECTA: 0.6 * gen.PROPORCION_OPERACIONES, ANOTAR: 0.4 * gen.PROPORCION_OPERACIONES}
    reales = proporciones(leccion_id, lambda p: p.datos["forma"])
    assert set(reales) == set(esperadas)
    for forma, x in esperadas.items():
        assert abs(reales[forma] - x) < 0.04, (forma, reales[forma])


@pytest.mark.parametrize("leccion_id", [S1, S2, S3])
def test_proporcion_de_cada_tipo_de_suma(leccion_id):
    esperadas = obtener_generador(leccion_id).TIPOS
    reales = proporciones(leccion_id, lambda p: p.datos["tipo"])
    assert set(reales) == set(esperadas)
    for tipo, x in esperadas.items():
        assert abs(reales[tipo] - x) < 0.04, (tipo, reales[tipo])


def test_los_pesos_suman_uno():
    for leccion_id in (N1, N2, N4, N5, S1, S2, S3):
        gen = obtener_generador(leccion_id)
        gen = gen.numeracion if leccion_id == N5 else gen
        assert sum((gen.TIPOS if leccion_id in (S1, S2, S3) else gen.FORMAS).values()) == pytest.approx(1)


def test_rangos_de_numeracion():
    ns = [p.datos["n"] for p in visibles(N1) if p.datos["forma"] == t3.BLOQUES]
    assert min(ns) == 100 and max(ns) == 200
    ns = [p.datos["n"] for p in visibles(N2)]
    assert min(ns) >= 101 and max(ns) >= 990
    con_cero = [n for n in ns if "0" in str(n)]
    en_medio = [n for n in con_cero if n // 10 % 10 == 0 and n % 10]
    assert 0.36 < len(con_cero) / len(ns) < 0.47 and 0.2 < len(en_medio) / len(ns) < 0.29
    # Ninguna semirrecta escribe ni señala el 1000
    for p in visibles(N4):
        if p.presentacion:
            assert p.presentacion["hasta"] <= 999


def test_semirrecta_en_tres_escalas():
    ps = [p for p in visibles(N4) if p.presentacion]
    escalas = Counter(p.presentacion["marcas_cada"] for p in ps)
    assert set(escalas) == {1, 10, 100}
    for m, x in obtener_generador(N4).PESOS_ESCALA.items():
        assert abs(escalas[m] / len(ps) - x) < 0.05
    for p in ps:
        pres, m = p.presentacion, p.presentacion["marcas_cada"]
        for f in pres["flechas"]:
            assert (f["valor"] - pres["desde"]) % m == 0                 # siempre sobre una marca
            # El número señalado nunca está escrito
            if f["valor"] == p.datos["n"]:
                assert f["valor"] % pres["etiquetas_cada"] or f["valor"] in pres["ocultas"]
        assert (pres["hasta"] - pres["desde"]) / m <= 60                 # las marcas se distinguen


def test_secuencias_de_1_en_1_cruzan_y_todos_los_saltos_salen():
    ps = [p for p in visibles(N4) if p.datos["forma"] == num.SECUENCIA]
    assert {abs(p.datos["salto"]) for p in ps} == {1, 2, 5, 10, 20, 100}
    uno = [num.terminos(p.datos) for p in ps if abs(p.datos["salto"]) == 1]
    assert all(len({t // 10 for t in ts}) == 2 for ts in uno)
    assert any(len({t // 100 for t in ts}) == 2 for ts in uno)


def test_rangos_de_la_suma():
    for p in visibles(S1):
        a, b = p.datos["numeros"]
        assert max(a, b) <= 99 and a + b <= 198
        if p.datos["forma"] == FALTANTE:
            assert b < 10 and lleva(a, b)
    faltantes = sum(p.datos["forma"] == FALTANTE for p in visibles(S1)) / len(visibles(S1))
    assert 0.07 < faltantes < 0.13
    for p in visibles(S3):
        a, b = p.datos["numeros"]
        assert 100 <= max(a, b) and a + b <= 999
        assert lleva(a, b) == (p.datos["tipo"] != "sin_llevar")
    assert {len(str(min(p.datos["numeros"]))) for p in visibles(S3)} == {1, 2, 3}
    assert all(sum(p.datos["numeros"]) <= 99 for p in visibles(S2))


# ─── Columnas ────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("leccion_id, columnas, llevadas", [
    ("g1-u07-l01", ["D", "U"], []),
    ("g1-u07-l02", ["D", "U"], []),
    (S1, ["C", "D", "U"], ["C", "D"]),
    (S3, ["C", "D", "U"], ["C", "D"]),
])
def test_presentacion_en_columnas(leccion_id, columnas, llevadas):
    calculos = [p for p in visibles(leccion_id) if p.datos["forma"] == CALCULO]
    en_columnas = [p for p in calculos if p.presentacion]
    esperada = obtener_generador(leccion_id).PROPORCION_COLUMNAS
    assert abs(len(en_columnas) / len(calculos) - esperada) < 0.04
    for p in en_columnas:
        # Los recuadros y las columnas son siempre los mismos: no dicen si el problema lleva
        assert p.presentacion == {"tipo": "columnas", "numeros": p.datos["numeros"],
                                  "signo": p.datos["operaciones"][0], "columnas": columnas, "llevadas": llevadas}
        assert list(p.huecos) == ["resultado"]          # un solo hueco, con números completos
        assert "salto" not in p.datos


@pytest.mark.parametrize("leccion_id", ["g1-u07-l01", "g1-u07-l02", S1, S3])
def test_con_el_signo_oculto_no_hay_columnas(leccion_id):
    assert all(p.presentacion is None for p in muestra(leccion_id) if not p.modos.mostrar_signo)


def test_columnas_valida_los_lugares():
    assert comun.columnas([47, 8], RESTA, 2, con_llevadas=False)["columnas"] == ["D", "U"]
    with pytest.raises(ValueError):
        comun.columnas([147, 8], SUMA, 2, con_llevadas=True)


def test_un_problema_guardado_de_la_version_1_se_sigue_corrigiendo():
    """g1-u07-l01 y l02 subieron de versión: los problemas ya guardados no traen presentación."""
    for leccion_id in ("g1-u07-l01", "g1-u07-l02"):
        gen = obtener_generador(leccion_id)
        assert gen.version == 2
        p = armar(leccion_id, [45, 23], [SUMA if leccion_id.endswith("l01") else RESTA])
        p.generador_version = 1
        assert gen.corregir(p, solucion(p)).correcto and gen.texto_pista(p, 3)


# ─── Errores de llevar ───────────────────────────────────────────────────────

@pytest.mark.parametrize("leccion_id, a, b, respuesta, regla", [
    (S1, 47, 38, 75, "olvido_llevar"),
    (S1, 47, 38, 715, "suma_completa_en_la_columna"),
    (S1, 47, 38, 76, "llevada_en_otra_columna"),
    (S1, 23, 45, 78, "llevo_sin_necesidad"),
    (S1, 47, 38, 9, "resto"),
    (S1, 47, 38, 84, "conto_uno_menos"),
    (S1, 47, 38, 86, "conto_uno_mas"),
    (S1, 47, 38, 95, "error_de_decena"),
    (S1, 47, 38, 47, "copio_sumando"),
    (S1, 48, 75, 113, "olvido_llevar"),          # olvidó solo la de las unidades
    (S1, 48, 75, 23, "olvido_llevar"),           # olvidó solo la de las decenas
    (S1, 72, 53, 25, "olvido_llevar"),
    (S3, 264, 26, 280, "olvido_llevar"),
    (S3, 859, 8, 8517, "suma_completa_en_la_columna"),
    (S3, 367, 425, 882, "llevada_en_otra_columna"),
    (S3, 234, 59, 824, "mal_alineado"),
    (S3, 234, 352, 596, "llevo_sin_necesidad"),
    (S3, 234, 352, 486, "error_de_centena"),
])
def test_errores_de_llevar(leccion_id, a, b, respuesta, regla):
    gen = obtener_generador(leccion_id)
    tipo = next(t for t in gen.TIPOS if gen.rango_ok(
        {"numeros": [a, b], "operaciones": [SUMA], "forma": CALCULO, "tipo": t}))
    for presentacion in (None, comun.columnas([a, b], SUMA, 3, con_llevadas=True)):
        p = armar(leccion_id, [a, b], [SUMA], extra={"tipo": tipo}, presentacion=presentacion)
        assert error(leccion_id, p, "resultado", respuesta) == SUM + regla


def test_llevar_por_columnas_contra_la_suma_directa():
    rng = random.Random(1)
    for _ in range(500):
        a, b = rng.randint(1, 999), rng.randint(1, 999)
        assert ll._sumar_olvidando(a, b, set()) == a + b
        assert bool(ll.columnas_que_llevan(a, b)) == lleva(a, b)
        for fn in (ll.olvido_llevar, ll.suma_completa, ll.llevada_a_otra_columna, ll.llevo_sin_necesidad):
            assert a + b not in fn(a, b)
        assert bool(ll.olvido_llevar(a, b)) == lleva(a, b)


@pytest.mark.parametrize("leccion_id", [S1, S3])
def test_el_banco_siempre_trae_un_error_de_llevar(leccion_id):
    for p in visibles(leccion_id):
        if p.datos["forma"] == CALCULO:
            assert any(o.regla in ll.PREFERIDAS_LLEVAR for o in p.huecos["resultado"].banco), p.datos


def test_banco_sin_preferidas_no_cambia():
    distractores = [("a.b.c", Decimal(k)) for k in range(1, 9)]
    argumentos = dict(correcta=Decimal(20), distractores=distractores, cantidad=4, es_valido=lambda v: v >= 0)
    a = armar_banco(rng=random.Random(5), **argumentos)
    assert a == armar_banco(rng=random.Random(5), preferidas=frozenset({"otra.regla.x"}), **argumentos)
    con = [("p.q.r", Decimal(99)), *distractores]
    for s in range(30):
        banco = armar_banco(rng=random.Random(s), **{**argumentos, "distractores": con}, preferidas={"p.q.r"})
        assert Decimal(99) in [o.valor for o in banco] and len({o.valor for o in banco}) == 4


# ─── Características de la suma ──────────────────────────────────────────────

def test_expresiones_de_las_caracteristicas():
    p = armar(S2, [26, 41], [SUMA], CONMUTATIVA, extra={"tipo": CONMUTATIVA})
    assert texto(p) == "26 + 41 = 41 + _" and solucion(p) == {"faltante": "26"}
    assert error(S2, p, "faltante", 41) == SUM + "repitio_el_sumando"
    assert error(S2, p, "faltante", 67) == SUM + "escribio_la_suma"
    p = armar(S2, [29, 8, 2], [SUMA, SUMA], ASOCIATIVA, extra={"tipo": ASOCIATIVA, "parentesis": 1})
    assert texto(p) == "29 + ( 8 + 2 ) = 29 + _ = _" and solucion(p) == {"paso": "10", "resultado": "39"}
    assert error(S2, p, "paso", 8) == SUM + "parentesis_sin_sumar"
    assert error(S2, p, "resultado", 37) == SUM + "omitio_un_sumando"
    p = armar(S2, [4, 6, 14], [SUMA, SUMA], ASOCIATIVA, extra={"tipo": ASOCIATIVA, "parentesis": 0})
    assert texto(p) == "( 4 + 6 ) + 14 = _ + 14 = _" and solucion(p) == {"paso": "10", "resultado": "24"}
    p = armar(S2, [34, 0], [SUMA], extra={"tipo": "cero"})
    assert error(S2, p, "resultado", 0) == SUM + "cero_cambia_el_numero"
    assert error(S2, p, "resultado", 340) == SUM + "cero_cambia_el_numero"


def test_con_el_signo_oculto_las_caracteristicas_preguntan_el_signo():
    ps = [p for p in muestra(S2) if not p.modos.mostrar_signo]
    assert ps and all(p.datos["forma"] == CALCULO and 0 not in p.datos["numeros"] for p in ps)
    assert all(p.enunciado["situacion"] in ("unir_muchos", "unir_tres") for p in ps)


# ─── Valor posicional ────────────────────────────────────────────────────────

def test_expresiones_de_tres_cifras():
    assert texto(armar_num(N2, t3.centenas_decenas_unidades(305))) == "305 = _ centenas, _ decenas y _ unidades"
    assert texto(armar_num(N2, t3.componer_centenas(305))) == "3 centenas y 5 unidades = _"
    assert texto(armar_num(N2, t3.componer_centenas(111))) == "1 centena, 1 decena y 1 unidad = _"
    assert texto(armar_num(N2, t3.formar_partes(483))) == "400 , 80 y 3 forman _"
    assert texto(armar_num(N2, t3.formar_partes(904))) == "900 y 4 forman _"
    p = armar_num(N2, t3.descomponer_centenas(904))
    assert texto(p) == "904 = _ y _" and solucion(p) == {"centena": "900", "unidad": "4"}
    assert [texto(armar_num(N1, t3.equivalencia(k))) for k in t3.TIPOS_EQUIVALENCIA] == [
        "100 = _ decenas", "10 decenas = _", "1 centena = _ decenas", "1 centena = _ unidades"]


@pytest.mark.parametrize("leccion_id, planteo, hueco, respuesta, regla", [
    (N2, t3.formar_partes(305), "resultado", 3005, "escribio_por_partes"),
    (N2, t3.formar_partes(305), "resultado", 35, "olvido_el_cero"),
    (N2, num.nombre(305), "resultado", 35, "olvido_el_cero"),
    (N2, num.nombre(352), "resultado", 30052, "escribio_por_partes"),
    (N2, num.nombre(352), "resultado", 3052, "escribio_por_partes"),
    (N2, t3.componer_centenas(350), "resultado", 35, "olvido_el_cero"),
    (N2, t3.bloques(352), "resultado", 532, "confundio_centenas_decenas"),
    (N2, t3.bloques(352), "resultado", 325, "confundio_decenas_unidades"),
    (N2, t3.bloques(352), "resultado", 253, "invirtio_cifras"),
    (N2, t3.bloques(352), "resultado", 10, "conto_los_bloques_como_unidades"),
    (N2, t3.bloques(352), "resultado", 52, "olvido_las_centenas"),
    (N2, t3.bloques(352), "resultado", 452, "centena_de_mas"),
    (N2, t3.centenas_decenas_unidades(568), "centenas", 6, "confundio_centenas_decenas"),
    (N2, t3.centenas_decenas_unidades(568), "centenas", 500, "escribio_el_valor"),
    (N2, t3.descomponer_centenas(568), "centena", 5, "descompuso_por_cifras"),
    (N2, t3.descomponer_centenas(568), "decena", 600, "valor_de_otro_lugar"),
    (N2, t3.descomponer_centenas(568), "centena", 568, "escribio_el_total"),
    (N1, t3.bloques(100), "resultado", 10, "cero_de_mas_o_de_menos"),
    (N1, t3.equivalencia("cien_en_decenas"), "resultado", 100, "confundio_la_equivalencia"),
    (N1, num.formar(70, 30, falta=1), "faltante", 40, "decena_de_mas"),
    (N1, num.formar(70, 30, falta=1), "faltante", 3, "escribio_cuantas_decenas"),
    (N4, t3.leer_escala(270, 10), "resultado", 230, "conto_desde_la_derecha"),
    (N4, t3.leer_escala(270, 10), "resultado", 207, "conto_las_marcas_de_uno_en_uno"),
    (N4, t3.leer_escala(270, 10), "resultado", 280, "conto_una_marca_de_mas_o_de_menos"),
    (N4, t3.leer_escala(187, 1), "resultado", 183, "conto_desde_la_derecha"),
    (N4, t3.leer_escala(187, 1), "resultado", 197, "partio_de_otro_numero"),
    (N4, num.secuencia(270, 10, 5, [3]), "termino3", 200, "no_cambio_la_centena"),
    (N4, num.secuencia(197, 1, 5, [3]), "termino3", 190, "no_cambio_la_decena"),
    (N4, num.secuencia(300, 100, 5, [2]), "termino2", 410, "confundio_el_salto"),
])
def test_errores_de_valor_posicional_y_semirrecta(leccion_id, planteo, hueco, respuesta, regla):
    assert error(leccion_id, armar_num(leccion_id, planteo), hueco, respuesta) == NUM + regla


@pytest.mark.parametrize("a, b, respuesta, regla", [
    (35, 158, "mayor", "comparo_la_primera_cifra"),
    (582, 635, "mayor", "comparo_las_decenas"),
    (469, 471, "mayor", "comparo_las_unidades"),
    (958, 985, "mayor", "comparo_las_unidades"),
    (451, 458, "mayor", "simbolo_al_reves"),
    (451, 458, "igual", "marco_igual"),
    (427, 427, "menor", "no_vio_que_son_iguales"),
])
def test_errores_al_comparar_tres_cifras(a, b, respuesta, regla):
    p = armar_num(N5, num.comparar(a, b, con_enunciado=False))
    assert error(N5, p, "relacion", respuesta) == NUM + regla


def test_ordenar_tres_cifras():
    gen = obtener_generador(N5)
    p = armar_num(N5, num.ordenar([482, 417, 935, 150], True))
    casos = {(935, 482, 417, 150): NUM + "ordeno_al_reves", (150, 482, 935, 417): NUM + "ordeno_por_las_unidades",
             (417, 935, 150, 482): NUM + "ordeno_por_las_decenas", (150, 482, 417, 935): NUM + "cambio_dos_vecinos",
             (935, 150, 482, 417): "no_clasificado"}
    for orden, regla in casos.items():
        assert gen.corregir(p, {"orden": [str(x) for x in orden]}).huecos["orden"].error == regla
    assert gen.corregir(p, {"orden": ["150", "417", "482", "935"]}).correcto


def test_ubicar_las_flechas_salen_de_errores_tipicos():
    gen = obtener_generador(N4)
    ps = [p for p in visibles(N4) if p.datos["forma"] == num.UBICAR]
    clasificadas = sum(gen.clasificar_error(p, num.HUECO_FLECHA, x) != "no_clasificado"
                       for p in ps for x in "ABC" if x != p.huecos[num.HUECO_FLECHA].correcta)
    assert clasificadas / (2 * len(ps)) > 0.85
    assert r3.posiciones_erroneas_3(270, 10) == [230, 170, 370]


def test_nombres_hasta_999():
    casos = {100: "cien", 101: "ciento uno", 115: "ciento quince", 200: "doscientos", 305: "trescientos cinco",
             522: "quinientos veintidós", 700: "setecientos", 916: "novecientos dieciséis",
             999: "novecientos noventa y nueve"}
    assert {n: num.nombre_numero(n) for n in casos} == casos
    assert len({num.nombre_numero(n) for n in range(1000)}) == 1000
    with pytest.raises(ValueError):
        num.nombre_numero(1000)


def test_pistas_de_llevar():
    p = armar(S1, [47, 38], [SUMA], extra={"tipo": "a_decenas"})
    assert obtener_generador(S1).texto_pista(p, 3) == (
        "En las unidades, 7 + 8 = 15: escribe 5 y lleva 1 a las decenas. Ahora suma 4 + 3 + 1 que llevas.")
    p = armar(S3, [382, 246], [SUMA], extra={"tipo": "a_centenas"})
    assert "En las decenas, 8 + 4 = 12: escribe 2 y lleva 1 a las centenas." in obtener_generador(S3).texto_pista(p, 3)


def test_planteo_en_columnas_solo_dentro_del_rango():
    gen = obtener_generador(S3)
    fuera = gen._armar(Planteo([700, 400], [SUMA], extra={"tipo": "sin_llevar"}), BANCO, random.Random(0))
    assert not gen.en_rango(fuera)
