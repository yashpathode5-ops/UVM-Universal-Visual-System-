# config.py
# Centralised configuration for UVM (Universal Visual Machine).
# Import this module everywhere; never hardcode limits in other files.

# --- Upload limits ---
MAX_UPLOAD_BYTES = 10 * 1024 * 1024      # 10 MB
MAX_IMAGE_DIM    = 4096                  # pixels (width or height)
MAX_QUESTION_LEN = 500                   # characters

# --- Supported formats ---
ALLOWED_EXTENSIONS     = {"jpg", "jpeg", "png", "webp"}
ALLOWED_PILLOW_FORMATS = {"JPEG", "PNG", "WEBP"}

# --- Detector ---
CONFIDENCE_THRESHOLD = 0.25             # minimum detector confidence to include a detection

# --- Performance warning ---
SLOW_THRESHOLD_SECONDS = 30             # W-SLOW warning fires above this

# --- Model identifiers ---
# Update these if a different compatible checkpoint is confirmed.
VQA_CHECKPOINT        = "Salesforce/blip-vqa-base"
DETECTOR_CHECKPOINT   = "yolov8n.pt"    # lightweight nano checkpoint

# --- Device ---
# "auto"  → use CUDA if available, fall back to CPU
# "cpu"   → force CPU (use if CUDA causes memory errors)
# "cuda"  → force GPU (will fail if CUDA is not available)
DEVICE_PREFERENCE = "auto"
