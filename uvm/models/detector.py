# models/detector.py
# M-05 — YOLO object detection wrapper.
# Wraps the Ultralytics YOLO lightweight checkpoint.
# Never raises to callers; returns DetectionOutcome with ok=False on any failure.
# Normalises raw YOLO output into the common detection schema.

from dataclasses import dataclass, field
from typing import Optional, List
from PIL import Image
import time


@dataclass
class DetectionOutcome:
    ok: bool
    detections: List[dict]      # list of detection dicts — see schema below
    error: Optional[str]
    seconds: float

# Detection schema (each item in `detections`):
# {
#   "label":      str,          # predicted class label
#   "confidence": float,        # detector confidence 0.0–1.0
#   "box": {                    # pixel coords in the analysed image
#       "x1": int,
#       "y1": int,
#       "x2": int,
#       "y2": int,
#   }
# }


class Detector:
    """
    Wraps the Ultralytics YOLO checkpoint.

    Usage:
        det = Detector(checkpoint, device, confidence_threshold)
        det.load()
        outcome = det.detect(image)
    """

    def __init__(self, checkpoint: str, device: str, confidence_threshold: float):
        self._checkpoint           = checkpoint
        self._device               = device
        self._confidence_threshold = confidence_threshold
        self._model                = None

    def load(self):
        """
        Load the checkpoint.
        Raises on failure — the caller (app.py loader) decides how to handle.
        """
        from ultralytics import YOLO
        self._model = YOLO(self._checkpoint)
        # Move to device if CUDA is specified
        if "cuda" in self._device:
            self._model.to(self._device)

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def detect(self, image: Image.Image) -> DetectionOutcome:
        """
        Run object detection inference.
        Never raises; returns DetectionOutcome(ok=False) on any failure.
        ok=True with an empty detections list means the detector ran and found
        nothing above the threshold — a valid result, not a failure.
        """
        if not self.is_loaded:
            return DetectionOutcome(False, [], "Detector model is not loaded.", 0.0)

        try:
            t0 = time.time()
            results = self._model.predict(
                source=image,
                conf=self._confidence_threshold,
                verbose=False,
            )
            elapsed = time.time() - t0

            detections = []
            if results and len(results) > 0:
                result = results[0]
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # box.xyxy is shape [1, 4]; box.conf is shape [1]; box.cls is shape [1]
                        x1, y1, x2, y2 = (
                            int(box.xyxy[0][0]),
                            int(box.xyxy[0][1]),
                            int(box.xyxy[0][2]),
                            int(box.xyxy[0][3]),
                        )
                        confidence = float(box.conf[0])
                        class_id   = int(box.cls[0])
                        label      = result.names.get(class_id, str(class_id))

                        detections.append({
                            "label":      label,
                            "confidence": round(confidence, 4),
                            "box": {
                                "x1": x1,
                                "y1": y1,
                                "x2": x2,
                                "y2": y2,
                            }
                        })

            return DetectionOutcome(True, detections, None, elapsed)

        except Exception as exc:
            return DetectionOutcome(False, [], f"Detection inference error: {exc}", 0.0)
