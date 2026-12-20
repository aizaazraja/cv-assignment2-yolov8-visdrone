"""Real-time YOLOv8 demo (fine-tuned VisDrone model).
Run:  python demo_realtime.py --weights best.pt --source 0 --seconds 18 --out demo_video.mp4
source 0 = webcam; or give a video file / stream URL.
Press q to stop early.
"""
import argparse, time
import cv2
from ultralytics import YOLO

ap = argparse.ArgumentParser()
ap.add_argument("--weights", default="best.pt")
ap.add_argument("--source", default="0")
ap.add_argument("--seconds", type=float, default=18)
ap.add_argument("--out", default="demo_video.mp4")
ap.add_argument("--conf", type=float, default=0.25)
ap.add_argument("--imgsz", type=int, default=640)
a = ap.parse_args()

src = int(a.source) if a.source.isdigit() else a.source
model = YOLO(a.weights)
cap = cv2.VideoCapture(src)
if not cap.isOpened():
    raise SystemExit("Could not open source")

w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
writer = cv2.VideoWriter(a.out, cv2.VideoWriter_fourcc(*"mp4v"), 20, (w, h))

start = prev = time.time()
fps = 0.0
while time.time() - start < a.seconds:
    ok, frame = cap.read()
    if not ok:
        break
    res = model.predict(frame, conf=a.conf, imgsz=a.imgsz, verbose=False)[0]
    out = res.plot()  # boxes, class labels, confidence
    now = time.time()
    fps = 0.9 * fps + 0.1 * (1 / max(now - prev, 1e-6)) if fps else 1 / max(now - prev, 1e-6)
    prev = now
    cv2.putText(out, f"FPS: {fps:.1f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    writer.write(out)
    cv2.imshow("YOLOv8 fine-tuned - real-time", out)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release(); writer.release(); cv2.destroyAllWindows()
print("Saved", a.out)
