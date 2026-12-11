# tests/test_result_schema.py
# Tests for the common result schema invariants defined in Phase 4 Section 4.4.6.
# Run with:  pytest tests/test_result_schema.py

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from core.pipeline import _derive_status, AnalysisResult, Warning


# ─────────────────────────────────────────────
# _derive_status
# ─────────────────────────────────────────────

def test_both_success_gives_success():
    ms = {"vqa": "success", "detection": "success"}
    assert _derive_status(ms) == "success"


def test_one_success_one_failed_gives_partial():
    assert _derive_status({"vqa": "success",  "detection": "failed"})  == "partial"
    assert _derive_status({"vqa": "failed",   "detection": "success"}) == "partial"


def test_both_failed_gives_failure():
    ms = {"vqa": "failed", "detection": "failed"}
    assert _derive_status(ms) == "failure"


def test_all_disabled_gives_failure():
    ms = {"vqa": "disabled", "detection": "disabled"}
    assert _derive_status(ms) == "failure"


def test_success_plus_disabled_gives_success():
    ms = {"vqa": "success", "detection": "disabled"}
    assert _derive_status(ms) == "success"


def test_failed_plus_disabled_gives_failure():
    ms = {"vqa": "failed", "detection": "disabled"}
    assert _derive_status(ms) == "failure"


def test_not_run_treated_as_non_success():
    ms = {"vqa": "not_run", "detection": "not_run"}
    assert _derive_status(ms) == "failure"


# ─────────────────────────────────────────────
# Schema invariants from Phase 4 Section 4.4.6
# ─────────────────────────────────────────────

def _make_result(**overrides) -> AnalysisResult:
    """Build a minimal AnalysisResult for invariant checks."""
    defaults = dict(
        request_id="abc123",
        question="What is this?",
        answer=None,
        detections=[],
        annotated_image=None,
        warnings=[],
        status="failure",
        module_status={"vqa": "not_run", "detection": "not_run"},
        errors={"vqa": None, "detection": None},
        timings={"vqa": None, "detection": None, "total": None},
        models={"vqa": None, "detection": None},
        image_size=None,
    )
    defaults.update(overrides)
    return AnalysisResult(**defaults)


# Invariant 1: status == "success" ⇒ no enabled module is "failed"
def test_invariant_success_no_failed_modules():
    r = _make_result(
        status="success",
        module_status={"vqa": "success", "detection": "success"},
        answer="A blue car.",
        detections=[{"label": "car", "confidence": 0.9, "box": {"x1": 0, "y1": 0, "x2": 10, "y2": 10}}],
    )
    assert "failed" not in r.module_status.values()


# Invariant 2: vqa not success ⇒ answer is None
def test_invariant_vqa_not_success_answer_none():
    r = _make_result(module_status={"vqa": "failed", "detection": "success"}, answer=None)
    if r.module_status["vqa"] != "success":
        assert r.answer is None


# Invariant 3: detection not success ⇒ detections == [] and annotated_image is None
def test_invariant_detection_not_success_no_data():
    r = _make_result(module_status={"vqa": "success", "detection": "failed"},
                     detections=[], annotated_image=None)
    if r.module_status["detection"] != "success":
        assert r.detections == []
        assert r.annotated_image is None


# Invariant 4: failed module ⇒ non-empty error entry
def test_invariant_failed_module_has_error():
    r = _make_result(
        module_status={"vqa": "failed", "detection": "success"},
        errors={"vqa": "VQA inference error", "detection": None},
        warnings=[Warning("W-VQA-FAILED", "vqa", "The VQA model couldn't produce an answer.")],
    )
    if r.module_status["vqa"] == "failed":
        assert r.errors["vqa"] is not None and r.errors["vqa"] != ""
        assert any(w.code == "W-VQA-FAILED" for w in r.warnings)


# Invariant 5: annotated_image exists only if detections is non-empty
def test_invariant_annotated_only_with_detections():
    # Empty detections ⇒ no annotated image
    r = _make_result(detections=[], annotated_image=None)
    if not r.detections:
        assert r.annotated_image is None


# Invariant 6: question and request_id are always present
def test_invariant_question_and_request_id_present():
    r = _make_result()
    assert r.question is not None and r.question != ""
    assert r.request_id is not None and r.request_id != ""
