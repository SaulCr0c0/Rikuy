# Rikuy — visión artificial para el transporte público de Cochabamba

## Resumen técnico

Rikuy es un programa que mira el frente de los trufis y micros con una cámara, reconoce el número o letra del letrero de línea y avisa si ese vehículo pasa por el lugar a donde el usuario quiere ir. Tiene dos partes separadas: una que ve (detección del letrero y lectura del texto) y otra que sabe (el archivo de recorridos de cada línea). Funciona en tiempo real sobre video de webcam o video grabado, y el aviso sale en pantalla y por voz.

Cosas concretas que hay que dejar claras en este resumen: que corre en una computadora normal, que el modelo se entrenó con fotos propias de Cochabamba, que muestra las líneas detectadas en pantalla y que avisa por voz si la línea sirve para el destino pedido.

## Qué se busca resolver

- En el eje central de Cochabamba las líneas se distinguen por carteles chicos en el parabrisas, con textos y colores que cambian según la línea.
- A 15 o 20 metros, con tráfico, lluvia o reflejos de sol, leer ese cartel en movimiento es difícil casi para cualquiera.
- A quién le complica más: personas con baja visión, adultos mayores y gente que no es de la ciudad.
- Qué se espera del sistema: que la persona solo tenga que mirar hacia la calle y escuchar si el vehículo que viene le sirve.

## Qué hace el sistema paso a paso

- Toma los frames de la cámara o del video con OpenCV.
- Detecta los vehículos que se acercan y les pone un número de ID con ByteTrack, para no leer el mismo letrero cientos de veces.
- Localiza el letrero de línea dentro del vehículo y recorta solo esa zona (modelo YOLO26 entrenado con la clase letrero_linea).
- Arregla la imagen recortada: pasa a escala de grises, sube el contraste con CLAHE y limpia ruido y reflejos.
- Lee el código de la línea con OCR (Tesseract), por ejemplo 106, 212, Z o W.
- Vota entre varias lecturas seguidas del mismo vehículo y se queda con la que más se repite, para descartar lecturas erradas por el movimiento.
- Busca la línea en rutas_cbba.json y verifica si pasa por el destino del usuario.
- Avisa en pantalla (caja verde sobre el vehículo) y con voz: "Línea 106 aproximándose, sí pasa por El Correo".

## Cómo está armado el código

- train/train.py: entrena el detector con el dataset propio. Deja en variables sueltas la ruta al dataset, el modelo base, las épocas y el tamaño de imagen.
- aplicacion/app.py: la interfaz y todo el proceso en vivo. Botones para cámara, video y detener, y un campo para escribir el destino.
- aplicacion/rutas_cbba.json: el diccionario de líneas, con el tipo de vehículo, las palabras del letrero y los puntos por donde pasa.
- requirements.txt: dependencias (ultralytics, opencv, pytesseract, pyttsx3, Pillow).

## Datos: cómo se armó el dataset

- De dónde salieron las fotos y los videos: avenidas del eje central (Heroínas, Ayacucho, Oquendo, Blanco Galindo). Anotar fechas y horarios en que se grabó.
- Cuántas imágenes hay y cuántos letreros etiquetados. (completar con los números reales)
- Cómo se etiquetó: en Roboflow, una sola clase, letrero_linea, encerrando el cartel del parabrisas.
- Qué recortes difíciles entraron a propósito: letreros de lejos, con sol de frente, mojados por la lluvia, a media luz.
- Cómo se repartió el dataset en entrenamiento, validación y test (porcentajes de Roboflow).
- Qué aumentaciones se aplicaron y para qué (giros, brillo, ruido, para que el modelo aguante distintas condiciones).

## Entrenamiento del detector

- Modelo base: YOLO26n preentrenado, ajustado con el dataset propio (explicar por qué se eligió: más preciso y más rápido en CPU que YOLO11).
- Parámetros usados: épocas, tamaño de imagen (640), batch. (completar con los valores finales)
- En qué se entrenó: CPU o GPU, y cuánto tiempo tardó cada época. (completar)
- Resultados a mostrar: precisión, recall, mAP50 y mAP50-95, y la matriz de confusión.
- Qué tanto mejora el modelo con luz de día contra poca luz, con las pruebas hechas por separado.

## Lectura del letrero (OCR)

- Por qué se preprocesa: el texto del cartel es chico y el OCR falla con reflejos y perspectiva.
- Los pasos aplicados a cada recorte: grises, CLAHE, y lectura con Tesseract en modo de línea única.
- Cómo se limpia lo que devuelve el OCR: se queda solo con códigos cortos de números o letras.
- La votación por mayoría: se necesitan 5 lecturas válidas del mismo vehículo para dar la línea por buena, y qué pasaba sin ese filtro (lecturas cambiando entre frames).
- Errores típicos que se vieron: letras confundidas con números, lecturas vacías cuando el letrero queda tapado.

## Base de rutas y avisos

- Estructura de rutas_cbba.json: clave con el código de línea, tipo de vehículo, letrero_referencia y lista pasa_por.
- El punto fuerte del sistema: un letrero que solo dice "H. Vietnam – Universidad" igual sirve para ir a El Correo, porque se consulta el recorrido completo y no lo que dice el cartel.
- Cómo se busca el destino: comparación del texto escrito por el usuario contra los puntos de pasa_por.
- El aviso: caja verde sobre el vehículo, texto abajo en la ventana, y voz sin internet con pyttsx3 (espeak-ng).
- Que la voz se dispara una sola vez por vehículo, para no repetir el aviso en cada frame.

## Pruebas realizadas

- Prueba con video grabado de la calle: qué líneas se leyeron bien y cuáles no. (tabla o lista con los casos)
- Prueba en vivo con carteles impresos frente a la cámara: distancia mínima y máxima a la que lee.
- Pruebas de estrés: contraluz, reflejo en el parabrisas, letrero a media luz.
- Números simples que conviene reportar: de 10 vehículos pasando, cuántos se detectaron, cuántos se leyeron bien y cuántos avisos correctos salieron.
- Capturas de pantalla de la interfaz en los momentos de aviso.

## Límites vistos hasta ahora

- Más de 20 metros la lectura ya no es confiable sin cámara de mejor resolución o zoom.
- Reflejos fuertes en el parabrisas y conducción de noche sin luz frontal bajan los aciertos del OCR.
- Si el letrero está sucio o tapado por otro cartel, el OCR devuelve cualquier cosa y el filtro de votación tarda más en decidir.
- El dataset todavía es chico, así que el detector puede fallar con vehículos que no se parezcan a los de las fotos.

## Trabajo pendiente

- Cargar de 10 a 15 líneas piloto en rutas_cbba.json (ahora solo hay 2 de ejemplo).
- Crecer el dataset con fotos de más avenidas y de noche.
- Probar con los datos abiertos de transporte de Cochabamba (GTFS / OpenStreetMap) para completar los recorridos.
- Pensar en una versión para celular, que es donde realmente se usaría en la parada.

## Recursos usados

- Python 3.10 o superior, OpenCV, NumPy, Ultralytics (YOLO26), Tesseract OCR, pyttsx3.
- Roboflow para etiquetar y armar el dataset.
- Datos de referencia de rutas: GTFS y OpenStreetMap de Cochabamba.
- Computadora usada en las pruebas: (completar modelo y características).
