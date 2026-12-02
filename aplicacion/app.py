import json
import threading
import tkinter as tk
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from tkinter import filedialog

import cv2
import pyttsx3
from PIL import Image, ImageTk
from ultralytics import YOLO

BASE = Path(__file__).parent
MODELO = str(BASE.parent / "runs" / "detect" / "rikuy_runs" / "rikuy" / "weights" / "best.pt")
CAMARA = 0
RUTAS = BASE / "rutas_cbba.json"
VOTOS_MIN = 5

model = YOLO(MODELO)

with open(RUTAS, encoding="utf-8") as f:
    rutas = json.load(f)

cap = None
lecturas = defaultdict(list)
registrados = set()


def normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn")


def clave(texto):
    return normalizar(str(texto)).replace("linea_", "")


def pasa_por(linea, destino):
    b = clave(linea)
    d = normalizar(destino.strip())
    for k, v in rutas.items():
        if clave(k) != b:
            continue
        for p in v["pasa_por"]:
            if d == normalizar(p):
                return p
        for p in v["pasa_por"]:
            n = normalizar(p)
            if d in n or n in d:
                return p
    return None


def destino_en_rutas(destino):
    d = normalizar(destino.strip())
    if not d:
        return False
    for v in rutas.values():
        for p in v["pasa_por"]:
            n = normalizar(p)
            if d in n or n in d:
                return True
    return False


motor = pyttsx3.init()
turno = threading.Lock()


def decir(texto):
    def run():
        with turno:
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
    registrados.clear()


ventana = tk.Tk()
ventana.title("Rikuy")
ventana.configure(bg="white")
ventana.geometry("960x700")


def boton(padre, texto, comando):
    return tk.Button(
        padre,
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

destino_ok = tk.Label(barra, text="", bg="white", fg="#666666", font=("Arial", 9))
destino_ok.pack(side="left", padx=6)

pantalla = tk.Label(ventana, bg="white")
pantalla.pack(fill="both", expand=True, padx=12)

log = tk.Text(
    ventana,
    bg="white",
    fg="black",
    font=("Arial", 10),
    height=6,
    relief="flat",
    bd=1,
    highlightthickness=1,
    highlightbackground="#bbbbbb",
    state="disabled",
)
log.pack(fill="x", padx=12, pady=(12, 0))

estado = tk.Label(ventana, text="", bg="white", fg="black", font=("Arial", 11), anchor="w")
estado.pack(fill="x", padx=12, pady=12)


def registrar(texto):
    log.config(state="normal")
    log.insert("end", texto + "\n")
    log.see("end")
    log.config(state="disabled")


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


def validar_destino(_=None):
    d = entrada.get()
    if not d.strip():
        destino_ok.config(text="")
    elif destino_en_rutas(d):
        destino_ok.config(text="destino en la base")
    else:
        destino_ok.config(text="destino no esta en la base")


def actualizar():
    if cap is not None:
        ret, frame = cap.read()
        if not ret:
            detener()
            ventana.after(30, actualizar)
            return
        destino = entrada.get()
        res = model.track(frame, persist=True, tracker="bytetrack.yaml", conf=0.6, verbose=False)[0]
        for caja in res.boxes:
            if caja.id is None:
                continue
            x1, y1, x2, y2 = map(int, caja.xyxy[0])
            if x2 <= x1 or y2 <= y1:
                continue
            id = int(caja.id[0])
            clase = res.names[int(caja.cls[0])]
            lecturas[id] = (lecturas[id] + [clase])[-20:]
            votos = [v for v in lecturas[id] if v]
            linea = ""
            if len(votos) >= VOTOS_MIN:
                linea = Counter(votos).most_common(1)[0][0]
            corto = clave(linea)
            conocida = bool(corto) and any(clave(k) == corto for k in rutas)
            p = pasa_por(linea, destino) if (conocida and destino) else None
            color = (0, 0, 0)
            etiqueta = f"#{id} {corto}"
            if linea and not conocida:
                color = (120, 120, 120)
                etiqueta = f"#{id} ?"
            if p:
                color = (0, 150, 0)
            if linea and id not in registrados:
                registrados.add(id)
                if not conocida:
                    registrar("Se detecto un trufi de otra linea")
                elif p:
                    registrar(f'Se detecto un trufi {corto} y va a tu destino "{p}"')
                    estado.config(text=f"Linea {corto} — si pasa por {p}")
                    decir(f"Linea {corto} aproximandose, si pasa por {p}")
                elif destino:
                    registrar(f'Se detecto un trufi {corto} y no va a tu destino "{destino}"')
                    estado.config(text=f"Linea {corto} — no pasa por {destino}")
                else:
                    registrar(f"Se detecto un trufi {corto}")
                    estado.config(text=f"Linea {corto} detectada")
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(
                frame,
                etiqueta,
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


entrada.bind("<KeyRelease>", validar_destino)
ventana.protocol("WM_DELETE_WINDOW", cerrar)
ventana.after(30, actualizar)
ventana.mainloop()
