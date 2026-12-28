"""
Generadores disponibles, por id de lección del catálogo (curriculo_leccion.id).

Una lección habilitada sin generador aquí no se practica en el núcleo: el reparto de la sesión
la omite. Las pruebas comprueban que cada id existe en programa_meduca.yaml, que la lección
está incluida y que los caminos del generador son los de la lección.
"""

from app.nucleo.generador import GeneradorLeccion
from app.nucleo.lecciones.naturales.g1_u02_l01 import NumerosHasta10
from app.nucleo.lecciones.naturales.g1_u02_l02 import FormarHasta10
from app.nucleo.lecciones.naturales.g1_u03_l01 import SumemosHorizontal
from app.nucleo.lecciones.naturales.g1_u03_l02 import RestemosHorizontal
from app.nucleo.lecciones.naturales.g1_u03_l03 import SumemosRestemos3Numeros
from app.nucleo.lecciones.naturales.g1_u04_l01 import NumerosHasta20
from app.nucleo.lecciones.naturales.g1_u04_l02 import OrdenarYUbicarHasta20
from app.nucleo.lecciones.naturales.g1_u04_l03 import ContarDe2YDe5
from app.nucleo.lecciones.naturales.g1_u05_l01 import Sumemos10
from app.nucleo.lecciones.naturales.g1_u05_l02 import SumemosCompletando10
from app.nucleo.lecciones.naturales.g1_u05_l03 import RestemosHasta19
from app.nucleo.lecciones.naturales.g1_u05_l04 import SumemosRestemos3NumerosHasta20
from app.nucleo.lecciones.naturales.g1_u05_l05 import SemirrectaHasta20
from app.nucleo.lecciones.naturales.g1_u06_l01 import ContarDe10En10
from app.nucleo.lecciones.naturales.g1_u06_l02 import NumerosHasta99
from app.nucleo.lecciones.naturales.g1_u06_l03 import DecenasYUnidades
from app.nucleo.lecciones.naturales.g1_u06_l04 import UbicarHasta99
from app.nucleo.lecciones.naturales.g1_u06_l05 import CompararHasta99
from app.nucleo.lecciones.naturales.g1_u07_l01 import SumemosHasta99
from app.nucleo.lecciones.naturales.g1_u07_l02 import RestemosHasta99
from app.nucleo.lecciones.naturales.g1_u07_l03 import SemirrectaHasta99
from app.nucleo.lecciones.naturales.g2_u01_l01 import ElNumero100
from app.nucleo.lecciones.naturales.g2_u01_l02 import NumerosDe3Cifras
from app.nucleo.lecciones.naturales.g2_u01_l03 import PreparemonosParaSumarYRestar
from app.nucleo.lecciones.naturales.g2_u01_l04 import SemirrectaHasta999
from app.nucleo.lecciones.naturales.g2_u01_l05 import CompararHasta999
from app.nucleo.lecciones.naturales.g2_u02_l01 import SumemosLlevando2Cifras
from app.nucleo.lecciones.naturales.g2_u02_l02 import CaracteristicasDeLaSuma
from app.nucleo.lecciones.naturales.g2_u02_l03 import SumemosDe3Cifras
from app.nucleo.lecciones.naturales.g2_u04_l01 import RestemosPidiendo2Cifras
from app.nucleo.lecciones.naturales.g2_u04_l02 import RestemosPidiendoUnaVez
from app.nucleo.lecciones.naturales.g2_u04_l03 import RestemosPidiendoDosVeces
from app.nucleo.lecciones.naturales.g2_u04_l04 import GraficaDeCinta
from app.nucleo.lecciones.naturales.g2_u05_l01 import ConozcamosLaMultiplicacion
from app.nucleo.lecciones.naturales.g2_u05_l02 import TablasDel2Al5
from app.nucleo.lecciones.naturales.g2_u06_l02 import SumemosYRestemosLongitudes
from app.nucleo.lecciones.naturales.g2_u07_l01 import TablasDel6Al10
from app.nucleo.lecciones.naturales.g2_u07_l02 import UtilicemosLaMultiplicacion
from app.nucleo.lecciones.naturales.g2_u09_l02 import PatronesYSecuencias

GENERADORES: dict[str, GeneradorLeccion] = {
    g.leccion_id: g
    for g in (
        # 1.º grado: numeración (U2, U4, U6; fase 5b)
        NumerosHasta10(),
        FormarHasta10(),
        NumerosHasta20(),
        OrdenarYUbicarHasta20(),
        ContarDe2YDe5(),
        ContarDe10En10(),
        NumerosHasta99(),
        DecenasYUnidades(),
        UbicarHasta99(),
        CompararHasta99(),
        # 1.º grado: suma y resta (U3, U5, U7; fase 5a)
        SumemosHorizontal(),
        RestemosHorizontal(),
        SumemosRestemos3Numeros(),
        Sumemos10(),
        SumemosCompletando10(),
        RestemosHasta19(),
        SumemosRestemos3NumerosHasta20(),
        SemirrectaHasta20(),
        SumemosHasta99(),
        RestemosHasta99(),
        SemirrectaHasta99(),
        # 2.º grado: numeración hasta 999 y suma llevando (U1 y U2; fase 8a)
        ElNumero100(),
        NumerosDe3Cifras(),
        SemirrectaHasta999(),
        CompararHasta999(),
        SumemosLlevando2Cifras(),
        CaracteristicasDeLaSuma(),
        SumemosDe3Cifras(),
        # 2.º grado: decenas y centenas completas, resta pidiendo prestado, cinta, longitudes y
        # secuencias (U1 L3, U4, U6 y U9; fase 8b)
        PreparemonosParaSumarYRestar(),
        RestemosPidiendo2Cifras(),
        RestemosPidiendoUnaVez(),
        RestemosPidiendoDosVeces(),
        GraficaDeCinta(),
        SumemosYRestemosLongitudes(),
        PatronesYSecuencias(),
        # 2.º grado: multiplicación (U5 y U7; fase 8c)
        ConozcamosLaMultiplicacion(),
        TablasDel2Al5(),
        TablasDel6Al10(),
        UtilicemosLaMultiplicacion(),
    )
}


def obtener_generador(leccion_id: str) -> GeneradorLeccion:
    try:
        return GENERADORES[leccion_id]
    except KeyError:
        raise KeyError(f"La lección {leccion_id} no tiene generador en el núcleo") from None


def tiene_generador(leccion_id: str) -> bool:
    return leccion_id in GENERADORES


def opciones_que_aplican(leccion_id: str) -> dict[str, bool]:
    """¿Cambia algo que el profesor elija el signo o los dibujos? Sin generador todavía no se sabe: sí."""
    gen = GENERADORES.get(leccion_id)
    return {"aplica_signo": gen is None or gen.admite_signo_oculto,
            "aplica_iconos": gen is None or gen.admite_iconos}
