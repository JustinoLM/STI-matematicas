"""
g2-u01-l02 "Aprendamos sobre números de 3 cifras" (2.º grado, unidad 1).

Panamáticas 2.º, U1 L2: contar de 100 en 100, números con bloques y tarjetas, sus nombres, componer
(400, 80 y 3) y descomponer en centenas, decenas y unidades (568). El libro insiste en el 0 en
medio y al final (305, 350), así que son una parte fija de los problemas.

- Centenas, decenas y unidades (25 %): `305 = _ centenas, _ decenas y _ unidades`.
- Bloques (20 %) y nombre (15 %).
- Componer (15 %): `3 centenas y 5 unidades = _`; formar (15 %): `400, 80 y 3 forman _`.
- Descomponer (10 %): `568 = _, _ y _`.
- Números de 101 a 999. Con un 0 en medio o al final en un 40 % (de ellos, 60 % en medio); centenas
  completas en un 3 %, donde caben. Íconos de apoyo (bloques) según la configuración.
"""

from app.nucleo.lecciones.naturales.numeracion import NOMBRE, nombre
from app.nucleo.lecciones.naturales.reglas_tres_cifras import (
    PREFERIDAS_VALOR_POSICIONAL,
    REGLAS_DE_MAS,
    REGLAS_ESCRIBIR,
    REGLAS_PARTES,
)
from app.nucleo.lecciones.naturales.tres_cifras import (
    BLOQUES,
    CENTENAS,
    COMPONER_CENTENAS,
    DESCOMPONER_CENTENAS,
    FORMAR_PARTES,
    GeneradorTresCifras,
    bloques,
    centenas_decenas_unidades,
    componer_centenas,
    descomponer_centenas,
    formar_partes,
    numero_tres_cifras,
    valores,
)


class NumerosDe3Cifras(GeneradorTresCifras):
    leccion_id = "g2-u01-l02"
    version = 1
    admite_iconos = True
    FORMAS = {CENTENAS: 0.25, BLOQUES: 0.2, NOMBRE: 0.15, COMPONER_CENTENAS: 0.15, FORMAR_PARTES: 0.15,
              DESCOMPONER_CENTENAS: 0.1}
    PROPORCION_CERO = 0.4
    REGLAS = (*REGLAS_PARTES, *REGLAS_ESCRIBIR, *REGLAS_DE_MAS)
    reglas_preferidas = PREFERIDAS_VALOR_POSICIONAL

    def forma_centenas(self, rng):
        return centenas_decenas_unidades(numero_tres_cifras(rng, con_cero=self.PROPORCION_CERO))

    def forma_bloques(self, rng):
        return bloques(numero_tres_cifras(rng, con_cero=self.PROPORCION_CERO))

    def forma_nombre(self, rng):
        return nombre(numero_tres_cifras(rng, con_cero=self.PROPORCION_CERO))

    def forma_componer_centenas(self, rng):
        return componer_centenas(numero_tres_cifras(rng, con_cero=self.PROPORCION_CERO))

    def forma_formar_partes(self, rng):
        return formar_partes(numero_tres_cifras(rng, con_cero=self.PROPORCION_CERO, minimo_partes=2))

    def forma_descomponer_centenas(self, rng):
        return descomponer_centenas(numero_tres_cifras(rng, con_cero=self.PROPORCION_CERO, minimo_partes=2))

    def rango_ok(self, datos, forma):
        if forma in (FORMAR_PARTES, DESCOMPONER_CENTENAS):
            return 101 <= datos["n"] <= 999 and len(valores(datos["n"])) >= 2
        return forma in self.FORMAS and 101 <= datos["n"] <= 999
