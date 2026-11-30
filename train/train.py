from ultralytics import YOLO

DATA = ""
MODELO = "yolo26n.pt"
EPOCAS = 100
IMG = 640

model = YOLO(MODELO)

model.train(data=DATA, epochs=EPOCAS, imgsz=IMG)

model.val()
