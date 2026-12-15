"""
นับแบบของเคลื่อนที่ผ่านเส้น:
  python count.py --source 0 --mode line --line 0.5,0,0.5,1
นับของที่วางนิ่งในภาพ/วิดีโอ:
  python count.py --source photo.jpg --mode static
"""
import argparse, os, time, threading
import cv2, requests
from dotenv import load_dotenv
from ultralytics import YOLO
from geometry import crossing

load_dotenv()
ap = argparse.ArgumentParser()
ap.add_argument("--source", default="0")
ap.add_argument("--model", default="models/best.pt")
ap.add_argument("--mode", choices=["line", "static"], default="line")
ap.add_argument("--line", default="0.5,0,0.5,1", help="x1,y1,x2,y2 เป็นสัดส่วน 0-1")
ap.add_argument("--conf", type=float, default=0.4)
ap.add_argument("--push-every", type=int, default=10, help="วินาที (0=ไม่ส่ง)")
ap.add_argument("--no-show", action="store_true")
a = ap.parse_args()

SB_URL, SB_KEY = os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY")
CAM = os.getenv("CAMERA_NAME", "cam1")
src = int(a.source) if a.source.isdigit() else a.source
model = YOLO(a.model)
is_image = isinstance(src, str) and src.lower().endswith((".jpg", ".jpeg", ".png", ".bmp", ".webp"))
lx1, ly1, lx2, ly2 = [float(v) for v in a.line.split(",")]

threads = []

def push(row):
    if not (SB_URL and SB_KEY):
        return
    def _go():
        try:
            requests.post(f"{SB_URL}/rest/v1/counts", timeout=8,
                headers={"apikey": SB_KEY, "Authorization": f"Bearer {SB_KEY}",
                         "Content-Type": "application/json"}, json=row)
        except Exception as e:
            print("push error:", e)
    t = threading.Thread(target=_go, daemon=True)
    t.start()
    threads.append(t)

total_in = total_out = 0
last_pt = {}
last_push = 0
current = 0

for r in model.track(source=src, stream=True, persist=True, conf=a.conf,
                     tracker="bytetrack.yaml", verbose=False):
    frame = r.orig_img.copy()
    h, w = frame.shape[:2]
    line = (lx1 * w, ly1 * h, lx2 * w, ly2 * h)
    boxes = r.boxes
    current = len(boxes)

    if a.mode == "line" and boxes.id is not None:
        for box, tid in zip(boxes.xyxy.tolist(), boxes.id.int().tolist()):
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            prev = last_pt.get(tid)
            if prev is not None:
                c = crossing(prev, (cx, cy), line)
                if c > 0: total_in += 1
                elif c < 0: total_out += 1
            last_pt[tid] = (cx, cy)

    if not a.no_show:
        for b in boxes.xyxy.tolist():
            cv2.rectangle(frame, (int(b[0]), int(b[1])), (int(b[2]), int(b[3])), (0, 255, 0), 2)
        if a.mode == "line":
            cv2.line(frame, (int(line[0]), int(line[1])), (int(line[2]), int(line[3])), (0, 0, 255), 3)
            txt = f"IN {total_in}  OUT {total_out}  now {current}"
        else:
            txt = f"COUNT {current}"
        cv2.putText(frame, txt, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 0), 3)
        cv2.imshow("counter", frame)
        if cv2.waitKey(0 if is_image else 1) & 0xFF == ord("q"):
            break

    if a.push_every and time.time() - last_push >= a.push_every:
        last_push = time.time()
        push({"camera": CAM, "mode": a.mode, "total_in": total_in,
              "total_out": total_out, "current": current})

if a.push_every:  # ส่งยอดสุดท้ายก่อนปิด
    push({"camera": CAM, "mode": a.mode, "total_in": total_in,
          "total_out": total_out, "current": current})
for t in threads:
    t.join(timeout=10)
print(f"สรุป IN={total_in} OUT={total_out}")
