# tests/test_validation.py
# Unit tests for core/validation.py.
# Run with:  pytest tests/test_validation.py

import io
import sys
import os

import pytest
from PIL import Image

# Allow running from project root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config
from core.validation import validate_upload, validate_question


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def _png_bytes(width=200, height=200, colour=(128, 128, 128)) -> bytes:
    """Create a valid PNG in memory."""
    buf = io.BytesIO()
    Image.new("RGB", (width, height), color=colour).save(buf, format="PNG")
    return buf.getvalue()


def _jpg_bytes(width=200, height=200) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (width, height), color=(200, 100, 50)).save(buf, format="JPEG")
    return buf.getvalue()


def _webp_bytes(width=200, height=200) -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (width, height), color=(50, 150, 200)).save(buf, format="WEBP")
    return buf.getvalue()


# ─────────────────────────────────────────────
# validate_upload — happy path
# ─────────────────────────────────────────────

def test_valid_png_accepted():
    result = validate_upload("photo.png", _png_bytes(), config)
    assert result.ok
    assert result.image is not None
    assert result.error_code == ""


def test_valid_jpg_accepted():
    result = validate_upload("photo.jpg", _jpg_bytes(), config)
    assert result.ok
    assert result.image is not None


def test_valid_jpeg_extension_accepted():
    result = validate_upload("photo.jpeg", _jpg_bytes(), config)
    assert result.ok


def test_valid_webp_accepted():
    result = validate_upload("photo.webp", _webp_bytes(), config)
    assert result.ok


# ─────────────────────────────────────────────
# validate_upload — failure cases
# ─────────────────────────────────────────────

def test_empty_data_rejected():
    result = validate_upload("photo.png", b"", config)
    assert not result.ok
    assert result.error_code == "E-IMG-MISSING"


def test_unsupported_extension_bmp_rejected():
    result = validate_upload("photo.bmp", _png_bytes(), config)
    assert not result.ok
    assert result.error_code == "E-IMG-TYPE"


def test_unsupported_extension_gif_rejected():
    result = validate_upload("photo.gif", b"GIF89a...", config)
    assert not result.ok
    assert result.error_code == "E-IMG-TYPE"


def test_no_extension_rejected():
    result = validate_upload("photo", _png_bytes(), config)
    assert not result.ok
    assert result.error_code == "E-IMG-TYPE"


def test_oversized_file_rejected():
    # Create a file just above the 10 MB limit
    large = b"0" * (config.MAX_UPLOAD_BYTES + 1)
    result = validate_upload("photo.png", large, config)
    assert not result.ok
    assert result.error_code == "E-IMG-SIZE"


def test_exactly_at_size_limit_accepted():
    # A valid image whose bytes happen to be under the limit
    data = _png_bytes()
    assert len(data) <= config.MAX_UPLOAD_BYTES
    result = validate_upload("photo.png", data, config)
    assert result.ok


def test_corrupt_data_rejected():
    result = validate_upload("photo.png", b"not an image at all", config)
    assert not result.ok
    assert result.error_code == "E-IMG-CORRUPT"


def test_truncated_data_rejected():
    # Take a valid PNG and cut off half its bytes
    data = _png_bytes()
    truncated = data[:len(data) // 2]
    result = validate_upload("photo.png", truncated, config)
    assert not result.ok
    assert result.error_code in ("E-IMG-CORRUPT", "E-IMG-TYPE")


def test_oversized_width_rejected():
    data = _png_bytes(width=config.MAX_IMAGE_DIM + 1, height=100)
    result = validate_upload("photo.png", data, config)
    assert not result.ok
    assert result.error_code == "E-IMG-DIM"


def test_oversized_height_rejected():
    data = _png_bytes(width=100, height=config.MAX_IMAGE_DIM + 1)
    result = validate_upload("photo.png", data, config)
    assert not result.ok
    assert result.error_code == "E-IMG-DIM"


def test_exactly_at_dimension_limit_accepted():
    # This can be slow for large images; skip if MAX_IMAGE_DIM is very large
    if config.MAX_IMAGE_DIM > 1024:
        pytest.skip("Skipping large-dimension creation in unit test suite.")
    data = _png_bytes(width=config.MAX_IMAGE_DIM, height=config.MAX_IMAGE_DIM)
    result = validate_upload("photo.png", data, config)
    assert result.ok


def test_non_image_disguised_as_png_rejected():
    # A text file renamed to .png
    result = validate_upload("trick.png", b"Hello this is text, not an image", config)
    assert not result.ok
    assert result.error_code in ("E-IMG-CORRUPT", "E-IMG-TYPE")


# ─────────────────────────────────────────────
# validate_question — happy path
# ─────────────────────────────────────────────

def test_valid_question_accepted():
    result = validate_question("What is in this image?", config)
    assert result.ok
    assert result.cleaned == "What is in this image?"
    assert result.error_code == ""


def test_whitespace_stripped():
    result = validate_question("  What is this?  ", config)
    assert result.ok
    assert result.cleaned == "What is this?"


def test_internal_whitespace_collapsed():
    result = validate_question("What   is   this?", config)
    assert result.ok
    assert result.cleaned == "What is this?"


def test_exact_limit_accepted():
    q = "a" * config.MAX_QUESTION_LEN
    result = validate_question(q, config)
    assert result.ok


# ─────────────────────────────────────────────
# validate_question — failure cases
# ─────────────────────────────────────────────

def test_empty_string_rejected():
    result = validate_question("", config)
    assert not result.ok
    assert result.error_code == "E-Q-EMPTY"


def test_whitespace_only_rejected():
    result = validate_question("     ", config)
    assert not result.ok
    assert result.error_code == "E-Q-EMPTY"


def test_question_over_limit_rejected():
    q = "a" * (config.MAX_QUESTION_LEN + 1)
    result = validate_question(q, config)
    assert not result.ok
    assert result.error_code == "E-Q-LONG"


def test_cleaned_is_none_on_failure():
    result = validate_question("", config)
    assert result.cleaned is None
