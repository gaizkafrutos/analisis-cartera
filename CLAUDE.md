# CLAUDE.md — Radiografía de cartera

## Qué es
Aplicación web informativa para inversores particulares en España que gestionan su propia
cartera de ETFs UCITS (divisa base EUR). Responde a "¿qué tengo realmente?": exposición,
concentración tras look-through, solapamiento, costes y riesgo histórico, con un resumen en
lenguaje claro.

**No** predice mercados, **no** recomienda operaciones ni productos. Es informativa (MiFID II):
cada resultado lleva un aviso visible de que no es asesoramiento.

Proyecto personal con dos fines: aprender finanzas de inversión y servir de muestra pública
(GitHub + LinkedIn) de análisis de datos, producto e IA.

**Alcance del MVP: solo ETFs.** Los fondos indexados no cotizados (muy usados en España por el
régimen de traspasos) quedan fuera; el README debe decirlo con claridad.

## Cómo trabajamos (obligatorio)
- El autor es estudiante de Computación e IA con poca base financiera. Objetivo: entender, no
  solo que funcione.
- **Antes de implementar cada métrica**: explicar en pocas líneas qué mide, cómo se calcula,
  qué decisión ayuda a tomar y sus trampas habituales. Después, implementar.
- Cada concepto explicado se añade o actualiza en `docs/GLOSARIO.md`.
- Si una petición contiene un error de concepto financiero, corregirlo explícitamente antes de
  seguir.
- Motor primero, pero con una pantalla mínima de Streamlit en cuanto funcione la primera métrica
  (costes), para ver el flujo completo pronto y tener material visual de avance.
- No avanzar al siguiente paso del plan sin acuerdo del autor.

## Orden de construcción
Estado: **v1 cerrada el 7-nov-2026** (pasos 0 a 13 y fases de cierre 1–4: demo por defecto, subida
de ficheros, otras gestoras, mejoras y publicación; ver AUDITORIA.md, sección 7). Repositorio
público; la web pública (https://radiografia-cartera.streamlit.app, `app/demo.py`) sirve solo la
demo sintética y la subida de tus ficheros; con datos reales, solo local. Cualquier trabajo nuevo
es posterior a la v1 y se acuerda antes con el autor.

0. **Licencias y disponibilidad de fuentes** (antes de cualquier commit con datos reales):
   - Revisar términos de Yahoo/yfinance, iShares (BlackRock), Vanguard, BCE y Kenneth French:
     ¿se pueden mostrar sus datos (en bruto o agregados) en una web pública?
   - Verificar si Vanguard publica posiciones de sus ETFs UCITS en formato descargable.
   - Decidir cómo obtiene los datos la app desplegada (ver "Datos en el despliegue").
   - Resultado en `docs/FUENTES_Y_LICENCIAS.md`.
1. Esqueleto: `pyproject`, `uv`, `ruff`, `pytest`, CI, `.gitignore`, glosario vacío.
2. Entrada de cartera: CSV/formulario, validación de ISIN (dígito de control), importes → pesos.
3. Universo inicial de ~15 ETFs de **iShares** (metadatos transcritos con fuente y fecha).
4. **Costes**: TER ponderado y coste anual en €.
5. **Pantalla mínima de Streamlit**: subir cartera → costes. Solo presentación.
6. Ingesta de posiciones de iShares + validación contra los desgloses publicados por la gestora.
7. Look-through, exposiciones (geografía, sector, divisa), concentración, solapamiento.
8. Rentabilidades en EUR a partir del NAV histórico de iShares convertido con tipos del BCE,
   validadas contra la hoja `Performance Returns` del propio gestor.
9. Riesgo: volatilidad, máxima caída, VaR histórico; después beta y alpha con intervalo.
10. Resumen en lenguaje claro (plantillas) y avisos.
11. Interfaz completa con flujo guiado, revisada en móvil.
12. Tres carteras de ejemplo de extremo a extremo (concentrada, global, solapada), README con
    capturas/GIF, despliegue.
13. `AUDITORIA.md`.

Ampliaciones condicionadas: Vanguard solo si el paso 0 confirma posiciones descargables; otras
gestoras (Xtrackers, Amundi) solo si sus ficheros son usables. Universo hasta 50-100 ETFs cuando
el flujo con 15 funcione.

## Fases del producto
1. **MVP (en curso)**: lo anterior.
2. Escenarios condicionales con rangos de incertidumbre (nunca una cifra única).
3. Backtest en crisis (2000-02, 2008, 2020, 2022) con índices o factores proxy.
4. Informe PDF.

No implementar 2-4 todavía, pero no cerrar puertas (ver "Puntos de extensión").

## Arquitectura
```
fuentes externas ──► scripts/ (ingesta) ──► snapshots normalizados con fecha (fuera de git)
                                                         │
                       src/radiografia/                  ▼
   domain/      modelos (pydantic): Portfolio, Position, Fund, MetricResult, AnalysisReport;
                ISIN; UniverseIndex
   input/       lectura y validación de la cartera del usuario (CSV/formulario), pura, sin I/O
   data/        adaptadores por fuente + repositorio que lee snapshots
   analytics/   cálculos puros (pandas/numpy), sin I/O
   reporting/   textos, explicaciones, avisos y resumen en lenguaje claro
   service.py   analyze(portfolio) -> AnalysisReport   ← único punto de entrada
   factsheets/  reservado para el TFG (ver "TFG"); la v1 no lo importa
                                                         │
   app/ (Streamlit) ── solo presentación ────────────────┘   (futuro: FastAPI llama a service.py)
   app/streamlit_app.py  entrada: recarga, cabecera y página abierta
   app/navigation.py     lista de páginas (hoy dos, sin menú)
   app/views/            páginas completas, una por módulo (análisis, acerca de)
   app/sections/         piezas de la página de análisis, una por módulo
   app/demo.py: la misma app sobre data/demo/ (datos sintéticos de scripts/build_demo.py)
```

### Organización de `app/`
- **Página nueva**: un módulo en `app/views/` con una función `show()`, registrado en
  `app/navigation.py` (`st.navigation`, sin menú visible). No usar el nombre `app/pages/`: Streamlit
  lo convierte en un menú.
- **Sección nueva del análisis**: un módulo en `app/sections/`, llamado desde `views/analysis.py`.
- Piezas comunes: `theme.py` (tintas y rótulos), `charts.py` (gráficos), `blocks.py` (tarjetas,
  «cómo se calcula», no disponible), `sheet.py` (cabecera), `session.py` (elecciones de la sesión),
  `analysis_cache.py` (qué se guarda entre clics).
- `streamlit_app.py` solo puede importar `refresh_if_changed` antes de llamarla: al desplegar, en
  memoria sigue la versión anterior del paquete y cualquier otro nombre puede no existir todavía
  (`tests/unit/test_reload.py` lo comprueba).

### Reglas de arquitectura
- **La interfaz no contiene lógica de análisis.** `app/` solo llama a `service.analyze()` y pinta
  el `AnalysisReport`. Si en `app/` aparece un cálculo, se mueve al motor. Esto vale también
  para la pantalla mínima del paso 5.
- `analytics/` son funciones puras: entran DataFrames/modelos, salen resultados. Sin red, sin
  ficheros, sin Streamlit. Esto es lo que se testea.
- `AnalysisReport` es serializable a JSON (pydantic) para poder exponerlo por FastAPI o generar
  un PDF (fase 4) sin tocar el motor.
- Cada métrica devuelve un `MetricResult` con: valor, unidad, intervalo de incertidumbre
  (opcional), ventana temporal y nº de observaciones, **cobertura** (% de la cartera con datos
  para ese cálculo y % "no cubierto" con motivo), avisos/limitaciones y la clave de su
  explicación.
- Los textos para el usuario (explicación de una línea, metodología, limitaciones) viven en un
  único sitio en `reporting/` y se reutilizan en UI y documentación.
- El acceso a datos va a través de snapshots normalizados (`data/snapshots.py`): cada fuente es
  un script de `scripts/` que escribe ese formato, y el motor solo lee snapshots. Así se cambia
  de fuente según lo que permitan las licencias. `HoldingsSource` (`data/sources/
  holdings_source.py`) es la interfaz de los ficheros de posiciones: un lector por gestora,
  registrados en `data/sources/registry.py`, que convierten su fichero a las columnas comunes.
  `PriceSource` no existe todavía: crearla cuando haya una segunda fuente de precios.
- El universo se lee de `data/reference/universe.csv` y `listings.csv` (iShares, generados por
  `scripts/build_universe.py`) más `universe_manual.csv` y `listings_manual.csv` (otras
  gestoras, transcritos a mano de su ficha con URL y fecha).
- Qué datos usa el motor lo decide `data/datasets.py`: rutas, universo, ejemplos e índice de
  referencia de `real`, `demo`, `public` (modo SEC) y `upload` (ficheros del usuario, en
  memoria). Por defecto, `RADIOGRAFIA_DATA` si existe; si no, `real` con snapshot local y `demo`
  sin él. En la app, cada sesión cambia de datos con el selector «¿Con qué datos?»; el servicio
  recibe el conjunto elegido (`source`). Los textos sobre los datos (referencia, fuentes, avisos)
  están en `reporting/texts.py`, `DATASET_TEXTS`.

## TFG: dónde irá cada pieza
El TFG amplía la app con la lectura de informes mensuales de fondos de gestión activa (PDF).
**No está empezado**: solo existen los sitios. La tabla es la propuesta de partida; cada pieza se
acuerda con el autor antes de hacerla.

| Pieza | Motor (`src/radiografia/`) | Interfaz (`app/`) |
|---|---|---|
| Leer el PDF y extraer sus datos | `factsheets/reading.py`, `factsheets/extraction.py` | `views/informe.py` («Lee tu informe») |
| Modelo local ajustado con QLoRA | `factsheets/model.py`: solo lo llama; detrás de una interfaz | ninguna |
| Reglas verificables sobre lo extraído | `factsheets/rules.py`: funciones puras, como `analytics/` | dentro de «Lee tu informe» |
| Búsqueda por ISIN | `factsheets/catalogue.py`; el ISIN se valida con `domain/` | `sections/`, dentro de su página |
| Chatbot RAG | `factsheets/chat.py` (recuperación y respuesta con cita) | `views/chat.py` |
| Comparar 2-3 fondos | `factsheets/comparison.py` | `views/comparar.py` |
| Punto de entrada único | `factsheets/service.py`, como `service.analyze()` para la v1 | las páginas solo llaman a este |
| Entrenamiento y evaluación del modelo | fuera del paquete: `training/`, en la raíz | ninguna |

Reglas para que se pueda separar de la v1:
- La v1 no importa nada de `factsheets/`; solo sus propias páginas (`tests/unit/test_structure.py`,
  donde se añade cada archivo del TFG). `factsheets/` sí puede usar `domain/` y `reporting/`.
- Sus librerías van en el grupo opcional `tfg` de `pyproject.toml`, nunca en `requirements.txt`: la
  demo pública se instala y funciona sin ellas. Si faltan, o falta el modelo, la función aparece
  como no disponible.
- Su página no se registra en `app/navigation.py` mientras no funcione: nada de «próximamente».
  Cuando haya más de una página que encontrar, `position="top"` muestra el menú.
- Fuera de git: pesos y adaptadores (`models/`) y los PDF de las gestoras (`data/factsheets/`). En
  los tests, informes sintéticos. Antes de usar PDF reales, revisar sus condiciones de uso como en
  el paso 0 (`docs/FUENTES_Y_LICENCIAS.md`).
- Las reglas de este archivo valen también para lo que escriba el modelo: sin recomendaciones, sin
  inventar (dato ausente = `None` con motivo), cada dato con la página del informe de la que sale, y
  los informes y carteras del usuario solo en memoria y sin enviarlos a servicios externos.
- El alcance de la v1 sigue siendo solo ETFs: los fondos de gestión activa entran con el TFG.

## Renta fija (alcance reducido en el MVP)
- Todo ETF se clasifica por tipo de activo: renta variable, renta fija, otros.
- Las métricas de look-through (concentración, solapamiento, sector, geografía por empresa) solo
  se calculan para renta variable. La renta fija aparece como "no cubierto" con el porcentaje de
  cartera afectado.
- Las métricas basadas en precios (volatilidad, máxima caída, VaR, beta) sí incluyen la renta
  fija, porque solo necesitan la serie del ETF.
- Duración, calidad crediticia y desglose de emisores: fuera del MVP.

## Reglas de datos (no negociables)
- **No inventar datos ni composiciones.** Si falta algo: valor `None`, estado `no_disponible` y
  motivo. Nunca rellenar con supuestos silenciosos.
- **Aproximación por gemelo (modo SEC, solo en local; decidida por el autor el 7-nov-2026):** la
  composición de un ETF UCITS puede tomarse de la del ETF de EE. UU. que replica **el mismo
  índice** (SEC N-PORT), siempre avisado en pantalla, con gemelo y fecha, y con el error medido
  en `docs/VALIDACION.md`. Índices solo parecidos: no se usan. Nunca en el modo local real.
- **Única excepción a lo anterior: la demo.** Sus datos son sintéticos a propósito, salen solo de
  `scripts/build_demo.py`, viven en `data/demo/` con ISIN `ZZDEMO…` y cada pantalla dice que son
  ficticios. Nunca se mezclan con los reales ni se presentan como reales.
- Todo dato de referencia lleva **procedencia**: fuente y fecha (`source`, `as_of`).
- El TER y demás metadatos del universo se transcriben de documentos oficiales del gestor
  (KID/factsheet) con columna de fuente y fecha.
- Las exposiciones calculadas se contrastan con las que publica cada gestor. Si no cuadran
  dentro de la tolerancia documentada, **se informa**; no se amplía la tolerancia para que pase.
- ETFs de réplica sintética (swap): su fichero de posiciones es la cesta de colateral, no la
  exposición real. No usar ese fichero para look-through; marcarlo como no cubierto.
- **Xtrackers, Amundi y SPDR (y cualquier gestora nueva): solo subida manual** del fichero que
  descarga el usuario para su uso personal. Nunca descarga automática desde la app ni desde
  scripts mientras sus términos o su robots.txt no lo permitan (`docs/FUENTES_Y_LICENCIAS.md`).

## Qué va al repositorio
- **Sí**: código, scripts de ingesta, `data/reference/universe.csv` (metadatos transcritos con
  fuente), fixtures **pequeñas o sintéticas** para tests, carteras de ejemplo, documentación,
  `data/demo/` (sintético, regenerado con `scripts/build_demo.py`; no se edita a mano) y
  `data/public/` (datos públicos de la SEC, regenerados con `scripts/build_public.py`).
- **No** (en `.gitignore`): snapshots reales de posiciones y precios (`data/raw/`,
  `data/snapshots/`). Un dato subido a un repo público queda en el historial de git aunque se
  borre después.
- Revisar `git status` antes de cada commit que toque `data/`.

## Fuentes de datos (paso 0 hecho, ver `docs/FUENTES_Y_LICENCIAS.md`)
- **iShares** (web británica en inglés): CSV `latest-holdings.csv` de posiciones y Excel de la
  ficha (hojas `Holdings`, `Exposure Breakdowns`, `Historical NAVs`, `Performance Returns`).
  - Sin ISIN: clave de empresa = `Ticker + Exchange`; tabla propia para agrupar clases de
    acciones (Alphabet `GOOGL`/`GOOG`). Futuros con peso 0 y nocional ≠ 0.
  - `Exposure Breakdowns` es la referencia oficial para validar el look-through.
  - `Key Facts` alimenta el universo; `Portfolio Characteristics` publica volatilidad y beta a
    3 años, útiles para validar el paso 9.
  - Posiciones: `latest-holdings.csv` (trae país y bolsa; la hoja `Holdings` del Excel no).
    Pesos por valor de mercado: la columna de peso publicada está redondeada a 0,01 %.
  - Resultados de la validación y discrepancias conocidas: `docs/VALIDACION.md`.
  - Rarezas conocidas del Excel (`&` sin escapar, `€` corrupto, etiquetas que varían): ver
    `docs/METODOLOGIA.md`, "Universo de fondos".
- **BCE**: tipos de cambio (`EXR`) y €STR (`EST`). Citar "Fuente: BCE" e indicar que los datos
  se transforman. La API puede fallar: cachear y marcar "no disponible".
- **yfinance descartado**: los términos de Yahoo prohíben el acceso automatizado y la
  redistribución. Las rentabilidades salen del NAV del gestor.
- **Vanguard aplazado**: posiciones mensuales, sin URL estable, mismos límites legales.
- **Kenneth French**: sin licencia declarada; decidir en la fase 3.

## Datos en el despliegue
Los términos de iShares limitan su web a uso personal y no comercial y piden autorización
previa para reproducir o mostrar sus datos (lo mismo Xtrackers, Amundi, SPDR y Vanguard). El
autor no pide permiso (7-nov-2026): código público; la web pública es la demo sintética
(`app/demo.py`), que también permite subir tus propios ficheros de iShares (leídos en memoria,
nunca guardados); el modo SEC (`app/public.py`) y los datos exactos de iShares se usan en local,
y cada usuario descarga los suyos. Nunca servir datos de iShares en público.

## Skills, conectores y herramientas externas
- No instalar skills, conectores ni MCP de terceros en el proyecto sin decisión del autor. Si
  alguno ayudaría, proponerlo indicando nombre, autor y qué hace; el autor decide tras leer su
  `SKILL.md`.
- Ninguna skill genérica prevalece sobre este archivo: lenguaje sin recomendaciones, no inventar
  datos e ingesta offline se mantienen siempre.
- Descartado cualquier MCP o herramienta que consulte Yahoo/yfinance (ver
  `docs/FUENTES_Y_LICENCIAS.md`).
- Skill propia `nueva-metrica` (`.claude/skills/nueva-metrica/SKILL.md`): úsala para cada
  métrica nueva. Solo ordena los pasos; las reglas siguen siendo las de este archivo.

## Privacidad
- Las carteras de usuario **no se guardan**: ni en disco, ni en base de datos, ni en logs, ni en
  analítica. Todo se procesa en memoria dentro de la sesión.
- No se envían datos de la cartera a servicios externos.
- Las cachés compartidas entre sesiones (`st.cache_resource`) solo guardan las carteras de ejemplo,
  que son públicas. La cartera del usuario, su análisis y sus ficheros van en `st.session_state`
  (`tests/e2e/test_analysis_cache.py` lo comprueba).

## Regulación y lenguaje
- Nunca "deberías", "te recomendamos", "vende/compra". Describir hechos de la cartera.
- No nombrar productos alternativos concretos (sería acercarse a una recomendación).
- Aviso de "no es asesoramiento" visible en cada sección de resultados y en el resumen.

## Tests
- Cada cálculo tiene tests con datos sintéticos cuyo resultado se conoce a mano.
- Tests de validación contra datos publicados por el gestor (exposiciones, rentabilidades
  anuales de factsheet), con tolerancia documentada y justificada. Si dependen de snapshots
  reales (fuera de git), se marcan y se saltan cuando no están disponibles.
- Tests de extremo a extremo con las carteras de ejemplo de `examples/`.
- Los tests no dependen de la red.
- La interfaz se prueba sin navegador con `streamlit.testing.v1.AppTest` (`tests/e2e/test_app.py`).
  AppTest no puede escribir en `st.data_editor`: el formulario se prueba fijando
  `session_state["form_rows"]`, que es lo que guarda el botón "Analizar". Tampoco puede subir
  ficheros: la subida de posiciones se prueba fijando `session_state["holdings_uploads"]`.
- `tests/conftest.py` fija `RADIOGRAFIA_DATA=real` en cada test, para que el resultado no dependa
  de si hay snapshot local; los tests de demo, modo SEC, subida o modo por defecto la cambian.
- Tras cambiar código de `app/` o de `radiografia`, la app lo recarga sola en el siguiente clic
  (`radiografia/reload.py`); tras cambiar `.streamlit/config.toml`, reiniciar el servidor.

## Convenciones
- Python 3.12, `pyproject.toml` estándar, layout `src/`, entorno `.venv` con `pip` (compatible
  con `uv` si se instala). `ruff` (lint + formato), `pytest`.
- Dependencias de ejecución solo cuando un paso las necesita; no añadir librerías "por si acaso".
- Identificadores, docstrings y comentarios en inglés. Interfaz, `docs/` y glosario en español.
- Pesos internos como fracciones (0–1); porcentajes solo en presentación.
- Todo en EUR. Rentabilidades simples para agregar activos en la cartera.
- Supuestos de cada métrica (frecuencia, anualización, ventana, rebalanceo) documentados en el
  docstring y en `docs/METODOLOGIA.md`.

## Puntos de extensión (fases 2-4)
- Un snapshot de precios con otro origen permite añadir índices largos o factores (Kenneth
  French) en la fase 3.
- `MetricResult` ya admite intervalos: los escenarios (fase 2) usan la misma estructura.
- `AnalysisReport` serializable → PDF (fase 4) y API (FastAPI).

## Decisiones
| Tema | Decisión | Estado |
|---|---|---|
| Nombre | Radiografía de cartera (paquete `radiografia`) | tomada |
| Interfaz MVP | Streamlit; motor independiente listo para FastAPI | tomada |
| Flujo de la interfaz | 1. Tu cartera → 2. Lo esencial (resumen) → 3. En detalle (pestañas Costes, Exposición, Concentración, Riesgo); listas en vez de tablas anchas; gráficos de barras plotly | tomada |
| Disposición ancha | Hasta 80 rem; cartera a la izquierda y «Lo esencial» a la derecha; aviso completo arriba y nota corta en cada sección (`section_note`) | tomada (15-dic-2026) |
| Navegación | `st.navigation` sin menú, con las páginas que ya existían (análisis y «Acerca de los datos», con dirección propia) | tomada (15-dic-2026) |
| Código del TFG | Separado de la v1 en `factsheets/` y en sus propias páginas; dependencias en el grupo `tfg` | tomada (15-dic-2026) |
| Diseño visual | Hoja de mapa topográfico (`DESIGN.md`): papel claro, siena = tu cartera, azul = mercado mundial, rojo solo para problemas, rayado = sin datos; fuente Barlow autoalojada (OFL), sin peticiones externas | tomada sin el autor (6-nov-2026), revisable |
| Productos | Solo ETFs UCITS en el MVP; fondos indexados fuera (indicarlo en README) | tomada |
| Gestoras | iShares primero; Vanguard solo si publica posiciones UCITS descargables | tomada |
| Universo | 15 ETFs de iShares + 1 de Xtrackers, Amundi y SPDR (18); ampliar a 50-100 después | tomada |
| Renta fija | Clasificación por tipo de activo; look-through solo renta variable; resto "no cubierto" con % | tomada |
| Índice de referencia | MSCI ACWI vía ETF que lo replica en EUR (MSCI World como alternativa) | tomada |
| Resumen | Plantillas deterministas a partir de resultados calculados; solo frases con dato disponible; comparación solo con el MSCI ACWI | tomada |
| Riesgo histórico | Pesos actuales constantes aplicados al pasado (no es la rentabilidad real del usuario) | tomada |
| Beta/alpha | Semanales, 5 años, frente al iShares MSCI ACWI en EUR, sobre el €STR (BCE); alpha con intervalo al 95 % | tomada |
| Alpha con poca renta variable | Si la renta variable es < 80 % de la parte cubierta, el alpha no se muestra (sería engañoso) | tomada |
| Ventanas de riesgo | 5 años para volatilidad, VaR, beta y alpha; toda la historia para la máxima caída | tomada |
| Caídas para comparar | Episodios fijos 2020 y 2022 junto al MSCI ACWI; la máxima caída de toda la ventana, el VaR y el alpha quedan en "otras medidas técnicas" y fuera del resumen (AUDITORIA.md) | tomada |
| VaR | Histórico, 95 %, 1 día, con pérdida esperada en la cola | tomada |
| Divisa de clases cubiertas | 100 % en la divisa de cobertura (supuesto avisado; las posiciones no permiten calcularla) | tomada |
| Tracking difference | Dato de la gestora a 5 años; no se muestra en clases cubiertas | tomada |
| Rentabilidad histórica | Solo como contexto en riesgo, simulada, últimos 5 años (misma ventana para todas las carteras), con aviso; nunca proyectada ni en el resumen | tomada |
| Renta fija en divisa | Se incluye en la exposición por divisa; no en empresas, país ni sector | tomada |
| Datos reales en git | No: snapshots en `.gitignore`; solo fixtures pequeñas/sintéticas | tomada |
| Precios/rentabilidades | NAV de iShares + tipos de cambio del BCE; yfinance descartado | tomada |
| Datos en el despliegue | Sin pedir permiso a BlackRock: web pública = demo con datos sintéticos; datos reales solo en local | tomada (7-nov-2026) |
| Licencia del código | MIT (`LICENSE`); no cubre datos de terceros (sección "Licencia" del README) | tomada (6-nov-2026) |
| Cifras de iShares en README y docs | Se mantienen como ejemplos puntuales, con aviso de procedencia y fecha en cada documento; nada de tablas completas de posiciones | tomada (6-nov-2026) |
| Repositorio | Público desde el 7-nov-2026 (MIT); ramas fusionadas borradas | tomada |
| Modo SEC | Composición del ETF de EE. UU. del mismo índice (SEC N-PORT), solo índices idénticos; aviso, gemelo y fecha en pantalla; sector no disponible; solo en local (la URL pública es la demo) | tomada (7-nov-2026) |
| Sube tu fichero | Fichero de posiciones de iShares (CSV), Xtrackers, Amundi o SPDR (Excel), leído en memoria; ETF propuesto por el nombre o la cabecera y confirmado por el usuario; solo ETFs del universo; el Excel de iShares no (no trae país); sin riesgo (no hay precios) | tomada (7-nov-2026) |
| Misma empresa entre gestoras | Nombre normalizado, mismo ISIN, prefijo único y desacuerdo de país (`analytics/company_names.py`); con una sola gestora, cálculo sin cambios; acierto medido en `docs/VALIDACION.md` | tomada (7-nov-2026) |
| Otras gestoras | Xtrackers, Amundi y SPDR por subida manual; Vanguard, Invesco y CNMV "no cubierto" (motivos en `docs/FUENTES_Y_LICENCIAS.md`) | tomada (7-nov-2026) |
| Modo por defecto | `RADIOGRAFIA_DATA` si existe; si no, datos reales con snapshot local y demo sin él | tomada (7-nov-2026) |
| Demo pública | 8 fondos ficticios (`ZZDEMO…`), sello "Demo · datos ficticios" y aviso en cada sección; mismas carteras de ejemplo que el modo real | tomada (7-nov-2026) |
| Entrada: ISIN fuera del universo | ISIN válido pero desconocido no es error: "no cubierto" con su % de cartera | tomada |
| Entrada: ISIN inválido | Formato o dígito de control incorrecto = error que el usuario debe corregir | tomada |
| Entrada: importe | Valor de mercado actual en EUR (no precio de compra); la interfaz lo dice | tomada |

## Diseño
Ver `DESIGN.md` (tintas, tipografía, piezas) y `PRODUCT.md` (contexto de producto para las
herramientas de diseño). Los colores se repiten en `.streamlit/config.toml`, `app/style.css` y las
constantes de `app/theme.py`: si cambia uno, cambian los tres.

## Comandos (Windows; en Linux/macOS usar `.venv/bin/`)
```
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -e ".[dev]"
.venv\Scripts\ruff check .
.venv\Scripts\ruff format .
.venv\Scripts\python -m pytest -m "not validation"   # lo mismo que la CI
.venv\Scripts\python -m pytest -m validation         # requiere snapshots reales locales
.venv\Scripts\streamlit run app\streamlit_app.py      # app en http://localhost:8501
.venv\Scripts\streamlit run app\demo.py               # demo con datos sintéticos
.venv\Scripts\python scripts\build_demo.py            # regenera data/demo/ (semilla fija)
.venv\Scripts\streamlit run app\public.py             # versión pública (datos de la SEC)
.venv\Scripts\python scripts\build_public.py          # SEC N-PORT -> data/public/ (pide SEC_USER_AGENT)
.venv\Scripts\python scripts\build_universe.py        # descarga iShares y regenera data/reference
.venv\Scripts\python scripts\build_universe.py --from-raw data\raw\ishares\AAAA-MM-DD  # sin red
.venv\Scripts\python scripts\build_holdings.py        # posiciones + desgloses -> data/snapshots/
.venv\Scripts\python scripts\build_prices.py          # NAV, repartos, rentabilidades, BCE
.venv\Scripts\python -m pytest -m validation -rsx     # validación contra el gestor (VALIDACION.md)
```
Tras regenerar el universo, revisar el diff de `data/reference/` antes de hacer commit (un cambio
de TER es un cambio real del gestor y se menciona en el commit).
