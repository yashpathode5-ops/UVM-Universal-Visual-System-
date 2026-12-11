# smoke_test_detector.py
# Quick standalone test to confirm the YOLO checkpoint downloads and runs.
# Run ONCE before integrating into the app:
#     python smoke_test_detector.py
# Delete this file before demo.

from PIL import Image
from ultralytics import YOLO
import time

CHECKPOINT = "yolov8n.pt"
print(f"[smoke_test_det] Loading {CHECKPOINT}...")
model = YOLO(CHECKPOINT)
print("[smoke_test_det] Model loaded.")

# Create a test image — small colour patch
test_image = Image.new("RGB", (640, 480), color=(180, 220, 180))
print("[smoke_test_det] Running inference on blank test image...")

t0 = time.time()
results = model.predict(source=test_image, conf=0.25, verbose=False)
elapsed = time.time() - t0

num_det = len(results[0].boxes) if results and results[0].boxes else 0
print(f"[smoke_test_det] Detections: {num_det}  ({elapsed:.2f}s)")
print(f"[smoke_test_det] Classes supported: {len(model.names)}")
print("[smoke_test_det] ✅ Detector checkpoint works. Delete this file before demo.")
