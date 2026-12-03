from pathlib import Path

from ultralytics import YOLO

DATA = Path(__file__).parent / "LineasDeTrufiCochabamba.v2i.yolo26" / "data.yaml"


def main():
    model = YOLO("yolo26n.pt")
    model.train(
        data=DATA,
        # --- entrenamiento ---
        # mas epocas con early stopping: da tiempo de converger sin memorizar,
        # patience corta frenaba en pleno aprendizaje
        epochs=300,
        patience=50,
        imgsz=640,
        batch=16,
        device=0,
        workers=8,
        # --- optimizacion ---
        # AdamW con lr bajo converge mejor que SGD en datasets pequenos
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        cos_lr=True,
        # --- regularizacion ---
        # sin esto el modelo memoriza las 107 fotos y luego detecta "trufis"
        # en cualquier vehiculo de la calle
        dropout=0.1,
        weight_decay=0.001,
        # --- aumento de datos ---
        # variaciones de luz, angulo y encuadre para que generalice
        degrees=10.0,
        translate=0.15,
        scale=0.5,
        shear=2.0,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        fliplr=0.5,
        mosaic=1.0,
        close_mosaic=15,
        # --- salida ---
        # misma ruta que usa aplicacion/app.py para cargar best.pt
        project="rikuy_runs",
        name="rikuy",
        plots=True,
    )


if __name__ == "__main__":
    main()
