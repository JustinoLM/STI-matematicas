# Diseño: STI modular para varios temas (1.º a 6.º de primaria)

Resultado de la sesión de diseño del 11 de noviembre de 2026. Es un documento de diseño:
describe decisiones y preguntas abiertas, no el estado del código. La versión anterior del
STI (solo decimales) está archivada en la etiqueta `v1.0-tesis`.

Alcance de esta etapa: **primero y segundo grado completos**. De tercero a sexto solo se deja
el plan.

---

## 1. Estructura del sistema

### Contenido

- **Temas.** Son las lecciones del programa de MEDUCA, solo las de contenido numérico.
  - Entra la medida que es cálculo con unidades: sumar y restar longitudes, conversiones de
    longitud, masa y capacidad, y medición del tiempo de 6.º (por ejemplo, 3 h 40 min + 2 h 35 min).
  - Queda para más adelante lo que requiere percibir o dibujar: comparar longitudes, monedas,
    reloj analógico, geometría y ordinales.
- **Caminos por conjunto numérico.** Naturales, decimales, fracciones y enteros, más dos
  conjuntos propios: `medida` (conversiones de unidades) y `proporcionalidad` (razones,
  porcentajes, proporciones y regla de tres). Se separan porque en cada uno cambian el
  procedimiento y los errores típicos. El sistema actual pasa a ser el camino de decimales (suma,
  resta, multiplicación y división).
- **Habilidades dentro de cada conjunto.** Un camino es un conjunto más una habilidad: por ejemplo
  `naturales.numeracion`, `naturales.suma`, `naturales.resta`, `naturales.multiplicacion` o
  `naturales.secuencias`.
  - La **numeración** (conocer, componer, ubicar y comparar números, contar) es una habilidad
    dentro de cada conjunto.
  - El camino de **secuencias** empieza en 2.º U9 L2; contar de forma progresiva o de 10 en 10
    (1.º) es numeración.
- **Una lección puede pertenecer a varios caminos.** Por ejemplo, "Sumemos y restemos 3 números"
  cuenta para suma y para resta.
- **Progresión dentro de un camino.** En naturales, la dificultad crece con el rango, con llevar
  o pedir prestado y con la cantidad de sumandos. El paso siguiente lo define el orden del
  programa: después de "Sumemos con totales hasta 99" (1.º, sin llevar) viene "Sumemos llevando"
  (2.º).
- **Catálogo de lecciones.** La fuente de verdad es `backend/curriculo/programa_meduca.yaml`,
  versionado con git. Se carga en la base con `poetry run python scripts/cargar_curriculo.py`
  (`--solo-validar` solo revisa el archivo); la carga es idempotente. Se consulta con
  `GET /api/curriculo/lecciones?grado=N` y `GET /api/curriculo/caminos` (profesor o
  administrador).
  - Contiene las 168 lecciones del programa de 1.º a 6.º. Están incluidas 119 (21 de 1.º y 18 de
    2.º); las demás aparecen igual, con el motivo de su exclusión.
  - Campos además de grado, unidad, lección y caminos: `parcial` y `nota_parcial` (la lección solo
    se cubre en parte), `presentacion_especial` (`semirrecta` o `cinta`), `cubierta_por` (por
    ejemplo, el sistema actual de decimales o el módulo experimental de regla de tres) y `notas`.
  - **Nunca se borran lecciones.** Si una lección de la base falta en el archivo, la carga se
    detiene.
- **El grafo cumple tres funciones:**
  - prerrequisitos por defecto, que el profesor puede editar (en la fase 6, en una tabla aparte
    por año lectivo, para que recargar el archivo nunca pise sus cambios);
  - "paso siguiente" para la zona de extensión;
  - "paso anterior" para la zona de refuerzo.
- **Prerrequisitos mínimos.** Una lección depende solo de lo necesario para resolverla, no de todo
  lo anterior en el programa; el orden curricular ya cuenta en el reparto de la sesión. Así no se
  bloquean sin necesidad las lecciones que el profesor habilita de otros grados.
  - Dentro de un camino, cada lección depende de la anterior, y la primera operación de un rango
    depende de la numeración de ese rango.
  - La resta de un rango depende de la suma del mismo rango, y pedir prestado depende de llevar.
  - En multiplicación (fase 8c) se añadió lo que piden los rangos del libro: las tablas del 2 al 5
    dependen también de 1.º U4 L3; las del 6 al 10, de 2.º U1 L1 (llegan a 100); y utilizar la
    multiplicación, de 2.º U4 L1 (`45 − 9` pide prestado).
  - La validación exige ids únicos, prerrequisitos existentes, **incluidos** y de un grado igual o
    menor, y que no haya ciclos.
  - El grafo está completo para 1.º y 2.º; el de 3.º a 6.º queda pendiente.
- **Exclusiones y lecciones parciales.**
  - Fuera por ahora: lecciones prenuméricas (1.º U1), geometría,
    medir con instrumentos, reloj analógico, monedas y billetes, ordinales y números romanos,
    estadística (incluidas las medidas de tendencia central), cálculo sobre figuras (perímetro,
    área y volumen) y álgebra, salvo "Signos de agrupación", que va a operaciones combinadas.
  - Las lecciones de medida de 3.º a 6.º están marcadas como **parciales**: solo conversiones,
    sin medir con instrumentos ni sobre figuras; las de tiempo, sin el reloj analógico.
  - Lo excluido por estadística, cálculo sobre figuras y volumen se revisa en la fase 9.

### Dominio por lección

- **Estados:** no iniciado, en progreso y dominado. No hay niveles del 1 al 5 por lección.
- **El dominio es del estudiante.** El dominio del salón o de un grupo se **calcula** a partir de
  sus estudiantes; no se guarda aparte. El progreso se conserva aunque la lección se deshabilite.
- **Criterio provisional.** Todos los valores son parámetros configurables, nunca números fijos
  en el código. Se basan en la literatura y se ajustarán con especialistas o con MEDUCA.
  - **Para declarar dominio:** al menos 80 % de aciertos en los últimos 10 problemas, en 2 o más
    días distintos (fecha de Panamá). Solo cuenta como acierto el primer intento sin la pista de
    nivel 3.
  - **Para mandar a repaso:** 14 días sin practicar la lección.
  - **Para volver a "en progreso":** menos de 60 % en los primeros 5 problemas del repaso.
  - El **dominio provisional** del diagnóstico se confirma o se retira con estas mismas reglas.
  - Implementado en `backend/app/nucleo/dominio.py`; los valores están en
    `backend/app/nucleo/parametros.py` y se pueden cambiar con claves `nucleo.*` en
    `configuracion_sistema`.
- **Confirmación.** El dominio se confirma o se retira siempre con la regla absoluta. La
  comparación con los compañeros solo genera **alertas**.

### Formas de respuesta

- **Expresión con huecos tipados.** Es la forma general de respuesta. Los tipos de hueco son:
  número, opción, fracción y cantidad con unidades.

  | Ejemplo | Huecos |
  |---|---|
  | `23 + 14 = _` | un hueco numérico al final |
  | `1 + _ = 10` | un hueco numérico en medio |
  | `12, 13, _, 15` | un hueco numérico dentro de una secuencia |
  | `_ decenas y _ unidades` | dos huecos numéricos |
  | `17 ÷ 5 = _ residuo _` | dos huecos numéricos |
  | `8 _ 3 = 5` | un hueco de opción (+, −) |
  | `45 _ 54` | un hueco de opción (<, >, =) |
  | `3 h 40 min + 2 h 35 min = _ h _ min` | huecos con unidad |
  | `½ + ¼ = _/_` | hueco de fracción |

- **Identificar la operación.** Una lección incluye dos tipos de ejercicio: el cálculo y la
  identificación de la operación. Para identificarla basta con **ocultar el signo**, que convierte
  el operador en un hueco de opción.
- **Ordenar números.** Es una forma de respuesta aparte: el niño arrastra tarjetas.
- **Banco de respuestas para arrastrar.** Se arrastra, no se toca: según Khan Academy Kids, tocar
  favorece las respuestas al azar.
  - **Por grado:** siempre en 1.º y 2.º, en 3.º según la lección, y teclado desde 4.º. Cuenta el
    grado del **estudiante**, no el de la lección: un estudiante de 4.º que repasa una lección de
    1.º usa teclado, salvo que tenga el banco forzado.
  - **Por estudiante:** el profesor puede forzar el banco como adaptación de accesibilidad. El
    ajuste es del estudiante, no del año lectivo, así que lo acompaña si cambia de salón.
  - **Cantidad de opciones:** entre 3 y 4, siempre completas (por ejemplo `{72, 62, 612}`) y no
    fichas de dígitos.
  - **Opciones incorrectas:** salen de los **errores típicos** de cada camino. Para `3 + 2`, por
    ejemplo: `4` (contó uno de menos), `6` (contó uno de más) y `1` (restó). Si las reglas no dan
    suficientes opciones distintas, se completa con números cercanos.
  - **Diagnóstico del error:** elegir una opción incorrecta indica el tipo de error. Las reglas de
    error de cada camino sirven para generar las opciones y para diagnosticar.
  - **Valor del acierto:** un acierto con banco cuenta igual que uno con teclado. Con 3 opciones,
    la probabilidad de alcanzar 8 de 10 solo adivinando es de aproximadamente 0,3 %.
  - **Comportamiento en pantalla (fase 4).** Las fichas no se gastan: la misma puede ir a varios
    huecos. Soltar otra ficha sobre un hueco ocupado la cambia y registra `cambio_opcion`. Tocar
    un hueco solo elige qué banco se muestra; no coloca nada. Se usa `@dnd-kit` (ratón, toque y
    teclado).
- **Decisiones de las lecciones de 1.º (fase 5a).**
  - En U3 el 0 aparece en un 10 % de los problemas, nunca con el signo oculto.
  - El hueco en medio (`1 + _ = 10`) va en un 15 % de U3 y un 10 % de U7.
  - U5 L3 y U7 L3 cruzan la decena de forma mental o en la semirrecta. U7 L1 y L2 van sin llevar
    ni pedir prestado. Desde la fase 8a (versión 2), el 40 % de sus cálculos con el signo a la vista
    va en columnas (D y U, sin recuadros de llevada). Llevar y pedir prestado son de 2.º.
  - Con tres números y el signo oculto, se ocultan los dos signos, y solo si una única
    combinación da el resultado.
  - Un generador puede cambiar de versión (g1-u03-l01 pasó a la 2); los problemas guardados con
    la versión anterior se siguen corrigiendo.
- **Decisiones de las lecciones de 2.º (fase 8a: U1 L1, L2, L4 y L5; U2 L1 a L3).** Las variantes y
  proporciones exactas están en el docstring de cada generador.
  - **Numeración hasta 999.** Reutiliza las formas de 1.º y agrega contar bloques, centenas +
    decenas + unidades, formar por partes (`300 y 5 forman _`) y equivalencias (`1 centena = _
    decenas`). El 40 % de los números de U1 L2 tiene un 0, y la mayoría lo tiene en medio.
  - **Semirrecta de 3 cifras.** Marcas de 10 (50 %), de 1 (30 %) o de 100 (20 %). No pasa de 999.
  - **Llevar.** En U2 L1 lleva el 90 % de los problemas (15 % a las centenas y 10 % dos veces); en
    U2 L3, el 80 %. El hueco en medio va en un 10 % de U2 L1, solo cuando el sumando que falta es de
    una cifra: con dos cifras habría que restar pidiendo prestado, que es de otra lección.
  - **Errores de llevar** (`naturales/reglas_llevar.py`): olvidó llevar, escribió la suma completa de
    la columna, llevó a otra columna, llevó sin necesidad y alineó mal. El banco siempre trae al menos
    uno de los propios de llevar (`reglas_preferidas` del generador); el resto se sortea.
  - **Características de la suma** (U2 L2): `26 + 41 = 41 + _` y `29 + (8 + 2) = 29 + _ = _`. Va sin
    íconos. El 0 no está en esa lección del libro de 2.º; se incluye en un 10 %.
  - Las sumas y restas en la semirrecta con 3 cifras de U1 L5 llegaron en la 8b.
- **Decisiones de las lecciones de 2.º (fase 8b: U1 L3 y L5, U4, U6 L2 y U9 L2).** Las variantes y
  proporciones exactas están en el docstring de cada generador.
  - **Decenas y centenas completas** (U1 L3). Mitad numeración (`3 decenas y 14 unidades = _`,
    `23 unidades = 2 decenas y _`, `4 centenas y 2 decenas = _ decenas`) y mitad operaciones con
    decenas o centenas completas (`80 + 50`, `600 − 200`). En numeración los bloques se dibujan siempre
    y **sin juntar**; en la solución se ven juntados.
  - **Semirrecta con saltos** (U1 L5, versión 2 del generador). El 30 % de los problemas: saltos de 1,
    10 o 100, desde 100 y sin pasar de 999. El libro también salta de 2 en 2 y de 5 en 5; no se
    incluyó. Los problemas guardados con la versión 1 se siguen corrigiendo.
  - **Pedir prestado.** U4 L1 pide siempre, y un 25 % tiene el 0 al final del minuendo (`50 − 27`,
    `40 − 4`). En U4 L2 el 25 % no pide, el 45 % pide a las decenas y el 30 % a las centenas. En U4 L3
    el 40 % tiene el 0 intermedio (`305 − 128`) y el resto pide dos veces.
  - **Errores de pedir prestado** (`naturales/reglas_prestamo.py`): restó la cifra menor de la mayor,
    pidió y no descontó, descontó sin necesidad, se equivocó con el 0 intermedio, tomó 0 menos un
    número como el número y alineó mal. El banco siempre trae al menos uno propio
    (`reglas_preferidas`).
  - **Cinta** (U4 L4). Falta el total (45 %) o una parte (55 %), con totales de 6 a 20, como el libro.
    El libro no compara dos cintas, así que no se hizo. En `? = _` el niño decide si suma o resta; en
    `14 _ 9 = _` elige también el signo.
  - **Longitudes** (U6 L2). El libro usa cm y mm, no m. Sin llevar ni pedir prestado, y los mm nunca
    pasan de 9. Es el primer generador con el hueco de **cantidad**: el banco trae medidas completas
    ("13 cm 9 mm") y el teclado, un hueco por unidad. Errores propios: mezcló las unidades, operó
    solo una, y cambió una por otra.
  - **Secuencias** (U9 L2), primera lección de `naturales.secuencias`. Pasos de 1, 2, 3, 4, 5, 7, 10 y
    20; el 40 % desciende; el hueco va en cualquier posición, también la primera. Un 25 % pregunta
    cuánto cambia cada vez (`Cada vez + 3`). Errores propios: otro paso, sentido contrario, repitió el
    anterior, sumó 1 y se saltó un término. Los patrones de figuras o colores quedan fuera.
  - **Prerrequisitos que cambiaron.** U1 L3 depende de U1 L2 y de 1.º U5 L2 y L3; U1 L5, también de
    U1 L4 y de 1.º U7 L3; U2 L1, también de U1 L1; U2 L3, también de U1 L3; U4 L4, solo de 1.º U5 L2
    y L3; U9 L2, también de U1 L2. U6 L2 no cambió (1.º U7 L2).
- **Decisiones de las lecciones de numeración de 1.º (fase 5b).**
  - Formas, con su base común en `naturales/numeracion.py`: contar íconos, número desde su
    nombre, formar (`3 y 4 forman _`), secuencia (`12, 13, _, 15`), grupos de 10, decenas y
    unidades, componer y descomponer, comparar (<, >, =), semirrecta para leer y ubicar, y
    ordenar. Cada lección mezcla varias con proporciones fijas en su generador.
  - **Ubicar** en la semirrecta se responde eligiendo una de tres flechas (A, B y C). Tocar la
    recta en el punto exacto se descartó porque en tablet sería cuestión de puntería.
  - Libro y currículo: U4 L2 incluye comparar, U6 L4 incluye ordenar, U6 L1 llega hasta 90 y
    U4 L3 queda parcial (cuenta de 2 en 2 y de 5 en 5; pares e impares quedan fuera por ahora).
- **Validación (implementada en la fase 3).**
  - Los números se comparan por su valor exacto, sin redondear.
  - Las fracciones aceptan las equivalentes, salvo que el hueco lo desactive.
  - Las cantidades con unidades se exigen normalizadas, salvo que el hueco acepte otra forma.
  - Una respuesta con forma inválida (un hueco vacío, un valor que no está en el banco) no cuenta
    como intento.
  - Las reglas de error usan códigos con el camino delante (por ejemplo `naturales.suma.resto`).
    Si varias reglas producen la misma respuesta, gana la primera de la lista.
  - Desde la fase 5a las reglas van por **familias** en `reglas.py`: básicas (confundir la
    operación, hacer la contraria, contar uno de más o de menos, copiar un número), hueco en medio
    y pasos de estrategia, dos cifras (mezclar unidades con decenas, juntar las cifras, una decena
    de más o de menos, restar la cifra menor de la mayor), tres números (olvidar el tercero) y
    semirrecta (contar mal los saltos, leerla al revés). Al cambiar un signo en tres números, el
    código usa el camino del signo cambiado. Si las reglas no llenan el banco, se completa con
    números cercanos: pasa en un 3 % a 12 % de los huecos de pasos y de anotar.
  - El camino `naturales.numeracion` (fase 5b) tiene sus familias en `reglas_numeracion.py`:
    contar, leer y escribir (invertir cifras, escribir las cifras separadas), decenas,
    secuencias, semirrecta (contar desde la otra decena, una decena de más), comparar (comparar
    solo las unidades) y ordenar (cambiar dos vecinos). Formar reutiliza las reglas de suma con el
    camino de numeración. Ordenar también clasifica el error. En ubicar, cada flecha incorrecta
    sale de una regla, así que elegirla queda clasificado.
  - Donde hay pocas reglas, los números cercanos pesan más: un 35 % de los bancos de U2 L1 y un
    30 % de leer en U4 L2. Conviene revisar si hace falta otra regla o si basta.
  - **Multiplicación (fase 8c).** El orden es siempre "en cada grupo × grupos": 3 grupos de 8 es `8 × 3`,
    en enunciados, dibujos, pistas, solución y voz.
    - Al plantear (`_ × _ = _`) los huecos llevan rótulo ("en cada grupo", "grupos", "en total").
      **El orden invertido no se acepta**, porque el rótulo dice qué va en cada hueco, pero se clasifica
      como `invirtio_grupos_y_elementos` y no como un error de cálculo. Los dos factores son siempre
      distintos en esos problemas.
    - Las 21 reglas (dos más desde la fase 8d) están en `reglas_multiplicacion.py`. Cuando dos dan el mismo número gana la que
      explica mejor el error: `5 × 0 → 5` es "por 0 da el número"; `5 × 1 → 6`, "por 1 suma 1"; `3 × 3 → 6`
      y `2 × 4 → 6`, "sumó"; `5 × 2 → 5`, "puso un factor"; `6 × 6 → 30` o `42`, "contó un grupo de más o de
      menos" antes que "tabla vecina".
    - El signo oculto ofrece +, − y ×, y solo sale cuando una única operación da el resultado (`2 × 2` no).
      Hasta la fase 8c la respuesta era siempre ×.
    - **Sumas con el signo oculto (fase 8d).** En U5 L2, U7 L1 y U7 L2, cerca de un tercio de los problemas
      con el signo oculto son sumas (`6 _ 7 = 13`), para que haya que decidir. No se mezclan restas.
      - Los números salen de las mismas multiplicaciones de la lección, así que verlos no dice el signo.
        Tampoco hay dibujo, y el enunciado es de juntar y termina igual que el de multiplicar.
      - Solo sumas que ya domina según los prerrequisitos: hasta 10 o con un 10. Las que pasan de 10
        "completando" (`6 _ 7`) salen solo en U7 L2, la única cuyos prerrequisitos traen 1.º U5 L2.
      - Una suma no es de ninguna tabla: ocupa un puesto "sin tabla" y solo sale si en los 10 problemas
        todavía caben las tablas que faltan. Por eso la garantía de ver todas las tablas se mantiene. En U7
        L1, con 7 tablas en 10 puestos, las sumas quedan en cerca de un cuarto en vez de un tercio.
      - Errores propios: "multiplicó en vez de sumar" y "restó en vez de sumar". La primera pista es la misma
        para × y +; la segunda descarta la otra operación.
      - Los tres generadores pasaron a la versión 2. Los problemas ya guardados se corrigen igual. Las
        primeras lecciones de suma de 1.º no cambiaron.
    - **Reparto de las tablas** (`equilibrio.py`). Una lección con varias tablas no las sortea a ciegas:
      mira los últimos 10 problemas de práctica del estudiante en ella (la ventana del dominio) y solo
      permite las que dejan sitio a las que faltan. Así, en 10 problemas seguidos salen todas y nadie la
      domina sin haber visto alguna. La regla de dominio no cambió. Las tablas del 6 al 9 son cerca del
      61 % de U7 L1, y los factores de 6 a 10 cerca de dos tercios.
    - Quedaron fuera: figuras irregulares que se cuentan por grupos, todos los pares de factores de un
      número (tienen varias respuestas), unir con líneas, y la tabla de doble entrada para colorear. No
      caben en las formas de respuesta actuales.
  - El problema llega a la pantalla sin las respuestas correctas, sin los datos internos del
    generador y sin la regla de error de cada opción.

### Presentación

- **Íconos más texto.** Hasta 10 van sueltos en filas de 5; si alguna cantidad del problema pasa
  de 10, todas se dibujan en barras compactas de 10 más unidades sueltas, así `10 + 30` se ve como
  4 barras (el umbral es una constante del frontend). Usan el objeto del tema narrativo,
  por ahora como emoji, que se ven distintos en cada sistema operativo. Entre los grupos no se
  dibuja el signo, para no revelarlo cuando está oculto.
- **Lectura en voz alta.** Es opcional, como recurso de accesibilidad. Usa la voz en español del
  navegador; si no la hay, el botón no aparece.
- **Dispositivos.** Todo el flujo del estudiante debe funcionar en computadora y en tablet, con
  ratón y con toque.
  - En horizontal, desde 768 px de ancho, la pantalla va en dos columnas: a la izquierda la
    instrucción, los íconos y la expresión; a la derecha el banco o el teclado y "Comprobar". En
    vertical o en pantallas angostas va en una columna. Se decide solo con CSS y girar la tablet
    no borra la respuesta colocada.
  - En vertical (fase 7b), el mensaje y "Comprobar" van en una barra pegada al borde de abajo:
    el mensaje aparece encima sin mover el botón. Se midió con los problemas más altos (decenas
    con 96 íconos, conteo con 90, semirrecta y ordenar) en 768×1024 y 810×1080, y el botón
    siempre queda a la vista.
  - Pendiente: probar con toque en una tablet real, en ambas orientaciones.
- **Expresión.** Tiene tres tamaños de letra para no partirse en dos líneas en la tablet (por
  ejemplo, la forma de pasos `5 + 9 = _ + 10 = _`). Si se parte, lo hace antes de un hueco y no en
  mitad de una frase, y los textos (como las comas de una secuencia) quedan pegados al número que
  los precede.
- **Contar (fase 5b).** Con `presentacion: {"tipo": "conteo"}` los íconos son el problema y se
  dibujan siempre, sin importar el modo de íconos de la lección; el 0 se ve como un recuadro
  vacío. Cada tema tiene un recipiente para las decenas (bolsas, corrales, cofres…).
- **Columnas (fase 8a).** `presentacion: {"tipo": "columnas", "numeros", "signo", "columnas",
  "llevadas"}`. Los números van alineados bajo C, D y U, con el signo a la izquierda y la raya. El
  resultado es un solo hueco y las opciones son números completos, nunca fichas de dígitos.
  - **Recuadros de llevada.** En 2.º están sobre C y D siempre, aunque el problema no lleve, para no
    dar una pista. Se llenan tocando (1 o vacío): con dos sumandos la llevada solo puede ser 1, y así
    no se confunden con arrastrar la respuesta. No se califican. Cada toque se guarda como evento
    `llevada` con `{columna, valor}`. En la solución se ven las llevadas correctas.
  - **Préstamos (fase 8b).** Es la notación del libro: tocar una cifra de arriba (C o D) la tacha y
    escribe encima la cifra menos 1, y la columna de su derecha muestra su valor completo (15, no +10).
    Tocar otra vez lo deshace. Un 0 no puede prestar: hay que tocar antes las centenas, y si no, sale
    el aviso "El 0 no tiene nada que prestar. Toca primero las centenas."; así en `305 − 128` queda
    2, 9 y 15. Se puede anotar siempre, aunque el problema no pida prestado, para no dar una pista. No
    se califica, y cada toque se guarda como evento `prestamo` con `{columna, valor}`. En la solución
    se ven los préstamos correctos.
  - No llevan íconos: las columnas ya muestran el valor de cada cifra, y no cabrían con "Comprobar".
  - Van en el 65 % de los cálculos de U2 L1 y U4 L1, el 75 % de U2 L3 y U4 L2, el 80 % de U4 L3 y el
    40 % de 1.º U7 L1 y L2.
- **Bloques de base diez (fase 8a).** Placas de 100, barras de 10 y cubos, en SVG propio y a escala.
  Se eligieron en vez de un recipiente mayor del tema porque se ve que una placa son 10 barras, 999
  cabe en la pantalla y es lo que usa el libro. `presentacion: {"tipo": "bloques"}` es para contarlos; como
  apoyo reemplazan a los íconos cuando alguna cantidad llega a 100. El tema sigue en el enunciado,
  con un recipiente para las centenas (barriles, cápsulas, praderas…). Con `partes` (fase 8b) se
  dibujan sin juntar: 2 barras y 16 cubos.
- **Ordenar.** Con 6 o más tarjetas van más angostas, para que quepan en una fila en la tablet
  vertical; también se puede arrastrar entre filas.
- **Enunciados (fase 5a).** La referencia de estilo son los libros Panamáticas de cada grado, sin
  copiar sus textos.
  - El backend manda en el campo `enunciado` la situación, la variante y las cantidades; la
    pantalla arma el texto con plantillas por tema (6 temas más uno por defecto), con concordancia
    de género y número. Así el ícono y la cantidad salen del mismo dato que el problema.
  - Con el signo oculto, la pregunta final se cambia por el resultado: "Ana tiene 7 manzanas y
    Tomás tiene 1. En total hay 8."
  - La voz lee el enunciado, la instrucción y la expresión.
- **Semirrecta (fases 5a y 5b).** Va en el campo `presentacion` del problema, con el tramo
  visible y saltos de 1, 5 o 10. Se dibuja en SVG. En horizontal ocupa todo el ancho, debajo de
  las dos columnas, con el ancho limitado por el alto de la pantalla; en vertical va entre la
  expresión y el banco.
  - Sin `ejercicio` es la de saltos de la 5a, para resolver y anotar la operación, con el conteo
    acumulado encima de cada salto. En la solución se marca la llegada.
  - Con `ejercicio: leer` una flecha (con el personaje del tema) señala un punto y hay recuadros
    `ocultas`; con `ejercicio: ubicar` hay `flechas` A, B y C, y la expresión es `47 → _`. En la
    solución se marca el número señalado.
  - En 2.º (fase 8a), `marcas_cada` puede ser 10 o 100. En horizontal, las 4 opciones van en una fila
    para que la semirrecta quede a la vista.
  - Con saltos de 10 (fase 8b) el tramo visible es de 2 centenas, para que quepa el conteo de cada
    salto.
  - `ProblemaOrdenar` lleva `enunciado`. `ESQUEMA_VERSION` sigue en 1, porque los campos nuevos
    son opcionales.
- **Cinta (fase 8b).** `presentacion: {"tipo": "cinta", …}`, en SVG propio: una barra partida en dos,
  con el total en una llave encima, las partes a escala aproximada (con un ancho mínimo para que el
  número quepa) y "?" en lo que falta. En la solución, el "?" se cambia por el número. No lleva íconos.
- **Grupos iguales (fase 8c).** Todo en SVG propio.
  - `{"tipo": "grupos", "en_cada", "grupos"}`: recipientes con los objetos del tema. **Límite: 6
    recipientes, 10 en cada uno y 30 en total.** Con 0 en cada grupo se ven vacíos (hasta 10); con 0 grupos
    sale un recuadro punteado que dice "Ningún cofre".
  - `{"tipo": "arreglo", "partes"}`: filas y columnas, hasta 10 × 10. Cada columna es un grupo. Con dos
    partes, cada una lleva su color.
  - `{"tipo": "tira", "medida", "unidad", "veces"}`: una longitud repetida.
  - Más allá del límite de los recipientes se usa la semirrecta (hasta 100) o ningún dibujo.
  - En la semirrecta, `conteo: "saltos"` escribe 1, 2, 3… sobre los saltos: el acumulado sería la respuesta.
  - Se midió la forma más grande de cada tipo en 768×1024 y 1024×768, y 25 problemas también en 810×1080:
    todo cabe, con "Comprobar" a la vista.

### Qué es genérico y qué es propio de cada tema

| Genérico | Propio de cada lección o camino |
|---|---|
| Sesión, intentos, puntos y medallas | Generador de problemas |
| Reparto de la sesión | Validación de cada tipo de hueco |
| Dominio por lección | Reglas de error y opciones incorrectas del banco |
| Grafo, zona de extensión y zona de refuerzo | Contenido de las pistas |
| Habilitación por salón y asignación individual | Presentaciones especiales (cuadrículas de decimales, semirrecta) |
| Alertas | |
| Expresión con huecos tipados y presentación (íconos, texto, voz) | |
| Los 3 niveles de pista (estrategia, paso a paso y casi la respuesta) | |

### Código actual que hay que generalizar

- **El tema está fijo en el esquema.**
  - `Operacion` es un enum con solo `+ - × ÷`, y `Problema` tiene `numero1`, `numero2` y
    `resultado` (`backend/app/models/problem.py`).
  - El perfil tiene una columna de nivel por operación (`nivel_suma` y las demás), y el mismo
    patrón se repite en el diagnóstico, el post-test y `SesionPractica`
    (`backend/app/models/adaptive.py`).
- **El reparto de la sesión** tiene porcentajes fijos para 1 a 4 operaciones y un diccionario fijo
  `PREREQUISITOS` (`backend/app/services/adaptive_service.py`).
- **La detección de errores** mezcla reglas genéricas (confundió la operación, orden incorrecto)
  con reglas solo de decimales, todo en un único enum `TipoError`
  (`backend/app/services/deteccion_errores_service.py`, `backend/app/models/hints.py`).
- **Medallas.** Cerca de la mitad usa criterios de nivel por operación
  (`backend/scripts/seed_data.py`).
- **Regla de tres.** Duplica todas las tablas (problema, perfil, sesión e intento). Muestra lo que
  cuesta hoy añadir un tema.
- **Pantalla de práctica.** Solo envía la respuesta final y el tiempo; lo que se escribe en las
  cuadrículas se pierde (`frontend/src/pages/student/PracticePage.tsx`).

---

## 2. Flujo del profesor

### Organización

- **Salón fijo y año lectivo.**
  - El salón tiene un id permanente, por ejemplo "1A, La Salle de Margarita".
  - El **año lectivo del salón** ("1A en 2026") tiene profesor, estudiantes, configuración de
    temas y fechas de trimestres.
  - Al empezar un año se crea un año lectivo nuevo y el anterior queda cerrado, de solo lectura.
    No se reinicia ni se borra nada.
- **Quién gestiona el salón.** El profesor crea el salón y asigna o quita estudiantes.
- **Trimestres.** Son por organización y año. Fechas por defecto: el año empieza el primer lunes
  de marzo, con 3 trimestres de 13 semanas y una semana de vacaciones entre ellos (en 2026 va del
  2 de marzo al 11 de diciembre). Las fechas las cambia el **administrador, para toda la
  escuela**, no cada profesor. Hoy solo existe un administrador global, así que hasta que haya
  administración por escuela ese administrador las edita por organización.
- **Cierre del año.** Lo hace el administrador, por organización. Después cada profesor abre su
  salón para el año nuevo (el salón conserva su id) y vuelve a asignar a sus estudiantes.
- **Profesores.** Un profesor puede tener varios salones el mismo año.
- **Matrícula.** Un estudiante tiene una sola matrícula activa; lo garantiza la base de datos. Si
  ya está en otro salón, se rechaza la asignación: su profesor actual debe quitarlo primero.
- **Grado del estudiante.** Ya no es texto libre: sale del salón. La importación por Excel acepta
  la columna de grado, pero la ignora.
- **Grupos.** Son subconjuntos opcionales dentro del salón, por ejemplo para desafíos.
  - Se cierran junto con el año lectivo y quedan de solo lectura en el historial. No se
    reutilizan al año siguiente, porque un profesor puede tener salones distintos cada año.
  - Un grupo eliminado solo se desactiva.
- **Desafíos.** Son siempre de un solo salón; no hay desafíos entre salones.
  - Si no se eligen grupos, el salón completo compite como un solo equipo.
  - Un desafío sin terminar al cerrar el año pasa a "no completado", conservando los puntos ya
    otorgados.
- **No se borra nada con historial.** No se puede eliminar un profesor ni una organización que
  tengan salones.
- **Estudiante sin salón.** No puede practicar: se bloquean la práctica, la redención, la regla de
  tres y el diagnóstico. Ve un mensaje que le pide consultar a su profesor. El post-test no se
  bloquea, porque se retirará en una fase posterior.

### Catálogo y habilitación

- **Catálogo.** Muestra por defecto las lecciones del grado del salón. El profesor puede habilitar
  lecciones de otros grados, porque los salones no suelen estar parejos.
- **Habilitación.** Una lección queda habilitada hasta que el profesor la desactiva. Se pueden
  habilitar lecciones que todavía no tienen ejercicios, con un aviso.
- **Pantalla (fase 6a).** "Lecciones del salón" (`/teacher/salones/:id/lecciones`), separada de
  "Práctica de decimales" en el menú; con un solo salón activo, "Lecciones" va directo a él.
  - **Catálogo:** por defecto el grado del salón, agrupado por unidad, con botones para otros
    grados y "Ver solo las habilitadas". Cada lección muestra sus caminos y avisos ("Parcial",
    "Sin ejercicios todavía", "Se practica en decimales", "Prerrequisitos cambiados"); las
    excluidas aparecen sin interruptor y con el motivo.
  - **Panel de cada lección:** signo, dibujos para contar, pistas por nivel, prioridad y
    prerrequisitos de este año, explicados en lenguaje de docente. Si en la lección no se puede ocultar el
    signo o no hay dibujos que quitar, dice "No aplica" en vez de mostrar opciones sin efecto (`aplica_signo`
    y `aplica_iconos` en el catálogo, que salen del generador; en 21 de las 39 lecciones falta al menos una).
  - **Asignaciones** (pestaña que en la fase 6a se llamaba "Por estudiante"): asignar una lección
    (solo las que tienen ejercicios), cerrarla a mano, ver las cerradas recientemente y "Siempre
    con opciones" (el banco forzado).
- **Plan por trimestre (opcional).**
  - Habilita y deshabilita lecciones según la fecha.
  - El profesor siempre puede ajustar a mano.
  - El trimestre también sirve como corte para los informes.
  - No hay un plan de trimestres por defecto, porque no tenemos el plan oficial.
  - **Cómo funciona (fase 6b):** el profesor marca en qué trimestres va cada lección
    (`nucleo_plan_trimestre`). El plan depende solo del trimestre vigente y es idempotente: se
    aplica al abrir las pantallas del salón y cuando un estudiante entra a practicar, sin tareas
    programadas.
  - Un cambio a mano del profesor marca la lección con `ajuste_manual` y el plan no la toca hasta
    que el profesor pulse "Devolver al plan".
  - **Trimestre vigente:** el último que ya empezó; en vacaciones sigue el anterior. Se calcula
    con la fecha de Panamá (fase 7a): el último día de un trimestre lo es hasta la medianoche.

### Configuración por lección

| Control | Valores |
|---|---|
| Signo | siempre, nunca o al azar |
| Íconos | siempre, nunca o al azar |
| Pistas habilitadas | sí o no por nivel |
| Prioridad | de 1 a 3 lecciones a la vez |

- **Prioridad.** Las lecciones prioritarias se reparten la mitad de la sesión. Para un estudiante
  que ya domina una de ellas, la prioridad cede su espacio. Con 3 ya marcadas, la casilla se
  desactiva y el panel dice cuáles son; la API responde `MAX_PRIORITARIAS`.
- **Zona de extensión.** No se configura: siempre está activa.

### Prerrequisitos, refuerzo y asignación individual

- **Prerrequisitos.** El sistema los trae por defecto según el orden del programa, y el profesor
  puede editarlos (fase 6a).
  - Las ediciones son **por lección y por año lectivo** (`nucleo_prerrequisito_editado` marca la
    lección como editada, aunque quede sin prerrequisitos, y `nucleo_prerrequisito_anio` guarda
    los suyos). Recargar el currículo actualiza las lecciones que el profesor no tocó y nunca pisa
    las que editó. "Volver a los del programa" deshace la edición.
  - El reparto, la extensión y el refuerzo leen el grafo del año lectivo.
  - Un prerrequisito solo tiene que existir, estar incluido y no formar un ciclo; no se exige que
    sea de un grado igual o menor. Los ciclos se rechazan al guardar (`PRERREQUISITO_CICLO`) con
    un mensaje que nombra las lecciones; la pantalla todavía no los impide de antemano.
- **Zona de refuerzo automática** (inspirada en los Boosts de Zearn). Si el estudiante falla en
  un prerrequisito de una lección habilitada, se mezclan 1 o 2 problemas del prerrequisito por
  sesión. No habilita nada para el salón.
- **Si el problema persiste.** El profesor recibe un aviso concreto y puede **asignar la lección
  solo a ese estudiante**. La asignación individual se cierra sola cuando el estudiante domina la
  lección.

### Seguimiento (de lo general a lo particular)

1. **Panel principal (Avance).** Tabla del salón con dos vistas.
   - **Por lección:** barras por unidad con el porcentaje de estudiantes que domina cada lección;
     al tocar una, los estudiantes por estado (no iniciado, en progreso, dominado, en repaso).
   - **Por estudiante:** primero los que tienen alertas.
   - Se puede cortar por trimestre: quién practicó, el acierto y quién dominó cada lección en ese
     trimestre. El historial de dominio sale de los eventos `leccion_dominada` de
     `nucleo_experiencia`.
   - Usa un número fijo de consultas, sin importar cuántos estudiantes haya.
2. **Alertas.** Quién está atascado y quién sobresale, siempre indicando la lección y el
   estudiante. El núcleo tiene sus propias alertas; las de decimales (`EXCELENCIA` y
   `DIFICULTAD_PERSISTENTE` por operación) siguen igual, en otra sección de la página de alertas.
   - **Dificultad:** la lección va por debajo de `nucleo.alerta_dificultad_umbral` (60 %) con al
     menos 10 problemas, y el refuerzo no basta (ya recibió 4 problemas de refuerzo en los últimos
     14 días) o no hay refuerzo posible. Desde la alerta se asigna el prerrequisito solo a ese estudiante; después
     la alerta dice "Ya le asignaste…".
   - **Excelencia:** al menos 80 % en los últimos problemas de extensión, con un mínimo de 5.
     Desde la alerta se habilita la lección para el salón.
   - **Va detrás del salón:** cuando al menos el 70 % del salón domina una lección que él no, con
     un mínimo de 5 estudiantes. La comparación con el salón solo sirve para alertar, nunca para
     decidir la práctica.
   - Se calculan al vuelo; solo se guarda lo que el profesor oculta (`nucleo_alerta_oculta`), por
     14 días. Todos los umbrales son claves `nucleo.alerta_*`.
3. **Ficha del estudiante.** Pantalla aparte (`/teacher/salones/:id/estudiantes/:eid`) con el
   dominio por camino y por lección, el uso de pistas, los errores más frecuentes con nombres para docentes (nunca
   el código interno), sesiones recientes, asignaciones, ajustes y un resumen de sus años
   lectivos anteriores. La ficha de decimales sigue aparte, con un enlace desde esta.
   - **Uso de pistas (fase 8d).** Cada lección muestra cuántos problemas terminados usaron alguna pista
     ("7 de 13") y cuántos llegaron a la pista 3. Cuenta el año lectivo o el trimestre elegido, con extensión
     y refuerzo, sin el diagnóstico. No genera alertas ni cambia el dominio.

---

## 3. Flujo del estudiante

### Avance

- **Lo decide el sistema.** Orden de criterios: prioridad del profesor, debilidad, novedad, orden
  curricular y repaso. Como quedó implementado en la fase 3 (`backend/app/nucleo/reparto.py`):
  1. Las lecciones prioritarias reciben la mitad de la sesión y ceden su espacio si el estudiante
     ya las domina.
  2. Siguen el refuerzo y la extensión, con 2 problemas cada uno.
  3. El resto va, en orden, a las lecciones más débiles, a una lección nueva y al repaso, que
     siempre conserva un lugar.
  4. La sesión nunca empieza con un problema de extensión o de refuerzo.
  5. Si no queda nada pendiente, se practican las lecciones dominadas que hace más tiempo que no
     se ven.
- **Lecciones nuevas.** Entran solo cuando sus prerrequisitos que también están habilitados ya
  están dominados. Un prerrequisito que el profesor no habilitó no bloquea.
- **Zona de extensión.**
  - Va a las lecciones siguientes en el grafo de una lección habilitada que el estudiante ya
    domina: 1 o 2 problemas por sesión.
  - Ese progreso se registra aparte, y fallar ahí no baja al estudiante.
  - Si acierta de forma sostenida, el profesor recibe un aviso de excelencia que sugiere habilitar
    esa lección (fase 6).
  - Tras 2 fallos, la extensión se pausa 7 días, sin aviso.
- **Zona de refuerzo.**
  - Se activa cuando una lección en progreso tiene menos de 60 % con al menos 5 problemas.
  - Va a sus prerrequisitos directos no dominados que no están habilitados, y esos problemas
    cuentan para el dominio del prerrequisito.
- **Sesión a medias (fase 4).** Igual que en el sistema de decimales: si el estudiante sale a mitad
  de la práctica, al volver la retoma en el mismo problema, o la descarta.
  - El dashboard muestra "Tienes una práctica a medias" con "Continuar" y "Descartar".
  - Al descartarla, la sesión queda `abandonada`: el problema pendiente no cuenta para el dominio
    ni da experiencia, y los intentos ya hechos quedan registrados.
  - Recargar la página durante la práctica retoma la sesión sin preguntar (fase 5b: la página
    marca su entrada del historial). El aviso queda para cuando se entra desde el dashboard con
    una sesión abierta.
- **Pistas en pantalla (fase 8d).** El botón "Pista" va junto a "Comprobar", con otro color y menos peso.
  - **Orden.** Cada toque muestra el siguiente nivel habilitado y se saltan los que el profesor apagó. Si
    apagó todos, no hay botón. Al ver la última, dice "No hay más pistas". El backend exige el mismo orden.
  - **Releer.** La pista queda en una franja de la página, sin tapar nada. Se lee una a la vez y los números
    1, 2 y 3 vuelven a las anteriores: con las tres a la vez, los problemas altos no cabían en la tablet
    acostada. Volver a pedir una vista no cobra ni cuenta otra vez, aunque el profesor la apague después.
  - **Pista 3.** Antes de mostrarla avisa que ese problema no cuenta para dominar la lección, y su costo si
    lo tiene (`nucleo.costo_pista_nivel_3`, hoy 0). El niño puede decir que no. Si no le alcanza el saldo, lo
    dice y puede seguir. El cobro y el registro de la pista se guardan juntos: dos toques cobran una vez.
  - **Retomar.** `siguiente` devuelve `pistas_vistas` y `costo_pista_3`. Los textos se recalculan del
    problema guardado, así que no hizo falta migración.
  - **Voz.** Cada pista tiene su botón de escuchar. Suena un solo audio a la vez y nada empieza solo.
  - No hay pistas en el diagnóstico ni con el problema terminado. Sí después de un intento incorrecto.
  - **Textos.** Una prueba recorre las 39 lecciones: tres textos distintos, sin la respuesta y sin nombrar
    un dibujo que no está en pantalla.
- **Entrada mientras conviven los dos sistemas.** `GET /api/nucleo/estado` dice si el estudiante
  practica en el núcleo (su salón tiene lecciones habilitadas). En ese caso "Practicar" lleva a
  `/student/nucleo` y se ocultan los avisos de diagnóstico y post-test de decimales; si no, sigue
  la práctica de decimales. Sin salón, el núcleo no está disponible.

### Diagnóstico inicial

- **Cuándo se hace (fase 7a):** al entrar a practicar en el núcleo, si el estudiante no tiene
  ninguna práctica en el núcleo ni un diagnóstico previo, o cuando el profesor lo pide. Lo ya
  confirmado no se vuelve a probar. Para el núcleo reemplaza al diagnóstico de decimales, que
  sigue igual para quien practica decimales.
- **Cómo funciona:** recorre el grafo de prerrequisitos del año lectivo de forma adaptativa.
  - Empieza por las lecciones más avanzadas que habilitó el profesor.
  - Si el estudiante acierta, se dan por sabidas las anteriores.
  - Si falla, retrocede por el grafo.
  - Si una lección queda empatada, un problema más la decide; si el desempate no cabe en el
    tope, la lección queda sin decidir y la descubre la práctica.
  - El estado se recalcula a partir de las respuestas guardadas, así que retomarlo no necesita
    nada aparte. Está en `backend/app/nucleo/diagnostico.py`.
- **Duración:** alrededor de 10 minutos, con tope de problemas y de tiempo. Los valores son
  claves `nucleo.diagnostico_*` y hay que ajustarlos midiendo cuánto tardan los niños, que también
  tienen que interpretar las figuras. En la verificación, un recorrido terminó por el tope: 15
  problemas en 8,7 minutos.
- **Con 2.º completo (fase 8c).** Simulación de 400 estudiantes por fila (`scripts/simular_diagnostico.py`).
  Supone 10 % de descuidos, 20 % de aciertos al azar y 50, 35 y 25 segundos por problema para los perfiles
  flojo, medio y avanzado. Lecciones sin decidir, en promedio:

  | Lecciones habilitadas | Tope | Flojo | Medio | Avanzado |
  |---|---|---|---|---|
  | U1 a U4 de 2.º (12) | 16 problemas, 12 min | 1,0 | 1,4 | 0,8 |
  | 2.º sin multiplicación (14) | 16 problemas, 12 min | 1,9 | 3,0 | 1,9 |
  | 2.º completo (18) | 16 problemas, 12 min | 4,6 | 6,5 | 3,5 |
  | 2.º completo (18) | 20 problemas, 15 min | 2,7 | 4,2 | 1,6 |
  | 2.º completo (18) | 24 problemas, 18 min | 1,6 | 2,3 | 0,6 |
  | 1.º y 2.º (39) | 16 problemas, 12 min | 9,9 | 18,4 | 10,7 |

  - Recomendación: dejar el tope como está. Una lección sin decidir solo empieza "sin empezar" y la práctica
    la descubre. Si el salón habilita por trimestre, el diagnóstico decide casi todo.
- **Pantalla:** la misma del núcleo, con un mensaje inicial amable y voz. No hay pistas, ni
  conteo "3 de 10", ni corrección: después de cada problema, acierte o falle, aparece "¡Gracias!
  Vamos con otro". Hay una barra de avance sin números. Si el niño sale a mitad, el dashboard dice
  "Seguimos donde quedamos" y solo ofrece continuar, no descartar.
- **Valor del resultado:** el dominio que marca es **provisional**, y la práctica lo confirma o lo
  retira con la regla absoluta.
  - Los problemas del diagnóstico quedan registrados, pero no cuentan para el dominio ni para los
    errores frecuentes de la ficha.
  - Si un diagnóstico repetido da por no sabida una lección provisional, se retira.
  - En el reparto, una lección provisional desbloquea a las siguientes y, si es prioritaria, cede
    su espacio; pero no abre la zona de extensión hasta confirmarse.
- **Lo que ve el profesor:** "Por confirmar" en el avance y en la ficha, aparte de "dominan" y sin
  alertas; la etiqueta "Diagnóstico pendiente" o "en curso"; y en la ficha, la sección del
  diagnóstico con lo que dio por sabido y lo que no, y las acciones Repetir, Cerrar con lo
  obtenido y Cancelar. Un provisional retirado se muestra de forma neutra.
  - "Diagnóstico pendiente" aparece también para quien nunca entró, si su salón tiene lecciones
    habilitadas (fase 7b).
- **Post-test:** se retira, porque solo existía para medir el efecto del sistema en la
  validación de la versión anterior.

### Motivación

Implementada en la fase 7b (`backend/app/nucleo/motivacion.py` para la lógica pura y
`backend/app/nucleo/servicios/motivacion.py` con la base de datos). Aplica a quien practica en el
núcleo; en decimales todo sigue igual.

- **Mapa del camino** (`/student/camino`, "Mi camino").
  - Las lecciones son paradas agrupadas por unidad: las dominadas encendidas con estrella, la
    siguiente con "¡Vas aquí!", las de dominio provisional con borde punteado y "?", y las demás
    tenues.
  - Va decorado según el tema narrativo con dibujos propios en SVG.
  - Al elegir una parada se ve su avance hacia el dominio.
- **Medallas.** Hay tres tipos, en la tabla `nucleo_medalla`:
  - por lección dominada;
  - por unidad completa;
  - por hito del camino en el grado: bronce, plata y oro al 25, 50 y 100 % de sus lecciones
    (claves `nucleo.medalla_hito_*`).
  - Se ganan una sola vez, aunque la lección vuelva a "en progreso". Quien dominó lecciones antes
    de la fase 7b las recibe al abrir el medallero.
  - Para el núcleo reemplazan a las medallas de nivel por operación.
- **Nivel de jugador.** Es una recompensa de gamificación, distinta del dominio: no decide qué
  problemas recibe el estudiante.
  - Se calcula sumando la **experiencia** ya registrada en los eventos, sin columna aparte, así que
    nunca baja aunque una lección vuelva a "en progreso".
  - Experiencia: 1 por problema terminado y 2 por acierto al primer intento (también con la pista
    de nivel 3), más el bono por dominar.
  - **Bono por dominar:** 50 la primera vez. Si la vuelve a dominar tras un repaso fallido, recibe el
    20 % (`nucleo.xp_bono_recuperada`) y la celebración "¡La recuperaste!". El dominio provisional
    del diagnóstico no da bono; lo da cuando la práctica lo confirma.
  - **Fórmula:** pasar del nivel n al n+1 cuesta `nivel_base + nivel_incremento·(n−1)`, hoy 60·n.
    Se calibró con una simulación que usa el reparto y la regla de dominio reales sobre las 21
    lecciones de 1.º, con 3 sesiones de 10 problemas por semana: sube cerca de un nivel por
    semana durante cinco semanas, después más despacio, y llega al nivel 12 al final del año. Con
    40·n llegaba al nivel 3 en la primera semana.
  - La experiencia es un contador aparte del saldo de puntos. `puntos_totales` es el saldo y baja
    al comprar en la tienda.
- **Tienda.** Para el núcleo, el requisito viejo r (1 a 5) se compara con el nivel de jugador
  reescalado a `1 + 3·(r − 1)`: 1, 4, 7, 10 y 13. El 13 se alcanza cerca del final del año, como
  antes el 5. Comprar resta saldo y no toca la experiencia.
- **Barras de progreso.** Nunca durante la práctica.
  - **Avance de cada camino:** lecciones dominadas sobre el total del camino.
  - **Avance hacia el dominio de cada lección:** 10 casillas con los últimos problemas y la meta
    de 8 marcada. Un problema sin acierto deja la casilla vacía, sin rojo ni restas visibles, para
    que el retroceso no parezca un castigo.
  - **Experiencia hacia el siguiente nivel:** en el dashboard, en "Mi camino" y en el resumen de
    la sesión.
- **Durante el problema.**
  - No hay efectos ni sonidos.
  - La narrativa aparece solo en el enunciado y en los íconos.
  - Las celebraciones (lección dominada o recuperada, medalla y subida de nivel) van entre
    problemas y en el resumen final de la sesión.
  - Un intento incorrecto solo marca el hueco en naranja y dice cuántos intentos quedan. La
    solución se muestra entre problemas, al agotar los intentos.
  - Se muestra el contador "3 de 10", sin barra de progreso.
- **Saldo de puntos (fase 8a, pregunta 16).** La práctica del núcleo da saldo para la tienda igual que
  la experiencia de práctica: 1 por problema terminado y 2 más por acierto al primer intento
  (`nucleo.saldo_practica` y `nucleo.saldo_acierto`). El bono por dominar es solo para el nivel, y el
  diagnóstico no da saldo. Hay una transacción por problema terminado. Los puntos ganados se muestran
  entre problemas y en el resumen de la sesión.

### Funciones de IA

- **1.º y 2.º grado.**
  - No hay análisis posterior a la práctica (R1). Los mensajes motivacionales son textos fijos
    que cambian cada día, sin DeepSeek (fase 7b).
  - Los enunciados se generan con **plantillas**, sin DeepSeek: así el ícono y la cantidad salen
    del mismo dato que el problema.
- **Desde 3.º:** vuelven las funciones de IA.

### Registro de eventos por intento

- **Desde el principio:** qué opción eligió, si cambió de opción antes de confirmar, cuánto tardó
  y si usó la lectura en voz alta.
  - Eventos que envía la pantalla con cada intento: `opcion_elegida`, `cambio_opcion`, `voz`, las
    anotaciones de las columnas (`llevada` y `prestamo`) y,
    en la forma de ordenar, `orden_cambiado`. Cada uno lleva `ms` contado desde que se mostró el
    problema.
  - `tiempo_ms` se cuenta desde que empezó el intento: el primero, al mostrarse el problema; los
    siguientes, al recibir la corrección del anterior.
  - Si el envío falla, los eventos se conservan para el siguiente envío.
- **Más adelante,** en los grados que usan cuadrículas: el estado de la cuadrícula, al estilo de
  Graspable Math. Permitiría saber en qué columna se equivocó el estudiante.

---

## 4. Forma de trabajo

### Conservar la versión archivada

- **Rama y carpeta.** La rama `tesis` está creada desde la etiqueta `v1.0-tesis` (commit
  `a027809`) y abierta con `git worktree` en `Cap 4/Proyecto-tesis`. La rama existe solo en local;
  la etiqueta sí está en el remoto.
- **La carpeta actual no se mueve,** porque de su ruta dependen las sesiones de Claude y su
  memoria. Sigue en `master` para el desarrollo nuevo.
- **Bases de datos locales.** Viven en PostgreSQL 14 de Homebrew, no en Docker: `sti_db`
  (desarrollo), `sti_tesis` (copia archivada, con datos sembrados) y `sti_test` (pruebas). El
  contenedor Docker `sti-postgres` no se usa y su volumen está vacío; si se enciende, choca con
  Homebrew en el puerto 5432. Las dos copias del código usan los mismos puertos 8000 y 5173, así
  que no se ejecutan a la vez.
- **Datos de la validación.** El Excel es el único respaldo. Una demostración en vivo se hace con
  datos sembrados.

### Cómo se construye

- **Base de datos.** El sistema nuevo empieza con la base vacía, sin migrar datos de la versión anterior.
- **Opción (a).** El núcleo genérico se construye **en paralelo**, en `master`, en módulos
  propios. Los decimales siguen funcionando hasta que se pasen al núcleo.

### Fases

| Fase | Contenido |
|---|---|
| 0. Preparación ✅ | Rama `tesis` con worktree, pruebas sobre PostgreSQL e integración continua mínima. Terminada en el commit `a9a85cb` |
| 1. Organización ✅ | Salón fijo, año lectivo, trimestres, grado del estudiante, grupos dentro del salón. Terminada en el commit `20bb519` |
| 2. Currículo como datos ✅ | Catálogo de lecciones y grafo de prerrequisitos por defecto (completo para 1.º y 2.º) |
| 3. Núcleo de práctica ✅ | Paquete `backend/app/nucleo/`, tablas `nucleo_*` y API `/api/nucleo`. Expresión con huecos tipados, interfaz de generador de lección, dominio, reparto con prioridad, extensión, refuerzo y registro de eventos |
| 4. Pantalla genérica ✅ | Página `/student/nucleo`: huecos, banco arrastrable, teclado, ordenar, íconos agrupados en decenas, voz, sesión a medias y dos columnas en horizontal. Verificada en el navegador; falta probarla en una tablet real |
| 5a. Suma y resta de 1.º ✅ | 11 generadores (U3, U5, U7), reglas de error por familias, plantillas de enunciado con tema y semirrecta. La forma en columnas de U7 L1 y L2 llegó en la 8a |
| 5b. Números de 1.º ✅ | 10 generadores (U2, U4, U6), reglas de numeración, semirrecta para leer y ubicar, errores al ordenar y recarga que retoma la práctica. Capturas de toda la fase 5 con tema para el docente |
| 6a. Preparar el salón ✅ | Catálogo, habilitación, configuración por lección, prioridad, asignación individual, banco forzado y prerrequisitos editables por año lectivo |
| 6b. Seguimiento ✅ | Avance del salón por lección y por estudiante con corte por trimestre, alertas por lección (dificultad, excelencia, va detrás del salón), ficha del estudiante con historial y plan por trimestre con ajuste manual |
| 7a. Entrada ✅ | Fechas de Panamá en todo el sistema y diagnóstico inicial adaptativo con dominio provisional |
| 7b. Motivación ✅ | Nivel de jugador por experiencia, bono por dominar, medallas por lección, unidad e hito, mapa del camino con tema, barras de progreso, celebraciones, tienda con nivel reescalado y "Comprobar" siempre visible en tablet vertical |
| 8a. Números hasta 999 y suma llevando ✅ | 7 generadores de 2.º (U1 L1, L2, L4, L5 y U2 L1 a L3), reglas de valor posicional y de llevar, forma en columnas (también en 1.º U7 L1 y L2), bloques de base diez, plantillas hasta 999 y saldo de puntos |
| 8b. Resta, cinta, longitudes y secuencias ✅ | 7 generadores nuevos de 2.º (U1 L3, U4 L1 a L4, U6 L2 y U9 L2) y saltos de 3 cifras en U1 L5; reglas de pedir prestado, préstamos en las columnas, gráfica de cinta, banco de cantidades y primer camino de secuencias |
| 8c. Multiplicación ✅ | 4 generadores (U5 L1 y L2, U7 L1 y L2), con lo que 2.º queda completo; reglas y pistas de multiplicación, reparto equilibrado de las tablas, grupos, arreglos y tira, par o impar, y simulación del diagnóstico |
| 8d. Pistas y signo oculto ✅ | Pistas en la pantalla del estudiante, en orden, con voz, aviso antes de la tercera y al retomar; revisión de los textos de las 39 lecciones; sumas mezcladas en el signo oculto de la multiplicación |
| 9. Lo que sigue | Plan para 3.º a 6.º y para pasar los decimales al núcleo (solo plan) |

### Pruebas

- **Por generador de lección:** pruebas con muchos problemas aleatorios. Comprueban que la
  respuesta correcta es correcta, que hay entre 3 y 4 opciones distintas y solo una correcta, y
  que los números están dentro del rango de la lección.
- **Por regla de negocio:** pruebas unitarias del dominio, el reparto, la extensión, el refuerzo y
  el cierre automático de la asignación individual.
- **Estado tras la fase 8d:** 1109 pruebas de backend, **solo en PostgreSQL** (SQLite se quitó de
  las pruebas, de la integración continua y de las dependencias), y 316 de frontend. Una prueba parametrizada recorre los 21 generadores de 1.º con muchos
  problemas aleatorios en cerca de 1,4 s. La cantidad y el teclado ya se prueban
  completos con las longitudes (2.º U6 L2); la fracción solo tiene pruebas de Vitest hasta que un
  generador la produzca. El
  workflow `.github/workflows/pruebas.yml` las ejecuta en cada push y pull request a `master`.

### Riesgos

- **Un núcleo con la forma de primer grado.** Se mitiga revisando cada decisión contra decimales y
  fracciones.
- **Crecimiento del alcance.** Primero y segundo grado ya suman unas 40 lecciones.
- **Sin prueba con niños hasta el final.** Por eso los parámetros son configurables. Un docente de
  primaria conocido revisará capturas o un video al terminar la fase 5. El piloto en una escuela
  se hará con el sistema terminado.
- **Cuentas y administración por escuela** siguen sin definir.
- ~~**Fechas en UTC.**~~ Resuelto en la fase 7a. La base guarda UTC sin zona, la API manda las
  horas con "Z" y todo lo que depende del día (dominio, repaso, trimestre vigente, racha,
  "resueltos hoy", caché diaria de mensajes, fechas límite de desafíos) usa la fecha de Panamá
  desde `backend/app/core/tiempo.py` (`ZONA_HORARIA`). El frontend muestra las fechas con
  `lib/fechas.ts`. Una prueba falla si un esquema vuelve a mandar horas sin zona.
  `STI_RELOJ_FIJO` fija la hora para probar, y no funciona en producción.

---

## 5. Preguntas abiertas

1. **Cuentas y administración por escuela.**
   - Hoy hay un único administrador global con contraseña compartida (`ADMIN_PASSWORD`), y su
     token no está ligado a ninguna organización.
   - Falta averiguar cómo funcionan los correos institucionales de MEDUCA.
   - Falta decidir si conviene importar la matrícula exportada desde MEREB. Es una plataforma
     privada, así que no todas las escuelas la usan.
2. **Estudiantes de 3.º en adelante con el banco forzado.** ¿Reciben las funciones de IA, se las
   leemos en voz alta o se omiten?
3. ~~**Base de datos de la validación.**~~ Cerrada: no existe en Docker; la demostración usa el
   seed.
4. **Valores de los parámetros.** Hay que validarlos con especialistas o con MEDUCA: criterio de
   dominio, tiempo para mandar a repaso, duración del diagnóstico, cuántos problemas de extensión
   y refuerzo se mezclan, y cuándo salta el aviso de refuerzo.
5. ~~**Lecciones que enseñan una estrategia.**~~ Resuelta en la fase 5a con la forma de pasos de
   Panamáticas: `9 + 4 = 10 + _ = _` y `13 − 9 = _ + 3 = _`, en el 50 % de los problemas de U5 L1,
   L2 y L3; el resto pide solo el resultado.
6. **Proporción del modo "al azar"** del signo y de los íconos.
7. **Revisar los PDF de Panamáticas,** poco a poco, como referencia para las plantillas de
   enunciados.
8. **Programa oficial por trimestre.** Si se consigue el de MEDUCA, serviría para las sugerencias
   de habilitación.
9. **Desafíos con varios grupos.** Hoy, cuando el primer equipo completa un desafío, el desafío
   entero pasa a "completado" y los demás equipos dejan de sumar. ¿Debería seguir abierto hasta
   la fecha límite para que los demás equipos también puedan completarlo?
10. **Traslado de un estudiante.** Si su profesor actual no lo quita del salón, nadie más puede
    asignarlo. ¿Debería poder hacerlo el administrador?
11. ~~**Prerrequisitos de la gráfica de cinta**~~ (2.º U4 L4). Resuelta en la fase 8b: el libro usa
    totales de hasta 20, así que depende de sumar y restar hasta 20 (1.º U5 L2 y L3).
12. **Medidas de volumen** (6.º U6 L4). Quedó excluida como cálculo sobre figuras, pero si es
    conversión de unidades debería incluirse como parcial, igual que las de superficie.
13. **Grafo de prerrequisitos de 3.º a 6.º.** Pendiente; hace falta antes de construir esos grados.
14. ~~**Tienda y nivel de jugador.**~~ Resuelta en la fase 7b: para el núcleo, el requisito se
    compara con el nivel de jugador reescalado (1, 4, 7, 10 y 13).
15. ~~**Bono por dominar una lección.**~~ Resuelta en la fase 7b: completo la primera vez y 20 %
    al recuperarla después de un repaso fallido.
16. ~~**Saldo de puntos en el núcleo.**~~ Resuelta en la fase 8a: lo mismo que la experiencia de
    práctica (1 por problema terminado y 2 por acierto), sin el bono por dominar.
17. ~~**Prerrequisitos de sumar llevando**~~ (2.º U2 L1). Resuelta en la fase 8b: depende también de
    2.º U1 L1 (el número 100), porque llega a totales de 198.
18. ~~**2.º U1 L3.**~~ Resuelta en la fase 8b: es numérica (10 decenas son 100, sumar decenas y centenas
    completas) y se incluye.
19. **Configuración por tabla.** ¿Debería el profesor poder elegir qué tablas se practican en 2.º U5 L2 y U7
    L1? El sistema las reparte solo; no se construyó nada.
20. ~~**Signo oculto en multiplicación.**~~ Resuelta en la fase 8d: cerca de un tercio son sumas.
21. **Tope del diagnóstico.** Si un profesor habilita todo 2.º de una vez, quedan entre 3 y 7 lecciones sin
    decidir. ¿Se sube a 20 problemas y 15 minutos? Falta medir cuánto tardan los niños.
22. ~~**Pistas en pantalla.**~~ Resuelta en la fase 8d (sección 3, "Avance").
23. ~~**Uso de las pistas para el profesor.**~~ Resuelta en la fase 8d (sección 2, "Seguimiento", ficha del
    estudiante).

---

## Fuentes consultadas

- [Khan Academy Kids: Prototyping Playful and Nimble Pre-K Assessments](https://blog.khanacademy.org/prototyping-playful-and-nimble-pre-k-assessments/)
- [Zearn: Tower Alerts Report](https://help.zearn.org/hc/en-us/articles/236239748)
- [Zearn: Boosts](https://help.zearn.org/hc/en-us/articles/1500003390061)
- [EdWeek: A personal nudge can get teachers to use student data in smart ways](https://edweek.org/teaching-learning/a-personal-nudge-can-get-teachers-to-use-student-data-in-smart-ways/2025/06)
- [IXL Diagnostic Action Plan Guide](https://ca.ixl.com/materials/diagnostic/IXL_Diagnostic_Action_Plan_Guide.pdf)
- [Khan Academy: What types of content can I assign to my students?](https://support.khanacademy.org/hc/de/articles/18564282990861)
- [Graspable Math Activities](https://sites.google.com/view/gmactivities/overview/what-is-gma)
- [MEREB (BS Educativo)](https://bseducativo.com/mrbroot/Mrbindex.aspx)
