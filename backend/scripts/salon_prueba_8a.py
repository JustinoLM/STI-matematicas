"""
Salón de prueba de 2.º grado (fase 8a): "Prueba 8A" (2026), con PROF001 como profesor.

Crea, en la organización de PROF001:
- el salón "Prueba 8A" (2.º) con las 7 lecciones nuevas habilitadas (g2-u01-l01, l02, l04, l05 y
  g2-u02-l01 a l03) y las dos de 1.º que ahora también van en columnas (g1-u07-l01 y l02);
- PRUEBA8A01, que todavía no ha entrado: al entrar hace el diagnóstico inicial;
- PRUEBA8A02, con el diagnóstico cerrado, el 100 y las dos de 1.º "por confirmar" (así practica las
  demás de 2.º) y una sesión de 10 problemas ya hecha (8 bien al primer intento): entra directo a
  practicar y tiene saldo para la tienda.
Contraseña de los dos: "prueba123".

Se borra entero con --borrar (por los códigos PRUEBA8A y ese salón). No toca ningún otro salón.

Uso:
    cd backend
    poetry run python scripts/salon_prueba_8a.py --crear
    poetry run python scripts/salon_prueba_8a.py --borrar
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
from app.nucleo.problema import ProblemaOrdenar, problema_desde_dict, solucion  # noqa: E402
from app.nucleo.servicios.habilitacion import ServicioHabilitacion  # noqa: E402
from app.nucleo.servicios.practica import ServicioPractica  # noqa: E402

PREFIJO = "PRUEBA8A"
SALON = "Prueba 8A"
ANIO = 2026
CONTRASENA = "prueba123"
ESTUDIANTES = ["Prueba Diagnóstico", "Prueba Práctica"]
LECCIONES = ["g2-u01-l01", "g2-u01-l02", "g2-u01-l04", "g2-u01-l05", "g2-u02-l01", "g2-u02-l02", "g2-u02-l03",
             "g1-u07-l01", "g1-u07-l02"]
POR_CONFIRMAR = ["g1-u07-l01", "g1-u07-l02", "g2-u01-l01"]
FALLADOS = {3, 7}           # problemas de la sesión que falla en el primer intento


def respuesta_incorrecta(problema) -> dict:
    """Una respuesta equivocada, sacada de las opciones del problema."""
    bien = solucion(problema)
    if isinstance(problema, ProblemaOrdenar):
        return {k: list(reversed(v)) for k, v in bien.items()}
    hid, h = next(iter(problema.huecos.items()))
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
            Salon.organizacion_id == prof.organizacion_id, Salon.nombre == SALON)))).first()
        hay_ests = (await db.execute(select(Estudiante.id).where(
            Estudiante.codigo_estudiante.like(f"{PREFIJO}%")))).first()
        if hay_salon or hay_ests:
            print(f"Ya existe «{SALON}» o hay estudiantes {PREFIJO}*: bórralos antes con --borrar.", file=sys.stderr)
            return 1

        salon = Salon(organizacion_id=prof.organizacion_id, nombre=SALON, grado=2)
        db.add(salon)
        await db.flush()
        anio = AnioLectivo(salon_id=salon.id, anio=ANIO, profesor_id=prof.id, estado=ANIO_ACTIVO)
        db.add(anio)
        await db.flush()
        for lec in LECCIONES:
            await ServicioHabilitacion(db).habilitar(anio.id, prof.id, lec)

        ests = []
        for i, nombre in enumerate(ESTUDIANTES, start=1):
            est = Estudiante(codigo_estudiante=f"{PREFIJO}{i:02d}", password_hash=get_password_hash(CONTRASENA),
                             tipo_usuario="estudiante", nombre_completo=nombre, organizacion_id=prof.organizacion_id)
            db.add(est)
            await db.flush()
            db.add(Matricula(anio_lectivo_id=anio.id, estudiante_id=est.id, estado=MATRICULA_ACTIVA))
            ests.append(est)
        ahora = ahora_utc() - timedelta(days=2)
        db.add(NucleoDiagnostico(estudiante_id=ests[1].id, anio_lectivo_id=anio.id, estado=DIAGNOSTICO_TERMINADO,
                                 origen=DIAGNOSTICO_AUTOMATICO, resultado=[], motivo_fin="completo", problemas=0,
                                 fecha_creacion=ahora, fecha_inicio=ahora, fecha_fin=ahora))
        for lec in POR_CONFIRMAR:
            db.add(NucleoDominio(estudiante_id=ests[1].id, leccion_id=lec, estado=DOMINIO_PROVISIONAL, fecha_inicio=ahora))
        await db.flush()
        saldo = await una_sesion(db, ests[1].id)
        await db.commit()
        print(f"Creado «{SALON}» (2.º, año lectivo {anio.id}) con {PREFIJO}01 (diagnóstico pendiente) y {PREFIJO}02 "
              f"(practicando, saldo {saldo}). Contraseña: {CONTRASENA}.")
        return 0


async def borrar() -> int:
    async with AsyncSessionLocal() as db:
        ests = list((await db.execute(
            select(Estudiante.id).where(Estudiante.codigo_estudiante.op("~")(f"^{PREFIJO}[0-9]{{2}}$"))
        )).scalars())
        salones = list((await db.execute(
            select(Salon.id).join(Profesor, Profesor.organizacion_id == Salon.organizacion_id)
            .where(and_(Profesor.codigo_profesor == "PROF001", Salon.nombre == SALON))
        )).scalars())
        if not ests and not salones:
            print("No hay nada que borrar.")
            return 0
        anios = list((await db.execute(select(AnioLectivo.id).where(AnioLectivo.salon_id.in_(salones)))).scalars())
        ajenas = (await db.execute(select(Matricula.id).where(and_(
            Matricula.anio_lectivo_id.in_(anios), Matricula.estudiante_id.not_in(ests))))).first()
        if ajenas:
            print(f"En «{SALON}» hay estudiantes que no creó este script: sácalos antes de borrar.", file=sys.stderr)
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
    parser = argparse.ArgumentParser(description="Salón de prueba de 2.º grado (fase 8a).")
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--crear", action="store_true")
    grupo.add_argument("--borrar", action="store_true")
    args = parser.parse_args()
    return asyncio.run(crear() if args.crear else borrar())


if __name__ == "__main__":
    sys.exit(main())
