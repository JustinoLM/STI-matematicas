"""
Generadores de 2.º grado de la fase 8b: decenas y centenas completas (U1 L3), saltos en la semirrecta
(U1 L5, versión 2), resta pidiendo prestado (U4 L1 a L3), cinta (U4 L4), longitudes (U6 L2) y
secuencias (U9 L2).

Las propiedades generales las comprueba la prueba parametrizada de test_nucleo_lecciones_g1.py. Aquí:
proporciones, rangos, presentación y errores propios de cada lección, y lo que necesita la base
(préstamos como eventos, teclado con cantidades, medallas y prerrequisitos editados).
"""

import random
from collections import Counter
from decimal import Decimal as D

import pytest
from sqlalchemy import delete, select

from app.models.curriculo import PrerrequisitoDefecto
from app.models.nucleo import XP_LECCION_DOMINADA, NucleoEvento, NucleoExperiencia
from app.nucleo import registro
from app.nucleo.lecciones.naturales import comun
from app.nucleo.lecciones.naturales import g2_u09_l02 as sec
from app.nucleo.lecciones.naturales import numeracion as num
from app.nucleo.lecciones.naturales import reagrupar as re_
from app.nucleo.lecciones.naturales import reglas_prestamo as rp
from app.nucleo.lecciones.naturales.comun import (
    ANOTAR,
    CALCULO,
    CINTA,
    CINTA_SIGNO,
    RESTA,
    SEMIRRECTA,
    SUMA,
    operar,
    pide_prestado,
)
from app.nucleo.modos import ModoRespuesta, ModosProblema
from app.nucleo.parametros import ParametrosNucleo
from app.nucleo.problema import (
    HuecoCantidad,
    problema_a_dict,
    problema_desde_dict,
    solucion,
)
from app.nucleo.registro import obtener_generador
from app.nucleo.servicios.habilitacion import ServicioHabilitacion
from app.nucleo.servicios.motivacion import ServicioMotivacion
from app.nucleo.servicios.practica import ServicioPractica
from app.nucleo.validacion import RespuestaMalFormada
from app.services.curriculo_service import cargar_programa, leer_programa
from tests.conftest import TestSessionLocal
from tests.test_nucleo_lecciones_g1 import BANCO, armar, armar_num
from tests.test_nucleo_lecciones_g2 import error, proporciones, texto, visibles
from tests.test_nucleo_practica import Reloj, preparar, respuesta_bien, respuesta_mal

U1L3, U1L5 = "g2-u01-l03", "g2-u01-l05"
R1, R2, R3 = "g2-u04-l01", "g2-u04-l02", "g2-u04-l03"
CIN, LON, SEC = "g2-u04-l04", "g2-u06-l02", "g2-u09-l02"
NUM, SUM, RES, SECU = "naturales.numeracion.", "naturales.suma.", "naturales.resta.", "naturales.secuencias."
SIN_DIAGNOSTICO = ParametrosNucleo(diagnostico_activo=False)
SIN_SIGNO = ModosProblema(mostrar_signo=False, mostrar_iconos=True, respuesta=ModoRespuesta.BANCO)


def cerca(reales: dict, esperadas: dict, margen=0.04):
    assert set(reales) == {k for k, v in esperadas.items() if v}
    for k, v in reales.items():
        assert v == pytest.approx(esperadas[k], abs=margen), k


# ─── Resta pidiendo prestado ─────────────────────────────────────────────────

@pytest.mark.parametrize("leccion_id", [R1, R2, R3])
def test_proporcion_de_cada_tipo_de_resta(leccion_id):
    gen = obtener_generador(leccion_id)
    assert sum(gen.TIPOS.values()) == pytest.approx(1)
    cerca(proporciones(leccion_id, lambda p: p.datos["tipo"]), gen.TIPOS)
    en_columnas = proporciones(leccion_id, lambda p: p.presentacion is not None)[True]
    assert en_columnas == pytest.approx(gen.PROPORCION_COLUMNAS, abs=0.04)


@pytest.mark.parametrize("leccion_id, cifras", [(R2, {3: .55, 2: .33, 1: .12}), (R3, {3: .55, 2: .3, 1: .15})])
def test_cifras_del_segundo_numero(leccion_id, cifras):
    """Decidirlas una vez por problema evita que repetir hasta un par válido cambie la proporción."""
    reales = proporciones(leccion_id, lambda p: len(str(p.datos["numeros"][1])))
    # El 1 solo cabe en un tipo de cada lección; lo que falta pasa a 2 cifras
    assert reales[3] == pytest.approx(cifras[3], abs=0.04)
    assert reales[1] == pytest.approx(cifras[1] * (0.7 if leccion_id == R2 else 0.4), abs=0.03)


def test_rangos_de_la_resta():
    for p in visibles(R1):
        a, b = p.datos["numeros"]
        assert 10 < a <= 99 and rp.columnas_que_piden(a, b) == [0]
    piden = {"sin_pedir": [], "a_decenas": [0], "a_centenas": [1]}
    for p in visibles(R2):
        a, b = p.datos["numeros"]
        assert 101 <= a <= 999 and rp.columnas_que_piden(a, b) == piden[p.datos["tipo"]]
    for p in visibles(R3):
        a, b = p.datos["numeros"]
        assert a <= 999 and rp.columnas_que_piden(a, b) == [0, 1]
        assert (a // 10 % 10 == 0) == (p.datos["tipo"] == "cero_intermedio")
    # El 0 al final aparece en las tres
    for leccion_id in (R1, R2, R3):
        assert proporciones(leccion_id, lambda p: p.datos["numeros"][0] % 10 == 0)[True] > 0.08


def test_presentacion_de_la_resta_anuncia_la_anotacion_siempre():
    """`prestamos` son los lugares que pueden prestar, pida o no pida el problema."""
    for leccion_id, lugares in ((R1, ["D"]), (R2, ["C", "D"]), (R3, ["C", "D"])):
        for p in visibles(leccion_id)[:600]:
            if p.presentacion:
                assert p.presentacion["tipo"] == "columnas" and p.presentacion["signo"] == RESTA
                assert sorted(p.presentacion["prestamos"]) == lugares and not p.presentacion["llevadas"]
    assert all("prestamos" not in (p.presentacion or {}) for p in visibles("g1-u07-l02")[:300])


@pytest.mark.parametrize("leccion_id, a, b, respuesta, regla", [
    (R1, 52, 38, 26, "menor_del_mayor"),
    (R1, 52, 38, 24, "no_desconto_el_prestamo"),
    (R1, 52, 38, 90, "sumo"),
    (R1, 52, 38, 15, "conto_uno_menos"),
    (R1, 52, 38, 13, "conto_uno_mas"),
    (R1, 52, 38, 52, "copio_numero"),
    (R1, 40, 14, 30, "cero_menos_numero"),
    (R2, 352, 134, 222, "menor_del_mayor"),
    (R2, 352, 134, 228, "no_desconto_el_prestamo"),
    (R2, 352, 134, 118, "desconto_sin_necesidad"),
    (R2, 435, 104, 321, "desconto_sin_necesidad"),
    (R2, 640, 24, 620, "cero_menos_numero"),
    (R2, 857, 16, 697, "mal_alineado"),
    (R3, 462, 179, 317, "menor_del_mayor"),
    (R3, 462, 179, 393, "no_desconto_el_prestamo"),
    (R3, 462, 179, 293, "no_desconto_el_prestamo"),
    (R3, 462, 179, 383, "no_desconto_el_prestamo"),
    (R3, 305, 128, 187, "cero_intermedio"),
    (R3, 305, 128, 227, "cero_intermedio"),
    (R3, 305, 128, 127, "cero_intermedio"),
    (R3, 305, 128, 433, "sumo"),
])
def test_errores_de_pedir_prestado(leccion_id, a, b, respuesta, regla):
    gen = obtener_generador(leccion_id)
    tipo = next(t for t in gen.TIPOS if gen.rango_ok(
        {"numeros": [a, b], "operaciones": [RESTA], "forma": CALCULO, "tipo": t}))
    for presentacion in (None, comun.columnas([a, b], RESTA, len(str(a)), con_llevadas=False, con_prestamos=True)):
        p = armar(leccion_id, [a, b], [RESTA], extra={"tipo": tipo}, presentacion=presentacion)
        assert error(leccion_id, p, "resultado", respuesta) == RES + regla


def test_pedir_por_columnas_contra_la_resta_directa():
    rng = random.Random(1)
    for _ in range(2000):
        a = rng.randint(2, 999)
        b = rng.randint(1, a)
        piden = rp.columnas_que_piden(a, b)
        assert rp._restar_sin_descontar(a, b, set()) == a - b and bool(piden) == pide_prestado(a, b)
        for fn in (rp.no_desconto, rp.desconto_sin_necesidad, rp.cero_intermedio):
            assert a - b not in fn(a, b), (fn.__name__, a, b)
        assert bool(rp.no_desconto(a, b)) == bool(piden)


@pytest.mark.parametrize("leccion_id", [R1, R2, R3])
def test_el_banco_siempre_trae_un_error_de_prestamo(leccion_id):
    for p in visibles(leccion_id):
        assert any(o.regla in rp.PREFERIDAS_PRESTAMO for o in p.huecos["resultado"].banco), p.datos


def test_pistas_de_la_resta_sin_dar_el_resultado():
    p = armar(R3, [305, 128], [RESTA], extra={"tipo": "cero_intermedio"})
    gen = obtener_generador(R3)
    pistas = [gen.texto_pista(p, n) for n in (1, 2, 3)]
    assert len(set(pistas)) == 3 and all("177" not in t for t in pistas)
    assert "las decenas en 9" in pistas[2]
    p = armar(R3, [462, 179], [RESTA], extra={"tipo": "doble"})
    assert "tampoco alcanza" in gen.texto_pista(p, 3)


# ─── U1 L3: decenas y centenas completas ─────────────────────────────────────

def test_proporciones_de_u1_l3():
    gen = obtener_generador(U1L3)
    esperadas = {**{f: x / 2 for f, x in gen.numeracion.FORMAS.items()}, CALCULO: 0.5}
    cerca(proporciones(U1L3, lambda p: p.datos["forma"]), esperadas)
    ops = Counter(p.datos["tipo"] for p in visibles(U1L3) if p.datos["forma"] == CALCULO)
    cerca({k: v / ops.total() for k, v in ops.items()}, gen.operaciones.TIPOS)


def test_rangos_de_u1_l3():
    for p in visibles(U1L3):
        if p.datos["forma"] == CALCULO:
            a, b = p.datos["numeros"]
            r = operar(a, p.datos["operaciones"][0], b)
            assert a % 10 == b % 10 == 0 and 10 <= r <= 900 and max(a, b) <= 900
        else:
            assert 11 <= p.datos["n"] <= 819 or p.datos["forma"] == re_.CUANTAS_DECENAS
            assert p.presentacion == {"tipo": "bloques", "cantidades": [p.datos["n"]], "partes": p.datos["partes"]}


@pytest.mark.parametrize("planteo, escrito, correcta, errores", [
    (re_.reagrupar(0, 2, 16), "2 decenas y 16 unidades = _", 36,
     {216: "escribio_una_cifra_tras_otra", 26: "no_paso_el_grupo_nuevo", 18: "sumo_sin_ver_el_lugar",
      46: "grupo_de_mas_o_de_menos", 63: "invirtio_cifras", 37: "conto_uno_mas"}),
    (re_.reagrupar(2, 15, 8), "2 centenas, 15 decenas y 8 unidades = _", 358,
     {2158: "escribio_una_cifra_tras_otra", 258: "no_paso_el_grupo_nuevo", 25: "sumo_sin_ver_el_lugar"}),
    (re_.cuantas_unidades(1, 6), "1 decena y 6 unidades = _ unidades", 16,
     {7: "sumo_sin_ver_el_lugar", 6: "conto_solo_una_parte", 61: "invirtio_cifras"}),
    (re_.cuantas_decenas(1, 4), "1 centena y 4 decenas = _ decenas", 14,
     {140: "escribio_el_numero", 5: "sumo_sin_ver_el_lugar", 104: "conto_la_centena_como_100_decenas",
      4: "conto_solo_una_parte"}),
    (re_.cuantas_decenas(1, 0), "1 centena = _ decenas", 10, {100: "escribio_el_numero", 1: "sumo_sin_ver_el_lugar"}),
])
def test_reagrupar_y_sus_errores(planteo, escrito, correcta, errores):
    p = armar_num(U1L3, planteo)
    assert texto(p) == escrito and solucion(p) == {"resultado": str(correcta)}
    for respuesta, regla in errores.items():
        assert error(U1L3, p, "resultado", respuesta) == NUM + regla


@pytest.mark.parametrize("a, op, b, tipo, errores", [
    (50, SUMA, 80, "suma_decenas", {13: SUM + "olvido_los_ceros", 30: SUM + "resto", 120: SUM + "error_de_decena"}),
    (150, RESTA, 60, "resta_decenas", {9: RES + "olvido_los_ceros", 190: RES + "no_desconto_el_prestamo",
                                       110: RES + "menor_del_mayor", 210: RES + "sumo"}),
    (300, SUMA, 500, "suma_centenas", {8: SUM + "olvido_los_ceros", 700: SUM + "error_de_centena"}),
])
def test_errores_con_decenas_y_centenas_completas(a, op, b, tipo, errores):
    p = armar(U1L3, [a, b], [op], extra={"tipo": tipo})
    for respuesta, regla in errores.items():
        assert error(U1L3, p, "resultado", respuesta) == regla


def test_las_reglas_de_las_lecciones_mixtas_no_repiten_codigo():
    for leccion_id in (U1L3, U1L5):
        codigos = [r.codigo for r in obtener_generador(leccion_id).reglas_error()]
        assert len(codigos) == len(set(codigos)) and {c.split(".")[1] for c in codigos} == {
            "numeracion", "suma", "resta"}


# ─── U1 L5: saltos en la semirrecta ──────────────────────────────────────────

def test_saltos_de_1_10_y_100_sin_pasar_de_999():
    gen = obtener_generador(U1L5)
    assert gen.version == 2
    ps = [p for p in visibles(U1L5) if p.datos["forma"] in (SEMIRRECTA, ANOTAR)]
    saltos = Counter(p.presentacion["salto"] for p in ps)
    cerca({k: v / len(ps) for k, v in saltos.items()}, gen.operaciones.PESOS_SALTO, 0.06)
    for p in ps:
        pr, (a, b) = p.presentacion, p.datos["numeros"]
        r = operar(a, p.datos["operaciones"][0], b)
        assert 100 <= min(a, r) and max(a, r) <= 999
        cada = pr.get("marcas_cada", 1)
        # Los dos extremos caen en una marca y se ven en la ventana
        for n in (a, r):
            assert pr["desde"] <= n <= pr["hasta"] and (n - pr["desde"]) % cada == 0
        assert (pr["hasta"] - pr["desde"]) / cada <= 30
        assert pr["hasta"] <= 999                       # el 1000 no es de 2.º


def test_contar_cada_salto_como_uno():
    gen = obtener_generador(U1L5)
    rng = random.Random(3)
    vistos = 0
    for _ in range(2000):
        p = gen.crear(rng, BANCO)
        if p.datos["forma"] == SEMIRRECTA and p.presentacion["salto"] == 10 and p.datos["operaciones"] == [SUMA]:
            a, b = p.datos["numeros"]
            assert gen.clasificar_error(p, "resultado", D(a + b // 10)) == SUM + "conto_los_saltos_como_uno"
            vistos += 1
    assert vistos > 20


def test_los_problemas_de_la_version_1_de_u1_l5_se_siguen_corrigiendo():
    """Los guardados antes de la fase 8b son de numeración y llevan generador_version 1."""
    gen = obtener_generador(U1L5)
    vistos = set()
    for p in visibles(U1L5):
        if p.datos["forma"] in (SEMIRRECTA, ANOTAR):
            continue
        crudo = problema_a_dict(p)
        crudo["generador_version"] = 1
        viejo = problema_desde_dict(crudo)
        assert gen.corregir(viejo, solucion(viejo)).correcto and gen.texto_pista(viejo, 2)
        vistos.add(p.datos["forma"])
    assert vistos == {num.COMPARAR, num.ORDENAR}


# ─── Cinta ───────────────────────────────────────────────────────────────────

def test_cinta_proporciones_rangos_y_lo_que_falta():
    gen = obtener_generador(CIN)
    cerca(proporciones(CIN, lambda p: p.datos["falta"]), gen.FALTA)
    cerca(proporciones(CIN, lambda p: p.datos["forma"]), gen.FORMAS)
    for p in visibles(CIN):
        pr, (a, b) = p.presentacion, p.datos["numeros"]
        falta = p.datos["falta"]
        correcta = int(p.huecos["resultado"].correcta)
        datos = [pr["total"], *pr["partes"]]
        assert pr["tipo"] == "cinta" and datos.count(None) == 1
        assert datos.index(None) == ["total", "parte1", "parte2"].index(falta)
        total, p1, p2 = [correcta if x is None else x for x in datos]
        assert total == p1 + p2 and 6 <= total <= 20 and min(p1, p2) >= 2
        assert p.datos["operaciones"] == [SUMA if falta == "total" else RESTA]
        assert ("operador" in p.huecos) == (p.datos["forma"] == CINTA_SIGNO)
        # La operación contraria siempre está entre las opciones (salvo si coincide con la correcta o es un dato)
        assert D(a + b if falta != "total" else abs(a - b)) in [o.valor for o in p.huecos["resultado"].banco]


def test_la_cinta_no_dice_la_operacion():
    for p in visibles(CIN)[:400]:
        if p.datos["forma"] == CINTA:
            publico = str(problema_a_dict(p, incluir_respuestas=False)["segmentos"])
            assert "+" not in publico and "−" not in publico and texto(p) == "? = _"


def test_cinta_con_el_signo_oculto_pregunta_solo_el_signo():
    gen, rng = obtener_generador(CIN), random.Random(2)
    for _ in range(200):
        p = gen.crear(rng, SIN_SIGNO)
        assert list(p.huecos) == ["operador"] and p.presentacion["tipo"] == "cinta"
        assert gen.corregir(p, solucion(p)).correcto


# ─── Longitudes ──────────────────────────────────────────────────────────────

def longitud(a, op, b, tipo="completas", modos=BANCO):
    gen = obtener_generador(LON)
    unidades = ["cm"] if tipo == "cm" else ["cm", "mm"]
    base = [m[0] if tipo == "cm" else 10 * m[0] + m[1] for m in (a, b)]
    pl = comun.Planteo(base, [op], forma=CALCULO, situacion="longitud_unir",
                       extra={"tipo": tipo, "medidas": [list(a), list(b)], "unidades": unidades})
    return gen._armar(pl, modos, random.Random(0))


def test_longitudes_sin_llevar_y_con_banco_de_cantidades():
    gen = obtener_generador(LON)
    cerca(proporciones(LON, lambda p: p.datos["tipo"]), gen.TIPOS)
    for p in visibles(LON):
        h = p.huecos["resultado"]
        assert isinstance(h, HuecoCantidad) and h.unidades == (("cm",) if p.datos["tipo"] == "cm" else ("cm", "mm"))
        (c1, m1), (c2, m2) = p.datos["medidas"]
        op = p.datos["operaciones"][0]
        assert not (comun.lleva if op == SUMA else pide_prestado)(c1, c2)
        assert 0 <= operar(m1, op, m2) <= 9
        assert all(len(o.valor) == len(h.unidades) and min(o.valor) >= 0 for o in h.banco)


def test_expresion_y_errores_de_longitudes():
    p = longitud((10, 5), SUMA, (3, 4))
    assert texto(p) == "10 cm 5 mm + 3 cm 4 mm = _" and solucion(p) == {"resultado": {"cm": "13", "mm": "9"}}
    assert p.enunciado["medidas"] == ["10 cm 5 mm", "3 cm 4 mm"]
    gen = obtener_generador(LON)
    for respuesta, regla in {(7, 1): "resto", (14, 8): "mezclo_las_unidades", (13, 5): "opero_solo_una_unidad",
                             (10, 9): "opero_solo_una_unidad", (9, 13): "cambio_las_unidades",
                             (12, 9): "conto_uno_menos", (13, 8): "conto_uno_menos", (23, 9): "error_de_decena",
                             (10, 5): "copio_sumando"}.items():
        assert gen.clasificar_error(p, "resultado", tuple(D(x) for x in respuesta)) == SUM + regla
    p = longitud((25, 0), SUMA, (13, 0), "cm")
    assert texto(p) == "25 cm + 13 cm = _" and solucion(p) == {"resultado": {"cm": "38"}}
    assert gen.clasificar_error(p, "resultado", (D(12),)) == SUM + "resto"
    p = longitud((10, 5), RESTA, (2, 0), "una_unidad")
    assert texto(p) == "10 cm 5 mm − 2 cm = _" and solucion(p) == {"resultado": {"cm": "8", "mm": "5"}}
    assert gen.clasificar_error(p, "resultado", (D(10), D(3))) == RES + "mezclo_las_unidades"


def test_banco_de_cantidades_ida_y_vuelta_y_validacion():
    gen = obtener_generador(LON)
    p = gen.crear(random.Random(5), BANCO)
    publico = problema_a_dict(p, incluir_respuestas=False)["huecos"]
    publico = next(h for h in (publico.values() if isinstance(publico, dict) else publico) if h["id"] == "resultado")
    assert "correcta" not in publico and all(set(o) == {"valor"} for o in publico["banco"])
    copia = problema_desde_dict(problema_a_dict(p))
    assert copia.huecos["resultado"].banco == p.huecos["resultado"].banco
    with pytest.raises(RespuestaMalFormada):
        gen.corregir(p, {"resultado": ["777"] * len(p.huecos["resultado"].unidades)})


# ─── Secuencias ──────────────────────────────────────────────────────────────

def test_secuencias_proporciones_y_rangos():
    gen = obtener_generador(SEC)
    assert gen.caminos == ("naturales.secuencias",)
    cerca(proporciones(SEC, lambda p: p.datos["forma"]), gen.FORMAS)
    cerca(proporciones(SEC, lambda p: abs(p.datos["salto"])), gen.PASOS)
    assert proporciones(SEC, lambda p: p.datos["salto"] < 0)[True] == pytest.approx(0.4, abs=0.04)
    posiciones = set()
    for p in visibles(SEC):
        ts = num.terminos(p.datos)
        assert all(0 <= t <= 999 for t in ts)
        # El enunciado no dice cuánto cambia: es lo que se pregunta
        assert p.enunciado["cantidades"] == [] and "salto" not in str(p.enunciado)
        ocultos = {num.indice_termino(h) for h in p.huecos}
        assert any(i not in ocultos and i + 1 not in ocultos for i in range(len(ts) - 1))
        posiciones |= ocultos - {None}
    assert posiciones == set(range(6))


@pytest.mark.parametrize("inicio, salto, hueco, respuesta, regla", [
    (5, 4, 2, 10, "sumo_1_en_vez_del_paso"),
    (5, 4, 2, 9, "repitio_el_anterior"),
    (5, 4, 2, 5, "sentido_contrario"),
    (5, 4, 2, 14, "uso_otro_paso"),
    (5, 4, 2, 17, "se_salto_un_termino"),
    (47, -3, 1, 46, "sumo_1_en_vez_del_paso"),
    (47, -3, 1, 50, "sentido_contrario"),
    (12, 3, 0, 18, "sentido_contrario"),            # el primero se busca desde el segundo (15)
    (12, 3, 0, 14, "sumo_1_en_vez_del_paso"),
    (175, 10, 3, 105, "no_cambio_la_decena"),       # 195 + 10 → 105
])
def test_errores_en_secuencias(inicio, salto, hueco, respuesta, regla):
    p = armar_num(SEC, num.secuencia(inicio, salto, 6, [hueco], desde_el_primero=True))
    [h] = p.huecos
    assert int(p.huecos[h].correcta) == inicio + salto * hueco
    assert error(SEC, p, h, respuesta) == SECU + regla


def test_reconocer_el_patron():
    p = armar_num(SEC, sec.patron(212, -10, 4))
    assert texto(p) == "212 , 202 , 192 , 182 . Cada vez _ _"
    assert solucion(p) == {"operador": "resta", "paso": "10"}
    assert error(SEC, p, "operador", "suma") == SECU + "patron_al_reves"
    assert error(SEC, p, "paso", 11) == SECU + "patron_mal_contado"
    assert error(SEC, p, "paso", 20) == SECU + "patron_entre_no_vecinos"
    assert error(SEC, p, "paso", 212) == SECU + "patron_copio_un_termino"


def test_las_secuencias_de_1_no_pueden_empezar_con_un_hueco():
    with pytest.raises(ValueError):
        num.secuencia(6, 2, 5, [0])


def test_el_banco_de_secuencias_trae_un_error_propio():
    for p in visibles(SEC):
        if p.datos["forma"] == num.SECUENCIA:
            for h in p.huecos.values():
                assert any(o.regla in sec.PREFERIDAS_SECUENCIAS for o in h.banco), p.datos


# ─── Con la base ─────────────────────────────────────────────────────────────

@pytest.mark.db
@pytest.mark.asyncio
async def test_los_prestamos_quedan_en_los_eventos_y_no_se_califican():
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, grado=2, habilitar=(R3,))
        serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(2), reloj=Reloj())
        sesion = await serv.iniciar_sesion(est.id)
        ps = await serv.siguiente(est.id, sesion.id)
        eventos = [{"tipo": "prestamo", "valor": {"columna": "C", "valor": 2}, "ms": 900},
                   {"tipo": "prestamo", "valor": {"columna": "C", "valor": None}, "ms": 1500}]
        r = await serv.responder(est.id, sesion.id, ps.id, respuesta_bien(ps), 2000, eventos=eventos)
        assert r["correcto"]
        filas = (await db.execute(select(NucleoEvento).where(NucleoEvento.tipo == "prestamo")
                                  .order_by(NucleoEvento.ms))).scalars().all()
        assert [f.valor for f in filas] == [{"columna": "C", "valor": 2}, {"columna": "C", "valor": None}]


@pytest.mark.db
@pytest.mark.asyncio
@pytest.mark.parametrize("grado, con_banco", [(2, True), (4, False)])
async def test_longitudes_con_banco_y_con_teclado(grado, con_banco):
    """Un estudiante de 4.º que repasa la lección escribe cada número de la cantidad."""
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, grado=grado, habilitar=(LON,))
        serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(7), reloj=Reloj())
        sesion = await serv.iniciar_sesion(est.id)
        ps = await serv.siguiente(est.id, sesion.id)
        h = problema_desde_dict(ps.problema).huecos["resultado"]
        assert (h.banco is not None) == con_banco
        r = await serv.responder(est.id, sesion.id, ps.id, respuesta_mal(ps), 1000)
        assert not r["correcto"] and not r["problema_terminado"]
        assert (await serv.responder(est.id, sesion.id, ps.id, respuesta_bien(ps), 1000))["correcto"]


@pytest.mark.db
@pytest.mark.asyncio
async def test_nadie_pierde_medallas_al_crecer_la_unidad_1(monkeypatch):
    unidad1 = ["g2-u01-l01", "g2-u01-l02", "g2-u01-l04", "g2-u01-l05"]
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, grado=2, habilitar=("g2-u01-l01",))
        reloj = Reloj()
        db.add_all([NucleoExperiencia(estudiante_id=est.id, tipo=XP_LECCION_DOMINADA, cantidad=50, leccion_id=k,
                                      primera_vez=True, fecha=reloj()) for k in unidad1])
        await db.flush()
        mot = ServicioMotivacion(db, SIN_DIAGNOSTICO, reloj)

        async def obtenidas():
            return {(m["tipo"], m["clave"], m["grado_medalla"]) for m in (await mot.medallas(est.id))["medallas"]
                    if m["obtenida"]}
        # Como en la fase 8a: U1 L3 todavía no tenía generador
        with monkeypatch.context() as m:
            m.delitem(registro.GENERADORES, U1L3)
            await mot.otorgar_medallas(est.id)
            antes = await obtenidas()
        assert ("unidad", "g2-u01", "") in antes
        assert antes <= await obtenidas()


@pytest.mark.db
@pytest.mark.asyncio
async def test_la_carga_no_pisa_los_prerrequisitos_del_profesor():
    async with TestSessionLocal() as db:
        _, prof, al = await preparar(db, grado=2, habilitar=())
        hab = ServicioHabilitacion(db)
        editados = await hab.editar_prerrequisitos(al.id, prof.id, "g2-u02-l01", ["g1-u07-l01"])
        # La base como antes de la fase 8b: sin el prerrequisito nuevo del programa
        await db.execute(delete(PrerrequisitoDefecto).where(PrerrequisitoDefecto.leccion_id == "g2-u02-l01",
                                                            PrerrequisitoDefecto.prerrequisito_id == "g2-u01-l01"))
        await db.flush()
        assert (await cargar_programa(db, leer_programa())).hubo_cambios
        assert not (await cargar_programa(db, leer_programa())).hubo_cambios
        catalogo = {x["id"]: x for x in await hab.catalogo(al.id, prof.id)}
        assert catalogo["g2-u02-l01"]["prerrequisitos"] == editados == ["g1-u07-l01"]
        assert "g2-u01-l01" in catalogo["g2-u02-l01"]["prerrequisitos_programa"]


@pytest.mark.db
@pytest.mark.asyncio
async def test_el_camino_de_secuencias_aparece_en_mi_camino_y_en_las_medallas():
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, grado=2, habilitar=(SEC,))
        mot = ServicioMotivacion(db, SIN_DIAGNOSTICO, Reloj())
        prog = await mot.progreso(est.id)
        camino = next(c for c in prog["caminos"] if c["camino"] == "naturales.secuencias")
        assert "ecuencias" in str(camino)
        assert SEC in {x["leccion_id"] for u in prog["unidades"] for x in u["lecciones"]}
        medallas = (await mot.medallas(est.id))["medallas"]
        assert ("camino", "naturales.secuencias@2") in {(m["tipo"], m["clave"]) for m in medallas}
