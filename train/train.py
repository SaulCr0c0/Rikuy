from pathlib import Path

from ultralytics import YOLO

DATA = Path(__file__).parent / "LineasDeTrufiCochabamba.v2i.yolo26" / "data.yaml"

def main():
    model = YOLO("yolo26n.pt")
    model.train(
        data=DATA,
        epochs=300,
        patience=50,
        imgsz=640,
        batch=16,
        device=0,
        workers=8,
        cos_lr=True,
        project="rikuy_runs",
        name="rikuy",
        plots=True,
    )


if __name__ == "__main__":
    main()
