# Diseño: la cartera como hoja de mapa topográfico

La interfaz toma la gramática de una hoja del Mapa Topográfico Nacional (IGN, 1:50.000): cada
cifra es un elemento medido, el margen de la hoja dice con qué escala, en qué fecha y con qué
fuentes, y lo que no se ha podido medir aparece rayado, nunca dibujado. Encaja con la regla de
producto de no inventar datos y de enseñar siempre de dónde sale cada número.

Rechaza el tablero oscuro de fintech (tarjetas, acentos neón): la herramienta se usa para
entender con calma, no para vigilar cotizaciones.

## Dónde vive
- `.streamlit/config.toml`: colores del tema, fuentes y tamaños de Streamlit.
- `app/style.css`: lo que el tema no alcanza (cabecera, cartela, leyenda, pestañas, rayado).
- `app/theme.py`: colores de los gráficos. `app/sheet.py`: el SVG de curvas de nivel de la
  cabecera, generado en código.
- `app/static/fonts/`: Barlow, autoalojada (SIL Open Font License, `OFL.txt`). La app no pide
  nada a Google Fonts ni a ningún otro servicio mientras se usa.

## Tintas
| Papel | Uso | Valor |
|---|---|---|
| Papel | fondo | `#FCFCFA` |
| Margen | fondos secundarios, bandas de episodios | `#F1EFEA` |
| Planimetría | texto, reglas | `#1C1F22` |
| Texto secundario | notas, etiquetas | `#565B60` (contraste 6,6:1) |
| Curva de nivel (siena) | **tu cartera** en todos los gráficos; acento | `#B5542A` |
| Hidrografía (azul) | **mercado mundial** (MSCI ACWI) en todos los gráficos; enlaces | `#2A6FB0` |
| Vegetación (verde) | reservado para "cubierto" | `#3C7A3B` |
| Carretera (rojo) | solo problemas: errores, partes sin datos (rayado) | `#C62E2E` |
| Regla suave | separadores | `#D9D5CC` |

La pareja siena/azul es fija: el lector aprende una vez que naranja es lo suyo y azul el mercado.

## Tipografía
- **Barlow Condensed** 600-700: títulos y cifras grandes (rotulación de mapa y señalética).
- **Barlow Semi Condensed** 600: etiquetas en mayúsculas con espaciado (rótulos de la cartela,
  métricas, pestañas) y cifras de los gráficos.
- **Barlow** 400-600: texto. Cifras tabulares (`tabular-nums`) donde se comparan números.

## Piezas
- **Cabecera**: título grande condensado, lema y curvas de nivel (cada quinta más gruesa, como
  las curvas maestras); se trazan una vez al cargar salvo con movimiento reducido. Doble regla
  debajo, como el filete de una hoja.
- **Cartela**: el bloque de título de la hoja analizada. Importe, posiciones, barra de
  "analizado" (tinta sólida + rayado rojo para la parte sin datos), fechas, referencia y fuentes.
- **Leyenda**: el resumen, una entrada por tema con su icono (Material Symbols, incluidos en
  Streamlit) y reglas finas entre entradas.
- **Gráficos de exposición**: barra siena para tu cartera y una marca azul vertical para el
  mercado mundial en la misma escala; la cifra, en siena porque es la tuya, siempre después de la
  barra o la marca.
- **Perfil de caídas** (pestaña Riesgo): cuánto estaba cada día por debajo de su máximo, tu
  cartera con relleno siena y el mercado en línea azul, con 2020 y 2022 sombreados. Lectura
  unificada al pasar el dedo o el ratón.
- **No disponible**: aviso con rayado diagonal, la convención del terreno sin cartografiar.
- **Pestañas**: rótulos de hoja; subrayado propio en siena.
- **Sello de demo** (solo en `app/demo.py`): "Demo · datos ficticios" en siena, doble borde y
  ligeramente girado, como el sello de un agrimensor; así ninguna captura de la demo puede pasar
  por datos reales.

## Reglas
- Sin tarjetas ni sombras: reglas finas y dobles, como en papel.
- El rojo nunca decora: solo errores y partes que faltan.
- Ancho: la hoja llega a 80 rem (1.280 px) y el texto, a 70 caracteres por línea. Con sitio, dos
  columnas: tu cartera y la cartela a la izquierda, lo esencial a la derecha; en el detalle, cada
  gráfico junto al que lo completa. Por debajo de 56 rem (896 px), una sola columna.
- Móvil: columna única, con lo esencial antes que la cartela; la cartela pasa a etiquetas sobre
  valores por debajo de 520 px. Zonas táctiles de 44 px.
- El aviso de "no es asesoramiento" se mantiene visible: completo arriba de la página y, en cada
  sección de resultados, como nota corta.
- Cada gráfico lleva su descripción en texto para lectores de pantalla (`app/charts.py`); los iconos
  son decorativos y no se leen.

## Pendiente
- Las capturas del README son del diseño anterior.
- Revisión de diseño hecha en el propio hilo (dos rondas de capturas en escritorio y móvil); no
  hubo revisor independiente.
