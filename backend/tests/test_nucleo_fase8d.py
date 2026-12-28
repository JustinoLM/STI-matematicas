"""
Pistas en pantalla y sumas entre las multiplicaciones con el signo oculto (fase 8d).

- Servicio y API: los niveles van en orden, niveles apagados, repetir sin cobrar ni contar dos veces, retomar
  la sesión, diagnóstico, costo de la pista 3 y dos peticiones a la vez.
- Textos de las 39 lecciones: tres distintos, sin la respuesta y sin nombrar un dibujo que no está.
- Signo oculto: `6 _ 7 = 13` en cerca de un tercio, con sus errores y sus pistas, y todas las tablas siguen
  saliendo en 10 problemas seguidos.
"""

import asyncio
import json
import random
import re
from collections import Counter

import pytest
from httpx import AsyncClient
from sqlalchemy import func, select

from app.main import app
from app.models.nucleo import NucleoEvento, NucleoProblemaSesion
from app.models.user import Estudiante
from app.nucleo.equilibrio import Recientes
from app.nucleo.lecciones.naturales import formas_multiplicacion as fm
from app.nucleo.modos import ConfigModosLeccion, Modo, ModosProblema, resolver_modos
from app.nucleo.parametros import ParametrosNucleo
from app.nucleo.problema import (
    HuecoCantidad,
    HuecoNumero,
    Numero,
    ProblemaExpresion,
    Texto,
    problema_a_dict,
    problema_desde_dict,
    solucion,
)
from app.nucleo.registro import GENERADORES, obtener_generador, opciones_que_aplican
from app.nucleo.servicios import Prohibido, SaldoInsuficiente
from app.nucleo.servicios.habilitacion import ServicioHabilitacion
from app.nucleo.servicios.practica import ServicioPractica
from app.services.school_service import Conflicto
from tests.conftest import TestSessionLocal
from tests.test_nucleo_lecciones_g1 import armar_num
from tests.test_nucleo_lecciones_g2 import error, texto
from tests.test_nucleo_practica import Reloj, preparar, respuesta_bien, respuesta_mal
from tests.test_nucleo_segundo_grado import _ancestros, _grafo_real
from tests.test_organizacion_escolar import _estudiante, _org, _profesor, _salon

L01 = "g1-u03-l01"
U5L2, U7L1, U7L2 = CON_SIGNO = ("g2-u05-l02", "g2-u07-l01", "g2-u07-l02")
MUL = "naturales.multiplicacion."
SIN_DIAGNOSTICO = ParametrosNucleo(diagnostico_activo=False)
OCULTO = ModosProblema(mostrar_signo=False)

# ─── Pistas en el servicio ───────────────────────────────────────────────────


async def empezar(db, *, parametros=SIN_DIAGNOSTICO, pistas=None):
    est, prof, al = await preparar(db, habilitar=())
    await ServicioHabilitacion(db).habilitar(al.id, prof.id, L01, pistas=pistas)
    serv = ServicioPractica(db, parametros, rng=random.Random(3), reloj=Reloj())
    s = await serv.iniciar_sesion(est.id)
    ps = await serv.siguiente(est.id, s.id)
    return est, prof, al, serv, s, ps


async def niveles_registrados(db, ps) -> list[int]:
    return [v["nivel"] for v in (await db.execute(
        select(NucleoEvento.valor).where(NucleoEvento.problema_sesion_id == ps.id, NucleoEvento.tipo == "pista")
        .order_by(NucleoEvento.id))).scalars()]


@pytest.mark.db
@pytest.mark.asyncio
async def test_los_niveles_van_en_orden():
    async with TestSessionLocal() as db:
        est, _, _, serv, s, ps = await empezar(db)
        for nivel in (2, 3):
            with pytest.raises(Conflicto, match="pista 1"):
                await serv.pista(est.id, s.id, ps.id, nivel)
        assert ps.pista_max_nivel == 0 and await niveles_registrados(db, ps) == []
        await serv.pista(est.id, s.id, ps.id, 1)
        with pytest.raises(Conflicto, match="pista 2"):
            await serv.pista(est.id, s.id, ps.id, 3)
        await serv.pista(est.id, s.id, ps.id, 2)
        await serv.pista(est.id, s.id, ps.id, 3)
        assert ps.pista_max_nivel == 3 and await niveles_registrados(db, ps) == [1, 2, 3]


@pytest.mark.db
@pytest.mark.asyncio
@pytest.mark.parametrize("apagadas, camino", [((1,), (2, 3)), ((2,), (1, 3)), ((1, 2), (3,)), ((1, 3), (2,))])
async def test_un_nivel_apagado_se_salta(apagadas, camino):
    async with TestSessionLocal() as db:
        est, _, _, serv, s, ps = await empezar(db, pistas={str(n): n not in apagadas for n in (1, 2, 3)})
        for n in apagadas:
            with pytest.raises(Prohibido):
                await serv.pista(est.id, s.id, ps.id, n)
        for n in camino:
            assert (await serv.pista(est.id, s.id, ps.id, n))["nivel"] == n
        assert [x["nivel"] for x in await serv.pistas_del_turno(ps)] == list(camino)


@pytest.mark.db
@pytest.mark.asyncio
async def test_repetir_una_pista_no_cobra_ni_cuenta_dos_veces():
    async with TestSessionLocal() as db:
        est, prof, al, serv, s, ps = await empezar(
            db, parametros=ParametrosNucleo(diagnostico_activo=False, costo_pista_nivel_3=5))
        for n in (1, 2):
            await serv.pista(est.id, s.id, ps.id, n)
        with pytest.raises(SaldoInsuficiente, match="5 puntos"):
            await serv.pista(est.id, s.id, ps.id, 3)
        assert ps.pista_max_nivel == 2 and await niveles_registrados(db, ps) == [1, 2]

        fila = await db.get(Estudiante, est.id)
        fila.puntos_totales = 12
        await db.flush()
        primera = await serv.pista(est.id, s.id, ps.id, 3)
        otra = await serv.pista(est.id, s.id, ps.id, 3)
        assert (primera["puntos_gastados"], otra["puntos_gastados"]) == (5, 0)
        assert primera["texto"] == otra["texto"]
        await db.refresh(fila)
        assert fila.puntos_totales == 7 and await niveles_registrados(db, ps) == [1, 2, 3]
        # Aunque el profesor apague una pista a mitad del problema, la que ya vio se puede releer
        await ServicioHabilitacion(db).habilitar(al.id, prof.id, L01, pistas={"1": False})
        assert (await serv.pista(est.id, s.id, ps.id, 1))["puntos_gastados"] == 0
        assert [x["nivel"] for x in await serv.pistas_del_turno(ps)] == [1, 2, 3]


@pytest.mark.db
@pytest.mark.asyncio
async def test_retomar_conserva_las_pistas_y_un_fallo_no_las_quita():
    async with TestSessionLocal() as db:
        est, _, _, serv, s, ps = await empezar(db)
        assert await serv.pistas_del_turno(ps) == []
        uno = await serv.pista(est.id, s.id, ps.id, 1)
        # Un evento "pista" que mande la pantalla con la respuesta no cuenta como pista vista
        await serv.responder(est.id, s.id, ps.id, respuesta_mal(ps), 1000,
                             eventos=[{"tipo": "pista", "valor": {"nivel": 3}}])
        dos = await serv.pista(est.id, s.id, ps.id, 2)      # también sirve después de fallar
        await db.commit()
    async with TestSessionLocal() as db:
        serv = ServicioPractica(db, SIN_DIAGNOSTICO)
        s2 = await serv.iniciar_sesion(est.id)
        ps2 = await serv.siguiente(est.id, s2.id)
        assert (s2.id, ps2.id) == (s.id, ps.id)
        assert await serv.pistas_del_turno(ps2) == [{"nivel": x["nivel"], "texto": x["texto"]} for x in (uno, dos)]


@pytest.mark.db
@pytest.mark.asyncio
async def test_con_la_pista_3_no_es_acierto_y_con_la_2_si():
    async with TestSessionLocal() as db:
        est, _, _, serv, s, ps = await empezar(db)
        for tope, acierto in ((2, True), (3, False)):
            ps = await serv.siguiente(est.id, s.id)
            for n in range(1, tope + 1):
                await serv.pista(est.id, s.id, ps.id, n)
            await serv.responder(est.id, s.id, ps.id, respuesta_bien(ps), 1000)
            assert (ps.correcto, ps.acierto) == (True, acierto)
        with pytest.raises(Conflicto):              # terminado: ya no hay pistas, ni siquiera las vistas
            await serv.pista(est.id, s.id, ps.id, 1)


@pytest.mark.db
@pytest.mark.asyncio
async def test_dos_peticiones_a_la_vez_cobran_una_sola_pista():
    parametros = ParametrosNucleo(diagnostico_activo=False, costo_pista_nivel_3=5)
    async with TestSessionLocal() as db:
        est, _, _, serv, s, ps = await empezar(db, parametros=parametros, pistas={"1": False, "2": False, "3": True})
        (await db.get(Estudiante, est.id)).puntos_totales = 20
        await db.commit()

    async def pedir():
        async with TestSessionLocal() as db:
            r = await ServicioPractica(db, parametros).pista(est.id, s.id, ps.id, 3)
            await db.commit()
            return r["puntos_gastados"]

    assert sorted(await asyncio.gather(pedir(), pedir(), pedir())) == [0, 0, 5]
    async with TestSessionLocal() as db:
        assert (await db.get(Estudiante, est.id)).puntos_totales == 15
        assert await db.scalar(select(func.count()).select_from(NucleoEvento)) == 1


@pytest.mark.db
@pytest.mark.asyncio
async def test_api_de_pistas():
    from app.services.curriculo_service import cargar_programa, leer_programa
    async with TestSessionLocal() as db:
        await cargar_programa(db, leer_programa())
        await db.commit()
    async with AsyncClient(app=app, base_url="http://test") as c:
        org = await _org(c)
        _, HP = await _profesor(c, org)
        est_id, HE = await _estudiante(c, org)
        al = (await _salon(c, HP))["anio_lectivo_id"]
        await c.post(f"/api/teachers/salones/{al}/estudiantes/{est_id}", headers=HP)
        r = await c.put(f"/api/nucleo/anios/{al}/lecciones/{L01}", headers=HP, json={"pistas": {"2": False}})
        assert r.status_code == 200, r.text
        # Al entrar le toca el diagnóstico: sin pistas, y la API las rechaza
        sid = (await c.post("/api/nucleo/sesiones", headers=HE)).json()["sesion_id"]
        ruta = f"/api/nucleo/sesiones/{sid}/siguiente"
        while (datos := (await c.get(ruta, headers=HE)).json())["diagnostico"]:
            base = f"/api/nucleo/sesiones/{sid}/problemas/{datos['problema_sesion_id']}"
            assert not any(datos["pistas_habilitadas"].values()) and datos["pistas_vistas"] == []
            assert (await c.post(f"{base}/pista", headers=HE, json={"nivel": 1})).status_code == 403
            async with TestSessionLocal() as db:
                bien = solucion(problema_desde_dict(
                    (await db.get(NucleoProblemaSesion, datos["problema_sesion_id"])).problema))
            r = await c.post(f"{base}/respuesta", headers=HE, json={"respuestas": bien, "tiempo_ms": 10})
            if r.json()["sesion_completada"]:
                sid = (await c.post("/api/nucleo/sesiones", headers=HE)).json()["sesion_id"]
                ruta = f"/api/nucleo/sesiones/{sid}/siguiente"
        assert datos["pistas_habilitadas"] == {"1": True, "2": False, "3": True}
        assert datos["pistas_vistas"] == [] and datos["costo_pista_3"] == 0
        base = f"/api/nucleo/sesiones/{sid}/problemas/{datos['problema_sesion_id']}"
        r = await c.post(f"{base}/pista", headers=HE, json={"nivel": 3})
        assert r.status_code == 409 and "pista 1" in str(r.json())
        uno = (await c.post(f"{base}/pista", headers=HE, json={"nivel": 1})).json()
        tres = (await c.post(f"{base}/pista", headers=HE, json={"nivel": 3})).json()
        # Al recargar siguen ahí, con el mismo texto
        otra_vez = (await c.get(ruta, headers=HE)).json()
        assert otra_vez["problema_sesion_id"] == datos["problema_sesion_id"]
        assert otra_vez["pistas_vistas"] == [{"nivel": x["nivel"], "texto": x["texto"]} for x in (uno, tres)]


# ─── Textos de las 39 lecciones ──────────────────────────────────────────────

# Palabras que nombran un dibujo, y las presentaciones donde está en pantalla
DIBUJOS = {
    r"barras?": ("bloques", "conteo"), r"cubos?": ("bloques",), r"placas?": ("bloques",),
    r"sueltas": ("bloques", "conteo"), "semirrecta": ("semirrecta",), r"flechas?": ("semirrecta",),
    r"marcas?": ("semirrecta",), "punto grande": ("semirrecta",), "cintas?": ("cinta",),
    r"pedazos?": ("cinta", "tira"), "arreglo": ("arreglo",), "color": ("arreglo",),
    r"columnas?": ("columnas", "arreglo"), "objeto": ("conteo",), "recuadro": ("conteo",), "dibujo": (),
}
# No nombran un dibujo: "sin decenas sueltas" es valor posicional, y la placa que se imagina lo dice
NO_ES_DIBUJO = re.compile(r"(unidades|decenas) sueltas|Imagina una placa cuadrada")
# Números que son parte de una cuenta por hacer, no una respuesta: "61, 62, 63", "de 10 en 10", "6 + 8", "vale 10"
CUENTAS = re.compile(r"\d+(, \d+)+|de \d+ en \d+|\d+( [+−×] \d+)+|vale \d+|suma \d+ en|"
                     # La estrategia de completar 10 y las decenas que quedan: coinciden con números chicos
                     r"[Pp]ide (otra vez )?(primero )?\d+|quedan en \d+|las decenas en 9")


def problemas(leccion_id, n):
    gen = obtener_generador(leccion_id)
    for k in range(n):
        yield gen.crear(random.Random(k), ModosProblema(
            mostrar_signo=not (gen.admite_signo_oculto and k % 4 == 0), mostrar_iconos=bool(k % 2)))


def _visibles(p) -> set[str]:
    if not isinstance(p, ProblemaExpresion):
        return set()
    # Los números de la cinta y los del enunciado también están en pantalla
    dibujados = [*(p.presentacion or {}).get("partes", ())] if (p.presentacion or {}).get("tipo") == "cinta" else []
    return ({str(x) for x in dibujados if x is not None} | {str(s.valor) for s in p.segmentos if isinstance(s, Numero)}
            | {n for s in p.segmentos if isinstance(s, Texto) for n in re.findall(r"\d+", s.texto)})


def _respuestas(p) -> set[str]:
    salida: set[str] = set()
    for h in getattr(p, "huecos", {}).values():
        if isinstance(h, HuecoNumero):
            salida.add(str(h.correcta))
        elif isinstance(h, HuecoCantidad):
            salida |= {str(x) for x in h.correcta}
    return salida


# Coincidencias entre la respuesta y un número que la estrategia necesita. No se quitan porque la pista no
# las da como respuesta: lo que se le pregunta al niño es otra cosa.
def _coincidencia(p, respuesta: str, texto_: str) -> bool:
    forma, a = p.datos.get("forma"), respuesta
    return (
        # 9 + 2 = 10 + 1: al 9 le falta 1 y del 2 también queda 1 (8 + 4: 2 y 2)
        (forma == "pasos" and a == str(10 - max(p.datos["numeros"])) == str(p.datos["paso"]))
        # Decir hasta dónde contar: 26 − 23 = 3, "de 10 en 10 llegas a 23"
        or (forma == "faltante" and f"llegas a {a}" in texto_)
        # "Las decenas son los grupos de 10" (18 = 10 y 8), "cada una es 10"
        or (forma == "descomponer" and a == "10")
        # De 90 a 100: "100 son 10 decenas" (la respuesta es 10 unidades)
        or (forma == "formar_faltante" and a == "10" and "10 decenas" in texto_)
        # 100 = 10 decenas: contar "hasta llegar a 100", o 10 decenas = 100 con "una decena son 10"
        or (forma == "equivalencia" and "Una decena son 10 unidades" in texto_ and a != "10")
        # "El 0 también se escribe" (280 tiene 0 unidades): la regla vale para cualquier número
        or (forma == "centenas" and a == "0")
        or (forma == "anotar" and "saltos de" in texto_)
    )


@pytest.mark.parametrize("leccion_id", list(GENERADORES))
def test_textos_de_las_pistas(leccion_id):
    gen = obtener_generador(leccion_id)
    grado = 1 if leccion_id.startswith("g1") else 2
    for p in problemas(leccion_id, 800):
        textos = [gen.texto_pista(p, n) for n in (1, 2, 3)]
        assert all(t.strip() for t in textos) and len(set(textos)) == 3, textos
        # Un problema guardado da los mismos textos: al retomar no cambian
        assert textos == [gen.texto_pista(problema_desde_dict(problema_a_dict(p)), n) for n in (1, 2, 3)]
        dibujo = (getattr(p, "presentacion", None) or {}).get("tipo")
        for t in textos:
            limpio = NO_ES_DIBUJO.sub("", t)
            for palabra, donde in DIBUJOS.items():
                if re.search(rf"\b{palabra}\b", limpio, re.I) and dibujo not in donde:
                    assert "Imagina una placa" in textos[0], (t, dibujo)
            assert len(t) <= (100 if grado == 1 else 125), t
            assert not re.search(r"(?<![×+−=:] )\b1 (?!es\b|más\b)[a-záéíóúñ]+s\b", t), t      # "1 decenas"
            sin_cuentas = re.findall(r"\d+", CUENTAS.sub("", t))
            for r in _respuestas(p) - _visibles(p):
                assert r not in sin_cuentas or _coincidencia(p, r, t), (p.datos, r, t)


@pytest.mark.parametrize("leccion_id, datos, nivel, no_dice", [
    # Los pasos de la estrategia: el primer hueco ya no se dice
    ("g1-u05-l02", {"numeros": [9, 8], "operaciones": ["+"], "forma": "pasos", "paso": 7}, 3, "7"),
])
def test_un_paso_no_se_dice(leccion_id, datos, nivel, no_dice):
    gen = obtener_generador(leccion_id)
    p = next(p for p in problemas(leccion_id, 5000) if p.datos["forma"] == "pasos" and p.modos.mostrar_signo)
    p.datos = datos
    assert no_dice not in re.findall(r"\d+", gen.texto_pista(p, nivel))


def test_las_centenas_exactas_no_se_dictan():
    """200 con dos placas: antes la pista 3 decía "la cifra es 2… ahí se escribe 0"."""
    vistas = set()
    for leccion_id in ("g2-u01-l01", "g2-u01-l02"):
        gen = obtener_generador(leccion_id)
        for p in problemas(leccion_id, 3000):
            if p.datos["forma"] in ("bloques", "nombre", "componer_centenas") and p.datos["n"] % 100 == 0:
                vistas.add(p.datos["forma"])
                assert not re.search(r"\bcentenas es \d|se escribe 0", gen.texto_pista(p, 3))
    assert {"bloques", "nombre"} <= vistas


@pytest.mark.parametrize("leccion_id", list(GENERADORES))
def test_las_opciones_que_no_aplican_no_cambian_la_practica(leccion_id):
    """Lo que el panel del profesor ofrece es lo que de verdad cambia los problemas."""
    gen = obtener_generador(leccion_id)
    aplica = opciones_que_aplican(leccion_id)
    for campo, clave in (("signo", "aplica_signo"), ("iconos", "aplica_iconos")):
        modos = [resolver_modos(ConfigModosLeccion(**{campo: m}), grado_estudiante=1, banco_forzado=False,
                                admite_signo_oculto=gen.admite_signo_oculto, admite_iconos=gen.admite_iconos,
                                banco_en_grados_intermedios=True, parametros=ParametrosNucleo(),
                                rng=random.Random(1)) for m in (Modo.SIEMPRE, Modo.NUNCA)]
        distintos = any(len({json.dumps({**problema_a_dict(gen.crear(random.Random(k), m)), "modos": None})
                             for m in modos}) == 2 for k in range(60))
        assert distintos == aplica[clave], (campo, aplica)


def test_sumar_o_quitar_0_y_distancias_largas():
    gen = obtener_generador("g1-u07-l02")
    p = next(p for p in problemas("g1-u07-l02", 5000) if p.datos["forma"] == "faltante")
    p.datos["numeros"], p.datos["operaciones"] = [88, 48], ["−"]
    assert "10 en 10 desde 40" in gen.texto_pista(p, 2)              # antes: contar 48 números de uno en uno
    assert len(gen.texto_pista(p, 3)) < 90
    p.datos.update(forma="calculo", numeros=[5, 0], operaciones=["+"])
    assert "viene después" not in gen.texto_pista(p, 3)             # 5 + 0 no es el que sigue al 5


# ─── Signo oculto con sumas ──────────────────────────────────────────────────

def seguidos(leccion_id, n=1200, semilla=5, ocultos=1.0):
    gen, rng, ps = obtener_generador(leccion_id), random.Random(semilla), []
    for _ in range(n):
        modos = ModosProblema(mostrar_signo=rng.random() >= ocultos, mostrar_iconos=True)
        ps.append(gen.crear(rng, modos, Recientes(tuple(p.datos for p in ps[-10:]), 10)))
    return ps


@pytest.mark.parametrize("leccion_id, minimo, maximo", [(U5L2, 0.3, 0.42), (U7L1, 0.2, 0.3), (U7L2, 0.28, 0.4)])
def test_cerca_de_un_tercio_son_sumas(leccion_id, minimo, maximo):
    """Sin historial, un tercio. En 7 L1 hay 7 tablas y 10 puestos: como mucho caben 3 sumas de cada 10."""
    gen = obtener_generador(leccion_id)
    sueltos = Counter(gen.crear(random.Random(k), OCULTO).datos["forma"] for k in range(3000))
    assert sueltos[fm.SIGNO_SUMA] / 3000 == pytest.approx(1 / 3, abs=0.03)
    formas = Counter(p.datos["forma"] for p in seguidos(leccion_id, 3000))
    assert set(formas) == {fm.SIGNO, fm.SIGNO_SUMA}
    assert minimo <= formas[fm.SIGNO_SUMA] / 3000 <= maximo


@pytest.mark.parametrize("ocultos", [1.0, 0.5])
@pytest.mark.parametrize("leccion_id", CON_SIGNO)
def test_con_sumas_siguen_saliendo_todas_las_tablas(leccion_id, ocultos):
    """La garantía de la fase 8c, también con el signo siempre oculto o al azar. La suma no es de ninguna tabla."""
    gen = obtener_generador(leccion_id)
    for semilla in (1, 2, 3):
        ps = seguidos(leccion_id, semilla=semilla, ocultos=ocultos)
        assert all(gen.estrato(p.datos) is None for p in ps if p.datos["forma"] == fm.SIGNO_SUMA)
        vistos, tablas = [gen.estrato(p.datos) for p in ps], {e for e in gen.ESTRATOS if e is not None}
        assert all(tablas <= set(vistos[i:i + 10]) for i in range(len(vistos) - 9))


@pytest.mark.parametrize("leccion_id", CON_SIGNO)
def test_solo_una_operacion_da_el_resultado_y_nada_delata_el_signo(leccion_id):
    gen, numeros = obtener_generador(leccion_id), {fm.SIGNO: set(), fm.SIGNO_SUMA: set()}
    for p in seguidos(leccion_id, 2500):
        fijos = [int(s.valor) for s in p.segmentos if isinstance(s, Numero)]
        a, b, r = fijos
        correcta = p.huecos["operador"].correcta
        assert [op for op, x in (("suma", a + b), ("resta", a - b), ("por", a * b)) if x == r] == [correcta]
        assert correcta != "resta"
        assert [o.id for o in p.huecos["operador"].opciones] == ["suma", "resta", "por"]
        assert p.iconos is None and p.presentacion is None and gen.en_rango(p)
        assert p.enunciado["cantidades"] == [a, b]
        assert p.enunciado["situacion"] == ("unir" if correcta == "suma" else "grupos_iguales")
        numeros[p.datos["forma"]].add((a, b))
    # Los números de las sumas también salen en multiplicaciones: verlos no dice qué signo es
    assert numeros[fm.SIGNO_SUMA] <= numeros[fm.SIGNO]
    assert max(a + b for a, b in numeros[fm.SIGNO_SUMA]) <= 20


def test_las_sumas_ya_se_dominan_segun_los_prerrequisitos():
    """Hasta 10 (1.º U3 L1) y con un 10 (1.º U5 L1) en todas; pasando de 10, solo donde los prerrequisitos
    traen "completar a 10" (1.º U5 L2)."""
    grafo = _grafo_real()
    for leccion_id in CON_SIGNO:
        previas, gen = _ancestros(grafo, leccion_id), obtener_generador(leccion_id)
        assert {"g1-u03-l01", "g1-u05-l01"} <= previas
        assert gen.SUMAS_LLEVANDO == ("g1-u05-l02" in previas), leccion_id
        sumas = [p.datos["numeros"] for p in seguidos(leccion_id, 1500) if p.datos["forma"] == fm.SIGNO_SUMA]
        assert any(a + b > 10 and 10 not in (a, b) for a, b in sumas) == gen.SUMAS_LLEVANDO
        assert len({tuple(x) for x in sumas}) >= 20                 # variadas


def test_suma_oculta_errores_pistas_y_solucion():
    p = armar_num(U7L2, fm.signo_suma(6, 7))
    gen = obtener_generador(U7L2)
    assert texto(p) == "6 _ 7 = 13" and solucion(p) == {"operador": "suma"}
    assert gen.corregir(p, {"operador": "suma"}).correcto
    assert error(U7L2, p, "operador", "por") == MUL + "multiplico_en_vez_de_sumar"
    assert error(U7L2, p, "operador", "resta") == MUL + "resto_en_vez_de_sumar"
    por = armar_num(U7L2, fm.signo(6, 7, tabla=6))
    pistas, pistas_por = ([gen.texto_pista(x, n) for n in (1, 2, 3)] for x in (p, por))
    assert pistas[0] == pistas_por[0].replace("42", "13")            # la primera no delata cuál es
    assert pistas[1:] == ["Prueba multiplicando: 6 × 7 = 42.", "Prueba juntando 6 y 7. ¿Cuántos son?"]
    assert "13" not in pistas[1] + pistas[2]
    for a, b in ((2, 2), (5, 0), (0, 5)):
        with pytest.raises(ValueError):
            fm.signo_suma(a, b)


@pytest.mark.parametrize("leccion_id", CON_SIGNO)
def test_los_problemas_guardados_antes_se_siguen_corrigiendo(leccion_id):
    gen = obtener_generador(leccion_id)
    assert gen.version == 2
    viejo = problema_a_dict(armar_num(leccion_id, fm.signo(6, 7, tabla=6)))
    viejo["generador_version"] = 1
    p = problema_desde_dict(viejo)
    assert gen.corregir(p, {"operador": "por"}).correcto
    assert gen.corregir(p, {"operador": "suma"}).huecos["operador"].error == MUL + "sumo_en_vez_de_multiplicar"
    assert gen.texto_pista(p, 3)


@pytest.mark.db
@pytest.mark.asyncio
@pytest.mark.parametrize("signo", [Modo.NUNCA, Modo.AZAR])
async def test_no_se_domina_con_el_signo_oculto_sin_ver_todas_las_tablas(signo):
    """Con el servicio real y varios estudiantes: al dominar, los 10 problemas que cuentan traen las 7 tablas."""
    con_sumas = 0
    async with TestSessionLocal() as db:
        for semilla in range(4):
            est, prof, al = await preparar(db, grado=2, habilitar=())
            await ServicioHabilitacion(db).habilitar(al.id, prof.id, U7L1, signo=signo.value)
            reloj = Reloj()
            serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(semilla), reloj=reloj)
            hechos: list[dict] = []
            dominada = False
            for _ in range(4):
                sesion = await serv.iniciar_sesion(est.id)
                while not dominada and (ps := await serv.siguiente(est.id, sesion.id)) is not None:
                    hechos.append(ps.problema["datos"])
                    reloj.avanzar(minutes=1)
                    r = await serv.responder(est.id, sesion.id, ps.id, respuesta_bien(ps), 1000)
                    dominada = r["evento_dominio"] == "dominada"
                if dominada:
                    break
                reloj.avanzar(days=1)
            assert dominada and len(hechos) >= 10
            assert {0, 1, 6, 7, 8, 9, 10} <= {d["tabla"] for d in hechos[-10:]}
            con_sumas += sum(d["forma"] == fm.SIGNO_SUMA for d in hechos)
    assert con_sumas >= 3
