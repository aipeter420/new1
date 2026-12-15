"""เทรนโมเดล: python train.py --data dataset/data.yaml --epochs 100"""
import argparse, shutil
from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="dataset/data.yaml")
ap.add_argument("--base", default="yolov8n.pt")  # n เร็ว, s/m แม่นกว่า
ap.add_argument("--epochs", type=int, default=100)
ap.add_argument("--imgsz", type=int, default=640)
ap.add_argument("--batch", type=int, default=16)
a = ap.parse_args()

model = YOLO(a.base)
model.train(data=a.data, epochs=a.epochs, imgsz=a.imgsz, batch=a.batch,
            project="runs", name="counter", exist_ok=True)
shutil.copy("runs/counter/weights/best.pt", "models/best.pt")
print("เสร็จแล้ว -> models/best.pt")
