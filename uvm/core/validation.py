# core/validation.py
# M-02 — Upload and question validation.
# No model imports here. Only standard library and Pillow.

from dataclasses import dataclass
from typing import Optional
from PIL import Image, ImageOps
import io


@dataclass
class ValidationResult:
    ok: bool
    image: Optional[Image.Image]
    error_code: str
    message: str


@dataclass
class QuestionResult:
    ok: bool
    cleaned: Optional[str]
    error_code: str
    message: str


def validate_upload(file_name: str, data: bytes, cfg) -> ValidationResult:
    """
    Validate a raw uploaded image file.

    Validation order (cheapest checks first):
      1. Data presence
      2. File extension
      3. File size (before decode)
      4. Image header / lazy decode (catches obviously corrupt files)
      5. Decoded Pillow format in allowed set
      6. Pixel dimensions (from header; still no full decode)
      7. Full pixel decode (confirms data is not truncated)

    Returns ValidationResult(ok=True, image=PIL.Image) on success, or
    ValidationResult(ok=False, image=None, error_code, message) on failure.
    EXIF orientation is corrected before returning the image.
    """

    # 1. Data presence
    if not data:
        return ValidationResult(
            False, None, "E-IMG-MISSING",
            "Please upload an image to analyse."
        )

    # 2. Extension check (not trusted alone; must pass full decode too)
    ext = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    if ext not in cfg.ALLOWED_EXTENSIONS:
        return ValidationResult(
            False, None, "E-IMG-TYPE",
            "This file type isn't supported. Use JPG, PNG, or WEBP."
        )

    # 3. Size check before any decode
    if len(data) > cfg.MAX_UPLOAD_BYTES:
        return ValidationResult(
            False, None, "E-IMG-SIZE",
            f"Image is larger than 10 MB. Please use a smaller file."
        )

    # 4. Header (lazy) decode — catches obviously corrupt files cheaply
    try:
        with Image.open(io.BytesIO(data)) as probe:
            fmt    = probe.format
            width  = probe.width
            height = probe.height
    except Exception:
        return ValidationResult(
            False, None, "E-IMG-CORRUPT",
            "This file couldn't be read as an image."
        )

    # 5. Pillow format must be in the allowed set
    if fmt not in cfg.ALLOWED_PILLOW_FORMATS:
        return ValidationResult(
            False, None, "E-IMG-TYPE",
            "This file type isn't supported. Use JPG, PNG, or WEBP."
        )

    # 6. Dimension check from header (no full pixel decode yet)
    if width > cfg.MAX_IMAGE_DIM or height > cfg.MAX_IMAGE_DIM:
        return ValidationResult(
            False, None, "E-IMG-DIM",
            f"Image dimensions exceed {cfg.MAX_IMAGE_DIM} × {cfg.MAX_IMAGE_DIM} px."
        )

    # 7. Full decode — confirms the pixel data is not truncated or corrupt.
    #    Set MAX_IMAGE_PIXELS to guard against decompression-bomb inputs.
    try:
        Image.MAX_IMAGE_PIXELS = cfg.MAX_IMAGE_DIM * cfg.MAX_IMAGE_DIM
        image = Image.open(io.BytesIO(data))
        image.load()
        image = ImageOps.exif_transpose(image)  # correct orientation
    except Exception:
        return ValidationResult(
            False, None, "E-IMG-CORRUPT",
            "This file couldn't be read as an image."
        )

    return ValidationResult(True, image, "", "")


def validate_question(text: str, cfg) -> QuestionResult:
    """
    Validate and clean a question string.
    Strips leading/trailing whitespace and collapses internal whitespace.
    Returns QuestionResult(ok=True, cleaned) on success, or
    QuestionResult(ok=False, error_code, message) on failure.
    """
    cleaned = " ".join(text.split())  # strip + collapse internal whitespace

    if not cleaned:
        return QuestionResult(
            False, None, "E-Q-EMPTY",
            "Please enter a question about the image."
        )

    if len(cleaned) > cfg.MAX_QUESTION_LEN:
        return QuestionResult(
            False, None, "E-Q-LONG",
            f"Question is too long (max {cfg.MAX_QUESTION_LEN} characters)."
        )

    return QuestionResult(True, cleaned, "", "")
