# models/vqa.py
# M-04 — Visual Question Answering model wrapper.
# Wraps the BLIP VQA checkpoint.
# Never raises to callers; returns VQAOutcome with ok=False on any failure.
# UI code (app.py) must not import torch or transformers directly.

from dataclasses import dataclass
from typing import Optional
from PIL import Image
import time


@dataclass
class VQAOutcome:
    ok: bool
    answer: Optional[str]
    error: Optional[str]
    seconds: float


class VQAModel:
    """
    Wraps the BLIP VQA checkpoint.

    Usage:
        model = VQAModel(checkpoint, device)
        model.load()          # once at application start
        outcome = model.answer(image, question)   # per request
    """

    def __init__(self, checkpoint: str, device: str):
        self._checkpoint  = checkpoint
        self._device      = device
        self._processor   = None
        self._model       = None

    def load(self):
        """
        Load the checkpoint from cache or download it.
        Raises on failure — the caller (app.py loader) decides how to handle.
        """
        from transformers import BlipProcessor, BlipForQuestionAnswering
        self._processor = BlipProcessor.from_pretrained(self._checkpoint)
        self._model     = (
            BlipForQuestionAnswering
            .from_pretrained(self._checkpoint)
            .to(self._device)
        )

    @property
    def is_loaded(self) -> bool:
        return self._model is not None and self._processor is not None

    def answer(self, image: Image.Image, question: str) -> VQAOutcome:
        """
        Run VQA inference.
        Never raises; returns VQAOutcome(ok=False) on any failure.
        ok=True guarantees answer is a non-empty string.
        """
        if not self.is_loaded:
            return VQAOutcome(False, None, "VQA model is not loaded.", 0.0)

        try:
            import torch

            inputs = self._processor(
                images=image,
                text=question,
                return_tensors="pt",
            ).to(self._device)

            t0 = time.time()
            with torch.no_grad():
                output = self._model.generate(**inputs)
            elapsed = time.time() - t0

            raw = self._processor.decode(output[0], skip_special_tokens=True)

            # An empty or whitespace-only return is treated as a failure (W-VQA-EMPTY)
            if not raw or not raw.strip():
                return VQAOutcome(
                    False, None,
                    "VQA returned an empty answer.",
                    elapsed
                )

            return VQAOutcome(True, raw.strip(), None, elapsed)

        except Exception as exc:
            return VQAOutcome(False, None, f"VQA inference error: {exc}", 0.0)
