# core/pipeline.py
# M-06 — Result orchestration.
# Runs VQA and detection independently, isolates failures, builds the common result structure.
# Never raises to callers; always returns an AnalysisResult with status and warnings.

from dataclasses import dataclass, field
from typing import Optional, List
from PIL import Image
import hashlib
import time

from core.image_utils import prepare_image, draw_detections


@dataclass
class Warning:
    code: str
    source: str     # "vqa", "detection", "input", "system"
    message: str


@dataclass
class AnalysisResult:
    request_id: str
    question: str
    answer: Optional[str]
    detections: List[dict]
    annotated_image: Optional[Image.Image]
    warnings: List[Warning]
    status: str           # "success" | "partial" | "failure"
    module_status: dict
    errors: dict
    timings: dict
    models: dict
    image_size: Optional[tuple]


def run_analysis(
    image: Image.Image,
    question: str,
    vqa_model,
    detector,
    cfg,
) -> AnalysisResult:
    """
    Orchestrates the analysis pipeline.

    Steps:
      1. Generate request_id (stale-result guard).
      2. Prepare image (display copy + RGB model copy).
      3. Run VQA (if model available).
      4. Run detection (if model available).
      5. Draw annotated image if detections exist.
      6. Derive overall status from module states.
      7. Add warnings.
      8. Return AnalysisResult.

    Never raises; always returns a result, even if both modules fail.
    """

    # Request ID: fingerprint of image bytes + question (guards against stale results)
    request_id = hashlib.sha256((str(image.tobytes()) + question).encode()).hexdigest()[:16]

    # Initialise empty result
    result = AnalysisResult(
        request_id=request_id,
        question=question,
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

    t_start = time.time()

    try:
        # Prepare image
        prepared = prepare_image(image)
        result.image_size = prepared.original_size

        # --- VQA Module ---
        if vqa_model is None or not vqa_model.is_loaded:
            result.module_status["vqa"] = "disabled"
            result.errors["vqa"] = "VQA model is not loaded."
            result.warnings.append(Warning(
                "W-VQA-DISABLED",
                "vqa",
                "The VQA model isn't available. The answer could not be generated."
            ))
        else:
            result.models["vqa"] = vqa_model._checkpoint
            outcome = vqa_model.answer(prepared.model_image, question)
            result.timings["vqa"] = outcome.seconds

            if outcome.ok:
                result.answer = outcome.answer
                result.module_status["vqa"] = "success"
            else:
                result.module_status["vqa"] = "failed"
                result.errors["vqa"] = outcome.error
                result.warnings.append(Warning(
                    "W-VQA-FAILED",
                    "vqa",
                    "The VQA model couldn't produce an answer. " + (outcome.error or "")
                ))

        # --- Detection Module ---
        if detector is None or not detector.is_loaded:
            result.module_status["detection"] = "disabled"
            result.errors["detection"] = "Detector model is not loaded."
            result.warnings.append(Warning(
                "W-DET-DISABLED",
                "detection",
                "The object detector isn't available. No detections are shown."
            ))
        else:
            result.models["detection"] = detector._checkpoint
            outcome = detector.detect(prepared.model_image)
            result.timings["detection"] = outcome.seconds

            if outcome.ok:
                result.module_status["detection"] = "success"
                result.detections = outcome.detections

                if len(result.detections) == 0:
                    result.warnings.append(Warning(
                        "W-DET-NONE",
                        "detection",
                        "No objects from the detector's supported categories were found above the threshold."
                    ))
                else:
                    # Draw annotated image
                    result.annotated_image = draw_detections(
                        prepared.display_image,
                        result.detections
                    )
            else:
                result.module_status["detection"] = "failed"
                result.errors["detection"] = outcome.error
                result.warnings.append(Warning(
                    "W-DET-FAILED",
                    "detection",
                    "Object detection could not run. " + (outcome.error or "")
                ))

    except Exception as exc:
        # Unexpected orchestrator-level exception (F-17)
        result.warnings.append(Warning(
            "W-ORCHESTRATOR-ERROR",
            "system",
            f"An unexpected error occurred during analysis: {exc}"
        ))

    # Total timing
    result.timings["total"] = time.time() - t_start

    # Slow-run warning
    if result.timings["total"] > cfg.SLOW_THRESHOLD_SECONDS:
        result.warnings.append(Warning(
            "W-SLOW",
            "system",
            f"This analysis took {result.timings['total']:.1f} seconds (longer than usual). "
            "Larger images and computers without a GPU are slower."
        ))

    # Derive overall status
    result.status = _derive_status(result.module_status)

    return result


def _derive_status(module_status: dict) -> str:
    """
    Derive overall status from enabled module states.

    Rules:
      - All enabled modules success → "success"
      - At least one enabled module success AND at least one enabled module failed → "partial"
      - No enabled module success → "failure"
    """
    enabled_modules = []
    for name, state in module_status.items():
        if state != "disabled" and state != "not_run":
            enabled_modules.append(state)

    if not enabled_modules:
        return "failure"

    if all(s == "success" for s in enabled_modules):
        return "success"

    if any(s == "success" for s in enabled_modules) and any(s == "failed" for s in enabled_modules):
        return "partial"

    return "failure"
