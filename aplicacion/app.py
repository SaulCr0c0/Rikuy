import json
import re
import threading
import tkinter as tk
from collections import Counter, defaultdict
from tkinter import filedialog

import cv2
import pytesseract
import pyttsx3
from PIL import Image, ImageTk
from ultralytics import YOLO

MODELO = ""
CAMARA = 0
RUTAS = "rutas_cbba.json"
VOTOS_MIN = 5

model = YOLO(MODELO)

with open(RUTAS, encoding="utf-8") as f:
    rutas = json.load(f)

cap = None
lecturas = defaultdict(list)
avisados = set()


def ocr(imagen):
    gris = cv2.cvtColor(imagen, cv2.COLOR_BGR2GRAY)
    gris = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8)).apply(gris)
    texto = pytesseract.image_to_string(gris, config="--psm 7")
    m = re.findall(r"[0-9A-Z]{1,4}", texto.upper())
    return m[0] if m else ""


def pasa_por(linea, destino):
    r = rutas.get(linea)
    if not r:
        return None
    d = destino.strip().lower()
    for p in r["pasa_por"]:
        if d in p.lower():
            return p
    return None


def decir(texto):
    def run():
        motor = pyttsx3.init()
        motor.say(texto)
        motor.runAndWait()

    threading.Thread(target=run, daemon=True).start()


def reiniciar():
    global cap
    if cap is not None:
        cap.release()
        cap = None
    model.predictor = None
    lecturas.clear()
    avisados.clear()


ventana = tk.Tk()
ventana.title("Ojo de Ruta")
ventana.configure(bg="white")
ventana.geometry("960x640")


def boton(texto, comando):
    return tk.Button(
        ventana,
        text=texto,
        command=comando,
        bg="white",
        fg="black",
        activebackground="#dddddd",
        relief="flat",
        bd=1,
        highlightthickness=1,
        highlightbackground="#bbbbbb",
        font=("Arial", 10),
        width=12,
    )


barra = tk.Frame(ventana, bg="white")
barra.pack(fill="x", padx=12, pady=12)

boton(barra, "Cámara", lambda: ver_camara()).pack(side="left", padx=(0, 6))
boton(barra, "Video", lambda: ver_video()).pack(side="left", padx=6)
boton(barra, "Detener", lambda: detener()).pack(side="left", padx=6)

tk.Label(barra, text="Destino", bg="white", font=("Arial", 10)).pack(side="left", padx=(24, 6))
entrada = tk.Entry(
    barra,
    font=("Arial", 10),
    bd=1,
    relief="flat",
    highlightthickness=1,
    highlightbackground="#bbbbbb",
    width=24,
)
entrada.pack(side="left")

pantalla = tk.Label(ventana, bg="white")
pantalla.pack(fill="both", expand=True, padx=12)

estado = tk.Label(ventana, text="", bg="white", fg="black", font=("Arial", 11), anchor="w")
estado.pack(fill="x", padx=12, pady=12)


def ver_camara():
    global cap
    reiniciar()
    cap = cv2.VideoCapture(CAMARA)


def ver_video():
    global cap
    ruta = filedialog.askopenfilename()
    if not ruta:
        return
    reiniciar()
    cap = cv2.VideoCapture(ruta)


def detener():
    reiniciar()
    estado.config(text="")


def cerrar():
    reiniciar()
    ventana.destroy()


def actualizar():
    if cap is not None:
        ret, frame = cap.read()
        if not ret:
            detener()
            ventana.after(30, actualizar)
            return
        destino = entrada.get()
        res = model.track(frame, persist=True, tracker="bytetrack.yaml", verbose=False)[0]
        for caja in res.boxes:
            if caja.id is None:
                continue
            x1, y1, x2, y2 = map(int, caja.xyxy[0])
            if x2 <= x1 or y2 <= y1:
                continue
            id = int(caja.id[0])
            lecturas[id] = (lecturas[id] + [ocr(frame[y1:y2, x1:x2])])[-20:]
            votos = [v for v in lecturas[id] if v]
            linea = ""
            if len(votos) >= VOTOS_MIN:
                linea = Counter(votos).most_common(1)[0][0]
            color = (0, 0, 0)
            if linea and destino:
                p = pasa_por(linea, destino)
                if p:
                    color = (0, 150, 0)
                    if id not in avisados:
                        avisados.add(id)
                        estado.config(text=f"Linea {linea} — si pasa por {p}")
                        decir(f"Linea {linea} aproximandose, si pasa por {p}")
                else:
                    estado.config(text=f"Linea {linea} — no pasa por {destino}")
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame,
                f"#{id} {linea}",
                (x1, max(y1 - 8, 16)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                color,
                2,
            )
        img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        pantalla.imgtk = ImageTk.PhotoImage(image=img)
        pantalla.configure(image=pantalla.imgtk)
    ventana.after(30, actualizar)


ventana.protocol("WM_DELETE_WINDOW", cerrar)
ventana.after(30, actualizar)
ventana.mainloop()
