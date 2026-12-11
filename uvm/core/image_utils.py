# core/image_utils.py
# M-03 — Image preprocessing and annotation drawing.
# No model imports here.

from dataclasses import dataclass
from PIL import Image, ImageDraw, ImageFont


@dataclass
class PreparedImage:
    display_image: Image.Image   # original orientation, for preview and annotation
    model_image: Image.Image     # RGB, for passing to models
    original_size: tuple         # (width, height) of the analysed image


def prepare_image(image: Image.Image) -> PreparedImage:
    """
    Prepare an image for inference.

    - display_image: a copy of the input, used for preview and annotation.
    - model_image: RGB version for passing to both VQA and detection models.

    EXIF orientation is already corrected by validate_upload.
    Do NOT resize here; each model handles its own input sizing internally:
      - BLIP processor resizes automatically.
      - YOLO letterboxing resizes automatically.
    Manual resizing here would require coordinate remapping for bounding boxes.
    """
    display = image.copy()
    model   = image.convert("RGB")
    return PreparedImage(
        display_image=display,
        model_image=model,
        original_size=display.size,
    )


def draw_detections(
    image: Image.Image,
    detections: list,
    line_width: int = 3,
) -> Image.Image:
    """
    Draw bounding boxes and numbered labels on a copy of the image.

    Each detection must have keys:
      - "label": str
      - "confidence": float (0.0–1.0)
      - "box": dict with keys "x1", "y1", "x2", "y2" (pixel coordinates)

    Returns a new annotated image; the original is not modified.
    Box colours cycle through a fixed palette so adjacent boxes are distinguishable.
    """
    BOX_COLOURS = [
        "#0E8CF0",   # blue
        "#0ABFBF",   # teal
        "#F59E0B",   # amber
        "#EF4444",   # red
        "#8B5CF6",   # purple
        "#10B981",   # green
        "#EC4899",   # pink
        "#F97316",   # orange
    ]

    annotated = image.copy().convert("RGBA")
    overlay = Image.new("RGBA", annotated.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)

    for idx, det in enumerate(detections):
        colour = BOX_COLOURS[idx % len(BOX_COLOURS)]
        box = det["box"]
        x1, y1, x2, y2 = box["x1"], box["y1"], box["x2"], box["y2"]

        # Semi-transparent fill
        draw.rectangle(
            [x1, y1, x2, y2],
            fill=colour + "33",    # Pillow accepts 8-char hex RGBA
            outline=colour,
            width=line_width
        )

        # Numbered tag in top-left of box
        tag = str(idx + 1)
        tag_x = x1
        tag_y = max(0, y1 - 20)
        draw.rectangle([tag_x, tag_y, tag_x + 22, tag_y + 20], fill=colour)

        try:
            font = ImageFont.truetype("arial.ttf", 14)
        except Exception:
            font = ImageFont.load_default()

        draw.text((tag_x + 4, tag_y + 2), tag, fill="white", font=font)

    combined = Image.alpha_composite(annotated, overlay)
    return combined.convert("RGB")
