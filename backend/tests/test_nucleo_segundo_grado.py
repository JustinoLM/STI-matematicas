"""
Fases 8a y 8b con la base: saldo de puntos en el núcleo (pregunta 16), llevadas y préstamos en los
eventos, y un salón de 2.º de punta a punta (diagnóstico inicial, catálogo del profesor, plan por
trimestre, mapa y práctica).
"""

import random
from datetime import datetime

import pytest
from sqlalchemy import select

from app.models.gamification import (
    CategoriaDesbloqueable,
    Desbloqueable,
    TipoTransaccion,
    TransaccionPuntos,
)
from app.models.nucleo import SESION_DIAGNOSTICO, NucleoEvento
from app.models.school import Trimestre
from app.models.user import Estudiante
from app.nucleo import diagnostico as alg
from app.nucleo.parametros import ParametrosNucleo, parametros_desde_config
from app.nucleo.registro import GENERADORES
from app.nucleo.reparto import Grafo
from app.nucleo.servicios.habilitacion import ServicioHabilitacion
from app.nucleo.servicios.motivacion import ServicioMotivacion
from app.nucleo.servicios.plan import ServicioPlan
from app.nucleo.servicios.practica import ServicioPractica
from app.repositories.gamification_repository import GamificationRepository
from app.services.curriculo_service import leer_programa
from tests.conftest import TestSessionLocal
from tests.test_nucleo_diagnostico import recorrer, sabidas
from tests.test_nucleo_motivacion import practicar
from tests.test_nucleo_practica import Reloj, preparar, respuesta_bien, respuesta_mal

SIN_DIAGNOSTICO = ParametrosNucleo(diagnostico_activo=False)
NUEVAS_8B = ["g2-u01-l03", "g2-u04-l01", "g2-u04-l02", "g2-u04-l03", "g2-u04-l04", "g2-u06-l02", "g2-u09-l02"]
NUEVAS_8C = ["g2-u05-l01", "g2-u05-l02", "g2-u07-l01", "g2-u07-l02"]
NUEVAS = sorted(["g2-u01-l01", "g2-u01-l02", "g2-u01-l04", "g2-u01-l05", "g2-u02-l01", "g2-u02-l02", "g2-u02-l03",
                 *NUEVAS_8B, *NUEVAS_8C])


async def saldo(db, est_id) -> int:
    return await GamificationRepository(db).get_saldo_puntos(est_id)


async def transacciones(db, est_id) -> list[TransaccionPuntos]:
    return list((await db.execute(select(TransaccionPuntos).where(TransaccionPuntos.estudiante_id == est_id)
                                  .order_by(TransaccionPuntos.id))).scalars())


# ─── Saldo ───────────────────────────────────────────────────────────────────

def test_el_saldo_es_un_parametro():
    p = parametros_desde_config({"nucleo.saldo_practica": "0", "nucleo.saldo_acierto": "5"})
    assert (p.saldo_practica, p.saldo_acierto, p.xp_practica, p.xp_acierto) == (0, 5, 1, 2)
    with pytest.raises(ValueError):
        ParametrosNucleo(saldo_acierto=-1)


@pytest.mark.db
@pytest.mark.asyncio
async def test_la_practica_da_saldo_sin_el_bono_por_dominar():
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, habilitar=("g1-u03-l01",))
        reloj = Reloj()
        serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(1), reloj=reloj)
        fallado = (await practicar(serv, est.id, reloj, 1, bien=False))[0]
        assert (fallado["experiencia_ganada"], fallado["saldo_ganado"]) == (1, 1)
        await practicar(serv, est.id, reloj, 9)
        reloj.avanzar(days=1)
        ultimo = (await practicar(serv, est.id, reloj, 1))[0]
        assert ultimo["evento_dominio"] == "dominada"
        assert (ultimo["experiencia_ganada"], ultimo["saldo_ganado"]) == (53, 3)      # el bono es solo para el nivel
        assert await saldo(db, est.id) == 1 + 10 * 3
        filas = await transacciones(db, est.id)
        assert [t.cantidad for t in filas] == [1] + [3] * 10
        assert filas[-1].saldo_resultante == 31
        assert all(t.tipo == TipoTransaccion.GANANCIA and t.sesion_id is None for t in filas)
        assert filas[0].concepto.startswith("Práctica: ")


@pytest.mark.db
@pytest.mark.asyncio
async def test_un_intento_fallido_no_da_saldo_y_el_segundo_da_uno():
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, habilitar=("g1-u03-l01",))
        serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(1), reloj=Reloj())
        sesion = await serv.iniciar_sesion(est.id)
        ps = await serv.siguiente(est.id, sesion.id)
        r = await serv.responder(est.id, sesion.id, ps.id, respuesta_mal(ps), 1000)
        assert r["saldo_ganado"] == 0 and await saldo(db, est.id) == 0
        r = await serv.responder(est.id, sesion.id, ps.id, respuesta_bien(ps), 1000)
        assert r["saldo_ganado"] == 1 and await saldo(db, est.id) == 1


@pytest.mark.db
@pytest.mark.asyncio
async def test_comprar_baja_el_saldo_pero_no_la_experiencia_ni_el_nivel():
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, habilitar=("g1-u03-l01",))
        reloj = Reloj()
        serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(1), reloj=reloj)
        await practicar(serv, est.id, reloj, 20)
        antes = await ServicioMotivacion(db, SIN_DIAGNOSTICO).nivel(est.id)
        item = Desbloqueable(nombre="Fondo", categoria=CategoriaDesbloqueable.FONDO, precio_puntos=25,
                             nivel_minimo_requerido=1)
        db.add(item)
        await db.commit()
        assert await saldo(db, est.id) == 60
        assert await GamificationRepository(db).gastar_puntos(est.id, 25, "Compra: Fondo", item.id) == 35
        assert await ServicioMotivacion(db, SIN_DIAGNOSTICO).nivel(est.id) == antes
        with pytest.raises(ValueError):
            await GamificationRepository(db).gastar_puntos(est.id, 36, "Compra", item.id)
        # La práctica sigue sumando sobre el saldo que quedó
        await practicar(serv, est.id, reloj, 1)
        assert await saldo(db, est.id) == 38


@pytest.mark.db
@pytest.mark.asyncio
async def test_acreditar_no_descarta_cambios_sin_guardar():
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db)
        est.nombre_completo = "Cambio pendiente"
        await GamificationRepository(db).acreditar_puntos(est.id, 5, "Prueba")
        await db.commit()
        fila = (await db.execute(select(Estudiante).where(Estudiante.id == est.id)
                                 .execution_options(populate_existing=True))).scalar_one()
        assert (fila.nombre_completo, fila.puntos_totales) == ("Cambio pendiente", 5)


# ─── Diagnóstico de 2.º ──────────────────────────────────────────────────────

def _grafo_real() -> Grafo:
    lecciones = [x for x in leer_programa().lecciones if x.incluida and x.grado <= 2]
    return Grafo({x.id: tuple(x.prerrequisitos or ()) for x in lecciones}, {x.id: x.orden_programa for x in lecciones})


def _ancestros(grafo: Grafo, leccion_id: str) -> set[str]:
    pres = set(grafo.prerrequisitos.get(leccion_id, ()))
    return pres.union(*(_ancestros(grafo, k) for k in pres))


def test_diagnostico_recorre_las_lecciones_nuevas():
    grafo = _grafo_real()
    # Solo las de 2.º habilitadas: si las sabe todas, prueba las más avanzadas e infiere el resto
    estado, probadas = recorrer(lambda lec: True, lecciones=NUEVAS, grafo=grafo)
    assert sabidas(estado) == set(NUEVAS) and estado.motivo_fin == alg.FIN_COMPLETO
    # Se prueban solo las que ninguna otra habilitada permite inferir
    terminales = set(NUEVAS) - set().union(*(_ancestros(grafo, k) for k in NUEVAS))
    assert terminales <= set(probadas) and len(probadas) < len(NUEVAS) and probadas[0] == "g2-u09-l02"
    estado, probadas = recorrer(lambda lec: False, lecciones=NUEVAS, grafo=grafo)
    assert sabidas(estado) == set() and estado.motivo_fin == alg.FIN_COMPLETO
    # Sabe la numeración pero no suma llevando
    sabe = {"g2-u01-l01", "g2-u01-l02", "g2-u01-l03", "g2-u01-l04", "g2-u01-l05", "g2-u02-l02", "g2-u04-l04",
            "g2-u06-l02", "g2-u09-l02"}
    # Con tantas ramas (y la multiplicación, fase 8c) llega al tope de 16 problemas: lo que queda sin decidir
    # se practica como nuevo, y nunca da por sabida una que no sabe
    estado, _ = recorrer(lambda lec: lec in sabe, lecciones=NUEVAS, grafo=grafo)
    assert estado.motivo_fin == alg.FIN_TOPE_PROBLEMAS
    assert sabidas(estado) == sabe - {"g2-u01-l03", "g2-u01-l04", "g2-u01-l05", "g2-u02-l02"}
    assert len(estado.sin_decidir) <= 7


def test_diagnostico_de_2_con_repaso_de_1_llega_al_tope():
    """Con 2.º completo (fase 8c) y además todo 1.º, ni quien lo sabe todo cabe en 16 problemas: quedan sin
    decidir solo ramas de 1.º que nada de 2.º permite inferir. Con las 18 de 2.º, sí cabe."""
    grafo = _grafo_real()
    todas = sorted(k for k in GENERADORES)
    estado, probadas = recorrer(lambda lec: True, lecciones=todas, grafo=grafo)
    assert estado.motivo_fin == alg.FIN_TOPE_PROBLEMAS and probadas[0] == "g2-u09-l02"
    assert set(NUEVAS) <= sabidas(estado)
    assert estado.sin_decidir and all(k.startswith("g1") for k in estado.sin_decidir)
    estado, _ = recorrer(lambda lec: True, lecciones=NUEVAS, grafo=grafo)
    assert estado.motivo_fin == alg.FIN_COMPLETO and estado.problemas == 14


def test_segundo_grado_esta_completo():
    """Las 18 lecciones incluidas de 2.º tienen generador (fase 8c)."""
    assert NUEVAS == sorted(x.id for x in leer_programa().lecciones if x.incluida and x.grado == 2)
    assert set(NUEVAS) <= set(GENERADORES) and len(NUEVAS) == 18


@pytest.mark.db
@pytest.mark.asyncio
async def test_salon_de_segundo_de_punta_a_punta():
    async with TestSessionLocal() as db:
        est, prof, al = await preparar(db, grado=2, habilitar=NUEVAS)
        catalogo = {x["id"]: x for x in await ServicioHabilitacion(db).catalogo(al.id, prof.id)}
        con_generador = {k for k, x in catalogo.items() if k.startswith("g2") and x["tiene_generador"]}
        assert con_generador == set(NUEVAS) and all(catalogo[k]["habilitada"] for k in NUEVAS)

        reloj = Reloj()
        serv = ServicioPractica(db, ParametrosNucleo(), rng=random.Random(4), reloj=reloj)
        sesion = await serv.iniciar_sesion(est.id)
        assert sesion.tipo == SESION_DIAGNOSTICO
        vistas = set()
        while (ps := await serv.siguiente(est.id, sesion.id)) is not None:
            vistas.add(ps.leccion_id)
            sabe = ps.leccion_id.startswith("g2-u01")
            r = await serv.responder(est.id, sesion.id, ps.id, respuesta_bien(ps) if sabe else respuesta_mal(ps), 1000)
            assert r["experiencia_ganada"] == 0 and "saldo_ganado" not in r
        assert vistas <= set(NUEVAS) and any(k.startswith("g2-u07") for k in vistas)
        assert await saldo(db, est.id) == 0 and await transacciones(db, est.id) == []      # el diagnóstico no da saldo

        # Después practica con problemas de 2.º, siempre con banco
        respuestas = await practicar(serv, est.id, reloj, 20)
        assert await saldo(db, est.id) == sum(r["saldo_ganado"] for r in respuestas) == 60


@pytest.mark.db
@pytest.mark.asyncio
async def test_plan_por_trimestre_con_lecciones_de_segundo():
    async with TestSessionLocal() as db:
        est, prof, al = await preparar(db, grado=2, habilitar=())
        await db.refresh(al, ["salon"])
        for n, (ini, fin) in enumerate([((3, 2), (5, 29)), ((6, 8), (9, 4)), ((9, 14), (12, 16))], start=1):
            db.add(Trimestre(organizacion_id=al.salon.organizacion_id, anio=al.anio, numero=n,
                             fecha_inicio=datetime(al.anio, *ini).date(), fecha_fin=datetime(al.anio, *fin).date()))
        await db.flush()
        reloj = Reloj(datetime(al.anio, 4, 1, 15))
        plan = {k: [1] if k.startswith("g2-u01") else [2] for k in NUEVAS}
        resumen = await ServicioPlan(db, SIN_DIAGNOSTICO, reloj=reloj).guardar(al.id, prof.id, plan)
        assert resumen["vigente"] == 1 and set(resumen["plan"]) == set(NUEVAS)

        async def habilitadas():
            return {x["id"] for x in await ServicioHabilitacion(db).catalogo(al.id, prof.id) if x["habilitada"]}
        assert await habilitadas() == {k for k in NUEVAS if k.startswith("g2-u01")}
        reloj.ahora = datetime(al.anio, 7, 1, 15)
        await ServicioPlan(db, SIN_DIAGNOSTICO, reloj=reloj).aplicar(al.id)
        assert await habilitadas() == {k for k in NUEVAS if not k.startswith("g2-u01")}


@pytest.mark.db
@pytest.mark.asyncio
async def test_las_llevadas_quedan_en_los_eventos():
    async with TestSessionLocal() as db:
        est, _, _ = await preparar(db, grado=2, habilitar=("g2-u02-l01",))
        serv = ServicioPractica(db, SIN_DIAGNOSTICO, rng=random.Random(2), reloj=Reloj())
        sesion = await serv.iniciar_sesion(est.id)
        ps = await serv.siguiente(est.id, sesion.id)
        eventos = [{"tipo": "llevada", "valor": {"columna": "D", "valor": 1}, "ms": 900},
                   {"tipo": "llevada", "valor": {"columna": "D", "valor": None}, "ms": 1500}]
        r = await serv.responder(est.id, sesion.id, ps.id, respuesta_bien(ps), 2000, eventos=eventos)
        assert r["correcto"]                      # no se califican
        filas = (await db.execute(select(NucleoEvento).where(NucleoEvento.tipo == "llevada")
                                  .order_by(NucleoEvento.ms))).scalars().all()
        assert [f.valor for f in filas] == [{"columna": "D", "valor": 1}, {"columna": "D", "valor": None}]
