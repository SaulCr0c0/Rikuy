# 🚌 Ojo de Ruta — Asistente de Visión Artificial para Transporte Público en Cochabamba

Sistema de visión artificial en tiempo real diseñado para identificar líneas de transporte público (trufis y micros) en Cochabamba a partir de sus letreros frontales, cruzarlos con un diccionario local de recorridos y alertar de forma visual y auditiva si el vehículo pasa por el destino del usuario.

---

## 🎯 Problemática local

En el eje metropolitano de Cochabamba, el transporte público depende de cientos de líneas identificadas por carteles pequeños, colores y textos variables ubicados en el parabrisas. En horas pico, con tráfico denso, lluvia o reflejos de sol, leer un letrero en movimiento a 15–20 metros resulta difícil y representa una barrera crítica de accesibilidad para **personas con baja visión, adultos mayores y visitantes**.

---

## ⚙️ Arquitectura del sistema (Pipeline de Visión Artificial)

El sistema separa la **identificación visual** del **conocimiento geográfico** en dos capas:

1. **Captura de video:** Recepción de frames en tiempo real desde webcam, cámara móvil o video grabado en avenidas locales (`OpenCV`).
2. **Detección y seguimiento (*Tracking*) de vehículos:** Localización de vehículos que se aproximan y asignación de un ID único por vehículo para evitar lecturas duplicadas en cada frame (`YOLO11` + `ByteTrack`).
3. **Detección de Región de Interés (ROI):** Recorte preciso del letrero o placa de línea en el parabrisas mediante un modelo detector entrenado con un dataset propio de transporte cochabambino.
4. **Preprocesamiento de imagen:** Corrección de inclinación/perspectiva, escala de grises, mejora de contraste adaptativo (`CLAHE`) y reducción de ruido/reflejos para facilitar la lectura.
5. **Reconocimiento de texto (OCR) + Estabilización temporal:** Lectura del identificador principal de línea (ej. `106`, `212`, `Z`, `W`) y votación por mayoría a lo largo de varios frames consecutivos para descartar lecturas erróneas por movimiento.
6. **Cruce con diccionario local de rutas:** Consulta en `rutas_cbba.json` para verificar si la línea reconocida pasa por el destino elegido (aunque el letrero no mencione explícitamente ese punto).
7. **Alerta al usuario:** Resaltado visual en pantalla y notificación por voz offline (ej. *"Línea 106 aproximándose, sí pasa por El Correo"*).

---

## 🗺️ Cómo resuelve destinos no escritos en el letrero

Aunque un letrero solo muestre *"H. Vietnam – Universidad"*, la visión artificial identifica el **código de línea** y el sistema valida el recorrido completo en un archivo estructurado (compatible con datos abiertos GTFS/OpenStreetMap de Cochabamba):

```json
{
  "106": {
    "tipo": "Trufi",
    "letrero_referencia": ["H. Vietnam", "Universidad", "Cancha"],
    "pasa_por": [
      "Hospital Vietnam",
      "UMSS",
      "Av. Heroinas",
      "El Correo",
      "Plaza 14 de Septiembre",
      "Av. Ayacucho"
    ]
  },
  "212": {
    "tipo": "Trufi",
    "letrero_referencia": ["Quillacollo", "Blanco Galindo", "Cancha"],
    "pasa_por": [
      "Quillacollo",
      "Av. Blanco Galindo",
      "Av. Heroinas",
      "El Correo",
      "La Cancha"
    ]
  }
}
```

---

## 🛠️ Stack tecnológico

* **Lenguaje:** Python 3.10+
* **Procesamiento de imagen y video:** OpenCV (`cv2`), NumPy
* **Detección de objetos y ROI:** Ultralytics (YOLO11)
---

## 📋 Plan de trabajo (Fases)

- [ ] **Fase 1 — Dataset local:** Grabar videos y tomar fotos de trufis y micros en avenidas del eje central (Heroínas, Ayacucho, Oquendo, Blanco Galindo) y etiquetar la clase `letrero_linea`.
- [ ] **Fase 2 — Entrenamiento ROI:** Entrenar y validar el detector de letreros con YOLO11 midiendo precisión (`mAP`) en distintas condiciones de luz.
- [ ] **Fase 3 — Pipeline OCR y estabilización:** Implementar preprocesamiento en OpenCV, lectura con OCR y filtro de votación temporal para reducir falsos positivos.
- [ ] **Fase 4 — Lógica de rutas y voz:** Cargar de 10 a 15 líneas piloto en `rutas_cbba.json` e integrar la alerta auditiva no bloqueante.
- [ ] **Fase 5 — Validación y demo:** Pruebas con videos reales de calle y demostración en vivo en aula usando carteles físicos impresos frente a la cámara.

---

## 📌 Alcance y limitaciones del prototipo

* **Cobertura piloto:** El prototipo contempla inicialmente entre 10 y 15 líneas representativas del eje central de Cochabamba para validar la arquitectura completa.
* **Distancia y resolución:** La lectura efectiva depende de la resolución de la cámara y la distancia al vehículo; para condiciones de calle a más de 20 metros se requiere cámara de alta definición o lente con zoom óptico.
* **Condiciones extremas:** Reflejos intensos en el parabrisas, obstrucción parcial del letrero o conducción nocturna sin iluminación frontal pueden reducir la tasa de acierto del OCR.

