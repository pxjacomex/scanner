# Calificador OMR — guía del proyecto

App web de **una sola página** (`index.html` + `css/` + `js/`) que califica
plantillas de examen tipo OMR a partir de una foto tomada con el celular. Todo el
procesamiento ocurre en el navegador con OpenCV.js (detección de marcadores
ArUco → rectificación → lectura de casilleros → nota). No hay backend, ni paso
de build, ni `npm`: los archivos se sirven tal cual.

## Lineamientos del proyecto (obligatorios)

1. **Debe funcionar sin internet** (salvo, como mucho, el primer uso).
   - Nada de llamadas a servidores en tiempo de uso. Todo recurso externo que se
     necesite debe quedar guardado en el dispositivo tras la primera carga
     (ver "Modo sin conexión" más abajo).
   - Si algo no está en caché y no hay red, la app debe explicarlo al usuario,
     no fallar en silencio.
2. **Sin paquetes poco conocidos, poco probados o de dudosa confiabilidad.**
   - No agregar plugins, frameworks ni complementos externos distintos de los
     que ya tiene el proyecto original (el build oficial de OpenCV.js, copiado
     en `vendor/`, y la fuente Outfit de Google Fonts).
   - Preferir siempre APIs nativas del navegador (Canvas, File, Web Share,
     Cache Storage, Service Worker, localStorage) antes que librerías.
   - El service worker es código propio del proyecto (sin Workbox ni similares).
3. **Diseñada para Google Chrome en un móvil con Android 16.**
   - Interfaz táctil, una columna, botones grandes; probar siempre pensando en
     pantalla de teléfono (≈360–430 px de ancho).
   - La captura usa `<input type="file" accept="image/*" capture="environment">`
     (abre la cámara en Chrome Android). No usar `getUserMedia` salvo necesidad.
   - Puede instalarse en la pantalla de inicio (PWA: `manifest.webmanifest`).
   - No depender de APIs exclusivas de escritorio ni de otros navegadores.

Además: la interfaz y los comentarios del código están en **español**; mantenerlo así.

## Estructura

| Archivo | Para qué |
|---|---|
| `index.html` | Solo HTML: pantallas, modales y las etiquetas que cargan css/ y js/. |
| `css/estilos.css` | Todos los estilos. `overscroll-behavior-y: contain` en `html, body` desactiva el gesto "tirar para refrescar" de Chrome Android. |
| `js/estado.js` | Estado global (`STATE`, `DEBUG`), parámetros del detector, geometría, calibración, parches de tono, y la persistencia en `localStorage` de todo eso y de los escaneos guardados y la clave (`loadResultados`/`persistResultados`, `loadClave`/`persistClave`), para que una recarga no borre el trabajo. También las dos cabeceras que lee la app (`PLANTILLAS['5']` y `['10']`, ver "Cabeceras") y `aplicarPlantilla()`. |
| `js/motor.js` | Carga de OpenCV.js (`Module`, `onCVReady`, `cvLoadError`) y modo sin conexión (service worker, caché, aviso de versión). |
| `js/app.js` | `initApp`, pestañas, modales, toasts. |
| `js/camara.js` | Captura de la foto y flujo captura → pipeline → resultado (`processImage`). |
| `js/deteccion.js` | `runPipeline` y todo el procesamiento de imagen: ArUco, rectificación, anclaje a los cuadros impresos, LUT de tonos, features, clasificación, anotación. Sin DOM. |
| `js/calificacion.js` | Resultado del escaneo, tabla de resultados, duplicados, clave de respuestas y notas. La nota es sobre 100 repartida entre las preguntas de la cabecera en uso que **puntúan** (con clave o BONUS): `100 × aciertos / evaluables`, con un decimal si hace falta (`evaluarRegistro`); una pregunta sin clave ni BONUS no cuenta. La clave de cada pregunta admite varias letras (`"AC"`): el estudiante acierta si la única casilla que pintó es cualquiera de ellas (`esAcierto`); la detección no cambia. BONUS (`STATE.bonus[formato][Pn]`, casilla por pregunta en la pestaña Clave) hace que la pregunta cuente como acierto para todos, marquen lo que marquen. La casilla "Opciones duplicadas" (`STATE.claveOpcionesDuplicadas`, persistida con la clave) decide si al tocar una letra se añade a las ya marcadas o reemplaza a la anterior (por defecto reemplaza). |
| `js/grupos.js` | Grupos de estudiantes (archivos CSV `id,email` de la carpeta "grupo" del teléfono, cargados con un selector de archivos y guardados en `localStorage`), nombre de la evaluación y grupo elegido. |
| `js/exportacion.js` | CSV (nombre `<grupo>_<evaluación>_Clave_1_A…5_A__<fecha>.csv`, hasta `10_x` con la cabecera de 10 preguntas, con las letras juntas si una pregunta admite varias: `1_AC`, y `BONUS` si la tiene; columnas P1..Pn de la cabecera en uso, `alumno_email`, `Aciertos`, `Evaluadas` y la nota sobre 100 titulada con la evaluación), compartir (Web Share) y ver/descargar la imagen rectificada. |
| `js/calibracion.js` | Pestaña Calibrar (coordenadas de casilleros con vista previa). |
| `js/parametros.js` | Pestaña Detector (sliders, parches de tono, previews, reclasificación en vivo). |
| `sw.js` | Service worker: deja la app utilizable sin conexión. |
| `vendor/opencv.js` | Build oficial de OpenCV.js (4.x) servido desde este mismo sitio. `docs.opencv.org` retiró la URL `4.10.0/opencv.js` que usaba la app, por eso se aloja aquí. |
| `.nojekyll` | Evita que GitHub Pages procese el sitio con Jekyll (sirve los archivos tal cual). |
| `manifest.webmanifest`, `icons/` | Metadatos e iconos para instalar como app en Android. |
| `templates/plantilla_A4.pdf` | Plantilla imprimible que se escanea (cabecera v2). Se genera con `generar_cabecera_v2.py` (cabecera) + `integrar_cabecera_v2.py` (la monta sobre el cuerpo de preguntas de `plantilla_A4_v1.pdf`). |
| `templates/plantilla_A4_v1.pdf` | Plantilla original (histórico). Misma geometría de marcadores, casilleros y parches que la v2: la calibración por defecto sirve para ambas. Sus rótulos P1..P5 se renumeraron por filas con `renumerar_plantilla_v1.py` (solo cambia el dígito de cada rótulo). |
| `templates/cabecera_v2.*` | Cabecera v2 sola, de **5 preguntas** (PNG 300 dpi, PDF vectorial) y comparación con la v1. Preguntas numeradas por filas: fila 1 = P1 P2 P3, fila 2 = P4 P5. |
| `templates/cabecera_v3.*` | Cabecera v3 de **10 preguntas** (PNG 300 dpi, PDF vectorial). Igual que la v2 más una fila de cuadrícula (paso 6,8 mm) con P7..P10; los marcadores 2 y 3 y la tira de parches bajan a esa fila; marcadores 0, 1, 4 y 5, ID, F, nombre y fecha no cambian. La genera `generar_cabecera_v3.py`; la app la lee con la cabecera "10 preguntas" (`PLANTILLAS['10']`). |
| `templates/plantilla_A4_horizontal.docx` | Documento Word compatible con Google Docs: A4 horizontal, cabecera v2 (sin la línea de instrucción) como imagen a 600 dpi en la sección de encabezado, escalada al ancho útil (287 mm), márgenes de 4 mm arriba y a los lados; el cuerpo lleva las preguntas de la plantilla como párrafos editables. Lo genera `generar_plantilla_docx.py` (python-docx). La cabecera escalada se reconoce igual: la app solo usa proporciones relativas a los marcadores. |
| `templates/plantilla_A4_horizontal_10preguntas.docx` | Lo mismo con la cabecera v3 (10 preguntas) y un cuerpo con 10 preguntas de relleno (`1:` … `10:` con a) b) c) d)) para editar. `generar_plantilla_docx.py <png> <docx> --preguntas 10`. |
| `templates/cabecera_v2.odg` | La cabecera v2 como dibujo editable de LibreOffice Draw (página A4, cada casillero/marcador/parche es una forma). Lo genera `generar_cabecera_v2_odg.py`; al editar, no mover casilleros, marcadores ni parches o habrá que recalibrar. |
| `pruebas/` | Fotos reales con el resultado esperado en el nombre, `fotos.json` y `regresion.html` (página que las pasa por el pipeline y compara; ver `pruebas/README.md`). No se cachea sin conexión. |

## Cómo están organizados los scripts

- Son **scripts clásicos** (sin `type="module"`, sin bundler) que comparten el
  ámbito global: las funciones de un archivo se llaman desde otro y desde los
  `onclick` del HTML. Las constantes/`let` de nivel superior (`STATE`,
  `CALIBRATION`, `COORDS`, `GEOM`…) también son compartidas.
- El **orden de carga** en `index.html` es: `estado` → `motor` → `app` →
  `camara` → `deteccion` → `calificacion` → `grupos` → `exportacion` →
  `calibracion` → `parametros`, y al final `vendor/opencv.js` (`async`). Solo `estado.js` ejecuta
  código al cargarse que otros necesitan; el resto son definiciones que se usan
  cuando OpenCV ya inicializó (`onCVReady` → `initApp`).
- Al **añadir un archivo** a `css/` o `js/`: enlazarlo en `index.html`, añadirlo a
  `SHELL_ASSETS` en `sw.js` y subir `VERSION` (si no, no estará disponible sin
  conexión).
- Regla de reparto: `deteccion.js` no toca el DOM; el DOM lo tocan las pantallas
  (`calificacion`, `calibracion`, `parametros`, `camara`) y `app.js`.

## Cabeceras: 5 o 10 preguntas

- El usuario elige la cabecera en la pestaña Escanear ("Cabecera de la
  plantilla": 5 o 10 preguntas; `STATE.plantilla`, persistida en
  `omr_plantilla_v1`). `aplicarPlantilla(id)` (en `js/estado.js`) fija lo que
  depende de ella: `GEOM.RECT_H_MM` (24 / 31), `GEOM.M0_M2_MM` (13,80 / 20,60),
  la `y` de los marcadores 2 y 3, `CALIBRATION_DEFAULT`, la `y` de los parches
  (19,49 / 26,58) y las claves de `localStorage` de calibración y parches (cada
  cabecera guarda las suyas). `seleccionarPlantilla(id)` (en `js/app.js`)
  refresca las pantallas y vuelve a procesar la última foto.
- Todo lo que itera preguntas usa `listaPreguntas()` / `gruposLectura()` /
  `numPreguntas()`, nunca listas fijas `P1..P5`. Los escaneos guardan
  `preguntas` (5 o 10); la tabla y el CSV muestran las de la cabecera en uso.
- Las coordenadas de `PLANTILLAS['10']` salen de `templates/generar_cabecera_v3.py`
  (marco: x − 1,56, y − 1,05). `pruebas/regresion.html` elige la cabecera por el
  nombre de la foto (P1..P5 → 5; P1..P10 → 10).
- **Las dos cabeceras numeran las preguntas por filas**, de izquierda a derecha:
  en la de 5, fila 1 = P1 P2 P3 y fila 2 = P4 P5; en la de 10, P1-P3, P4-P6 y
  P7-P10. Antes la cabecera de 5 numeraba por columnas (P1/P2, P3/P4,
  P5): los casilleros no se movieron, solo cambió qué pregunta es cada bloque
  (nueva ← antigua: P2 ← P3, P3 ← P5, P4 ← P2, P5 ← P4). Por eso la calibración
  de 5 preguntas se guarda con otra clave (`omr_calibration_5p_v3`) y la que
  hubiera en `omr_calibration_v2` se migra renombrando los grupos
  (`migracion_calib` en `PLANTILLAS['5']`, `calibracionMigrada`). **Una hoja
  impresa con los rótulos antiguos se lee con la numeración nueva**: no mezclar
  hojas antiguas con la clave nueva.

## Cómo lee la hoja (y por qué hay anclaje)

- Los 4 ArUco de los extremos dan la homografía que rectifica la cabecera a
  un marco de 207 × 24 mm **reales** (15 px/mm; `GEOM`): M0 queda en (5, 5) y
  un punto de la hoja en (x_página − 1.56, y_página − 1.05). Las celdas se leen
  en coordenadas calibradas (`CALIBRATION` → `COORDS`) midiendo la fracción de
  píxeles oscuros sobre la imagen normalizada con la LUT de los 4 parches.
- **Las coordenadas por defecto están derivadas del PDF de la plantilla**
  (`CALIBRATION_DEFAULT`, `TONE_PATCHES_DEFAULT.coords`, `GEOM.MARCADORES_MM`),
  no medidas sobre fotos. Si cambia la plantilla, recalcularlas a partir de la
  geometría del PDF (ver `templates/generar_cabecera_v2.py`) y cambiar las claves
  `storage_calib` / `storage_tonos` de `PLANTILLAS` si cambia el marco.
- **Cabecera v2 (marcadores centrales 4 y 5):** si se detectan, `rectificar`
  usa dos homografías (izquierda 0-4-5-2, derecha 4-1-3-5) unidas en la columna
  central (`GEOM.MARCADORES_MM`, x = 121.42 mm), así un doblez por el centro se absorbe como
  cambio de plano. Antes se comprueba que los centrales caigan cerca de su
  posición esperada (`GEOM.TOL_MARCADOR_CENTRAL_MM`); si no, o si faltan (hojas
  v1), homografía única. Parámetro `rectificar_por_mitades` (Detector → "②"),
  que al cambiar vuelve a procesar la última foto (`reprocesarUltimaFoto`).
  El resultado queda en `DEBUG.rectificacion`.
- Con la hoja doblada o la foto distorsionada, una homografía de 4 puntos deja
  el centro corrido varios mm (medido: 3,75 mm con casillas de 4,2 mm y paso
  de 6,7 mm). Por eso, antes de medir, `aplicarAnclaje` (en `js/deteccion.js`)
  detecta los cuadros impresos (umbral adaptativo + contornos; se descartan las
  formas con el interior oscuro, como los marcadores centrales), busca para cada
  fila el desplazamiento que hace coincidir más celdas con un cuadro, centra
  cada celda en su cuadro y localiza la tira de parches con una plantilla de 4
  bandas. El resultado queda en `STATE.coordsLectura` / `STATE.anclaje`;
  `getCoordsLectura()` es lo que usan `extractFeatures` y la anotación.
- Parámetro `anclaje_mm` (Detector → "③ Anclaje"): radio de búsqueda en X; 0 lo
  desactiva y la app vuelve a leer exactamente como antes. Al mover sliders de
  calibración o del detector se vuelve a anclar (`reanclar()`).
- El radio (6 mm) alcanza a correr una fila una columna entera (paso 6,8 mm).
  Para que eso no empate con la alineación correcta, las casillas **pintadas**
  también cuentan como cuadros (`q.relleno`; se descartan las formas rellenas
  de más de 1,12 × casillero o a menos de 3,5 mm de un marcador ArUco) y, a
  igual número de celdas, gana el menor `distancia + 0,5 × desplazamiento`
  (`ANCLAJE.PENALIZACION_DESPLAZAMIENTO`). Caso real: P3 y P6 con la D pintada
  se leían en la columna vecina.
- Grupos obligatorios (dígitos del ID y F): si ninguna casilla llega a
  `frac_min_pintada`, `marcaPorContraste` acepta la de gris medio más bajo
  cuando queda al menos `contraste_obligatorio` (20) niveles por debajo de la
  mediana del resto de la fila y la segunda no baja ni la mitad (Detector → ⑥;
  0 lo desactiva). Rescata dígitos rellenados con trazo suave (caso real: 6 %
  de píxeles oscuros, 33 niveles más oscuro que su fila). El debug lo indica
  como "marca suave".
- Para comprobar cambios en el detector, abrir `pruebas/regresion.html`: pasa
  las fotos de `pruebas/fotos.json` con y sin anclaje y compara con el nombre.
  Añadir ahí cualquier foto problemática (convención de nombre en
  `pruebas/README.md`).

## Modo sin conexión (cómo está resuelto)

- `sw.js` guarda `index.html`, `css/`, `js/`, el manifest y los iconos al
  instalarse (caché `omr-shell-<VERSION>`), y los sirve con *stale-while-
  revalidate*: carga al instante desde caché y, si hay red, busca una versión
  nueva en segundo plano. Si algún archivo de texto cambió, renueva el shell
  completo y después avisa a la página, que muestra un toast para recargar.
- El worker entrega el shell con `Cache-Control: no-store` (`entregar()`), y al
  instalarse y renovar pide los archivos con `cache: 'no-cache'`. Motivo: Chrome
  guarda en memoria los scripts que recibe una pestaña y, mientras los considere
  frescos según su `Cache-Control` (GitHub Pages envía `max-age=600`), los
  reutiliza en la siguiente carga **sin consultar al worker**; sin esto, tras
  tocar el aviso la página mezclaba el `index.html` nuevo con scripts viejos
  durante 10 minutos (o hasta cerrar la pestaña). Las etiquetas de `index.html`
  llevan `?v=4` por la misma razón (fue necesario una sola vez, para que los
  dispositivos con el worker anterior pidieran URLs nuevas); el worker ignora la
  query al buscar en caché (`cacheKey`), así que no hace falta cambiarla.
- OpenCV.js (`vendor/opencv.js`, ≈10 MB) y las fuentes de Google se sirven
  *cache-first* desde la caché `omr-vendor-v2`. El worker guarda OpenCV.js al
  instalarse (normalmente sale de la caché HTTP, sin segunda descarga), así que
  el modo sin conexión funciona desde la **primera** visita completa. Las fuentes
  son respuestas de otro origen (opacas); el navegador puede usarlas aunque el
  JS no pueda leerlas.
- Cuando OpenCV termina de cargar, `index.html` (función `ensureOpenCVCached`)
  comprueba que el archivo esté en `omr-vendor-v2` y, si falta, lo guarda.
- Si OpenCV.js falla al cargar (`cvLoadError`), se borra la copia en caché por si
  estaba corrupta y se muestra un mensaje distinto según haya o no conexión.
- Service Worker y Cache API solo existen en contextos seguros (`https://` o
  `http://localhost`). Abriendo el archivo con `file://` la app funciona igual
  que antes, pero sin caché. En GitHub Pages (https) todo aplica.

## Cómo probar en local

```bash
python3 -m http.server 8000
# abrir http://localhost:8000/ en Chrome (o chrome://inspect para el celular)
```

En Chrome: DevTools → Application → Service Workers / Cache Storage para ver las
cachés; marcar "Offline" y recargar para comprobar el modo sin conexión.

## Al hacer cambios

- Cambiar `index.html`, `css/` o `js/` **no** exige tocar `sw.js` ni el `?v=` de
  las etiquetas: el shell se renueva solo y la página avisa de la nueva versión
  (un toque en el aviso basta).
- Si añades o quitas archivos del shell (css, js, manifest, iconos) o quieres
  forzar una limpieza de caché en los dispositivos, actualiza `SHELL_ASSETS` y
  sube `VERSION` en `sw.js`.
- Para actualizar OpenCV.js, reemplaza `vendor/opencv.js` por el build oficial
  nuevo (4.x; descargar de `https://docs.opencv.org/4.x/opencv.js` o de la
  carpeta de la versión concreta) y sube el sufijo de `VENDOR_CACHE` en `sw.js`
  **y** en `js/motor.js` (deben coincidir) para que los dispositivos descarten la
  copia antigua. Si cambias la ruta, actualízala en la etiqueta
  `<script id="opencvScript">` y en `OPENCV_URL` de `sw.js`.
- No introducir dependencias nuevas sin discutirlo primero (lineamiento 2).
