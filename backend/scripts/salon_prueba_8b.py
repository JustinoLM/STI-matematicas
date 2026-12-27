"""
Salones de prueba de la fase 8b, con PROF001 como profesor (año lectivo 2026).

Crea, en la organización de PROF001:
- "Prueba 8B" (2.º), con las 7 lecciones nuevas (g2-u01-l03, g2-u04-l01 a l04, g2-u06-l02 y g2-u09-l02)
  y g2-u01-l05, que ahora trae sumas y restas en la semirrecta:
  - PRUEBA8B01, que todavía no ha entrado: al entrar hace el diagnóstico inicial;
  - PRUEBA8B02, con el diagnóstico cerrado, g2-u04-l01 y l02 "por confirmar" (así le tocan todas las
    demás, también la resta con dos préstamos) y una sesión de 10 problemas ya hecha (8 bien al primer
    intento): entra directo a practicar.
- "Prueba 8B 4.º" (4.º), solo con las longitudes: PRUEBA8B03 las repasa con teclado, no con banco.
Contraseña de los tres: "prueba123".

Se borra entero con --borrar (por los códigos PRUEBA8B y esos dos salones). No toca ningún otro salón.

Uso:
    cd backend
    poetry run python scripts/salon_prueba_8b.py --crear
    poetry run python scripts/salon_prueba_8b.py --borrar
"""

import argparse
import asyncio
import random
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from salon_demo_seguimiento import borrar_dependencias  # noqa: E402
from sqlalchemy import and_, select, text  # noqa: E402

from app.core.database import AsyncSessionLocal  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402
from app.core.tiempo import ahora_utc  # noqa: E402
from app.models.nucleo import (  # noqa: E402
    DIAGNOSTICO_AUTOMATICO,
    DIAGNOSTICO_TERMINADO,
    DOMINIO_PROVISIONAL,
    NucleoDiagnostico,
    NucleoDominio,
)
from app.models.school import (  # noqa: E402
    ANIO_ACTIVO,
    MATRICULA_ACTIVA,
    AnioLectivo,
    Matricula,
    Salon,
)
from app.models.user import Estudiante, Profesor  # noqa: E402
from app.nucleo.problema import (  # noqa: E402
    HuecoCantidad,
    ProblemaOrdenar,
    problema_desde_dict,
    solucion,
)
from app.nucleo.servicios.habilitacion import ServicioHabilitacion  # noqa: E402
from app.nucleo.servicios.practica import ServicioPractica  # noqa: E402

PREFIJO = "PRUEBA8B"
SALON = "Prueba 8B"
SALON_4 = "Prueba 8B 4.º"
ANIO = 2026
CONTRASENA = "prueba123"
LONGITUDES = "g2-u06-l02"
LECCIONES = ["g2-u01-l03", "g2-u01-l05", "g2-u04-l01", "g2-u04-l02", "g2-u04-l03", "g2-u04-l04", LONGITUDES,
             "g2-u09-l02"]
# (nombre del salón, grado, lecciones, estudiantes)
SALONES = [(SALON, 2, LECCIONES, ["Prueba Diagnóstico", "Prueba Práctica"]),
           (SALON_4, 4, [LONGITUDES], ["Prueba Teclado"])]
POR_CONFIRMAR = ["g2-u04-l01", "g2-u04-l02"]
FALLADOS = {3, 7}           # problemas de la sesión que falla en el primer intento


def respuesta_incorrecta(problema) -> dict:
    """Una respuesta equivocada, sacada de las opciones del problema."""
    bien = solucion(problema)
    if isinstance(problema, ProblemaOrdenar):
        return {k: list(reversed(v)) for k, v in bien.items()}
    hid, h = next(iter(problema.huecos.items()))
    if isinstance(h, HuecoCantidad):
        mal = next(o.valor for o in h.banco if o.valor != h.correcta)
        return {**bien, hid: [str(x) for x in mal]}
    opciones = [str(o.valor) for o in h.banco] if getattr(h, "banco", None) else [o.id for o in h.opciones]
    return {**bien, hid: next(o for o in opciones if o != bien[hid])}


async def una_sesion(db, estudiante_id: int) -> int:
    """Resuelve una sesión con el servicio real, para que dominio, experiencia y saldo queden como en
    el uso normal. Devuelve el saldo ganado."""
    momento = [ahora_utc() - timedelta(days=1)]
    serv = ServicioPractica(db, rng=random.Random(8), reloj=lambda: momento[0])
    sesion = await serv.iniciar_sesion(estudiante_id)
    saldo = i = 0
    while (ps := await serv.siguiente(estudiante_id, sesion.id)) is not None:
        momento[0] += timedelta(seconds=40)
        problema = problema_desde_dict(ps.problema)
        if i in FALLADOS:
            await serv.responder(estudiante_id, sesion.id, ps.id, respuesta_incorrecta(problema), 15_000)
        r = await serv.responder(estudiante_id, sesion.id, ps.id, solucion(problema), 20_000)
        saldo += r["saldo_ganado"]
        i += 1
    return saldo


async def crear() -> int:
    async with AsyncSessionLocal() as db:
        prof = (await db.execute(select(Profesor).where(Profesor.codigo_profesor == "PROF001"))).scalar_one_or_none()
        if prof is None or prof.organizacion_id is None:
            print("No existe PROF001 con organización.", file=sys.stderr)
            return 1
        hay_salon = (await db.execute(select(Salon.id).where(and_(
            Salon.organizacion_id == prof.organizacion_id, Salon.nombre.in_([SALON, SALON_4]))))).first()
        hay_ests = (await db.execute(select(Estudiante.id).where(
            Estudiante.codigo_estudiante.like(f"{PREFIJO}%")))).first()
        if hay_salon or hay_ests:
            print(f"Ya existe «{SALON}» o hay estudiantes {PREFIJO}*: bórralos antes con --borrar.", file=sys.stderr)
            return 1

        hab = ServicioHabilitacion(db)
        ests: list[Estudiante] = []
        anios: list[AnioLectivo] = []
        for nombre, grado, lecciones, nombres in SALONES:
            salon = Salon(organizacion_id=prof.organizacion_id, nombre=nombre, grado=grado)
            db.add(salon)
            await db.flush()
            anio = AnioLectivo(salon_id=salon.id, anio=ANIO, profesor_id=prof.id, estado=ANIO_ACTIVO)
            db.add(anio)
            await db.flush()
            anios.append(anio)
            for lec in lecciones:
                await hab.habilitar(anio.id, prof.id, lec)
            for nombre_est in nombres:
                est = Estudiante(codigo_estudiante=f"{PREFIJO}{len(ests) + 1:02d}", tipo_usuario="estudiante",
                                 password_hash=get_password_hash(CONTRASENA), nombre_completo=nombre_est,
                                 organizacion_id=prof.organizacion_id)
                db.add(est)
                await db.flush()
                db.add(Matricula(anio_lectivo_id=anio.id, estudiante_id=est.id, estado=MATRICULA_ACTIVA))
                ests.append(est)
        ahora = ahora_utc() - timedelta(days=2)
        for est, anio in ((ests[1], anios[0]), (ests[2], anios[1])):
            db.add(NucleoDiagnostico(estudiante_id=est.id, anio_lectivo_id=anio.id, estado=DIAGNOSTICO_TERMINADO,
                                     origen=DIAGNOSTICO_AUTOMATICO, resultado=[], motivo_fin="completo", problemas=0,
                                     fecha_creacion=ahora, fecha_inicio=ahora, fecha_fin=ahora))
        for lec in POR_CONFIRMAR:
            db.add(NucleoDominio(estudiante_id=ests[1].id, leccion_id=lec, estado=DOMINIO_PROVISIONAL, fecha_inicio=ahora))
        await db.flush()
        saldo = await una_sesion(db, ests[1].id)
        await db.commit()
        print(f"Creados «{SALON}» (2.º, año lectivo {anios[0].id}) con {PREFIJO}01 (diagnóstico pendiente) y "
              f"{PREFIJO}02 (practicando, saldo {saldo}), y «{SALON_4}» (año lectivo {anios[1].id}) con {PREFIJO}03 "
              f"(teclado). Contraseña: {CONTRASENA}.")
        return 0


async def borrar() -> int:
    async with AsyncSessionLocal() as db:
        ests = list((await db.execute(
            select(Estudiante.id).where(Estudiante.codigo_estudiante.op("~")(f"^{PREFIJO}[0-9]{{2}}$"))
        )).scalars())
        salones = list((await db.execute(
            select(Salon.id).join(Profesor, Profesor.organizacion_id == Salon.organizacion_id)
            .where(and_(Profesor.codigo_profesor == "PROF001", Salon.nombre.in_([SALON, SALON_4])))
        )).scalars())
        if not ests and not salones:
            print("No hay nada que borrar.")
            return 0
        anios = list((await db.execute(select(AnioLectivo.id).where(AnioLectivo.salon_id.in_(salones)))).scalars())
        ajenas = (await db.execute(select(Matricula.id).where(and_(
            Matricula.anio_lectivo_id.in_(anios), Matricula.estudiante_id.not_in(ests))))).first()
        if ajenas:
            print(f"En los salones de «{SALON}» hay estudiantes que no creó este script: sácalos antes de borrar.", file=sys.stderr)
            return 1
        p = {"e": ests or [0], "a": anios or [0]}
        if not await borrar_dependencias(db, p):
            await db.rollback()
            return 1
        await db.execute(text("DELETE FROM anio_lectivo WHERE id = ANY(:a)"), p)
        await db.execute(text("DELETE FROM salon WHERE id = ANY(:s)"), {"s": salones or [0]})
        await db.execute(text("DELETE FROM estudiante WHERE id = ANY(:e)"), p)
        await db.execute(text("DELETE FROM usuario WHERE id = ANY(:e)"), p)
        await db.commit()
        print(f"Borrados {len(ests)} estudiantes {PREFIJO}*, {len(salones)} salones y {len(anios)} años lectivos de prueba.")
        return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Salones de prueba de la fase 8b.")
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--crear", action="store_true")
    grupo.add_argument("--borrar", action="store_true")
    args = parser.parse_args()
    return asyncio.run(crear() if args.crear else borrar())


if __name__ == "__main__":
    sys.exit(main())
