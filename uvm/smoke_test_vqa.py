# smoke_test_vqa.py
# Quick standalone test to confirm the VQA checkpoint downloads and runs.
# Run ONCE before integrating into the app:
#     python smoke_test_vqa.py
# Delete this file before demo.

from PIL import Image
from transformers import BlipProcessor, BlipForQuestionAnswering
import torch, time

CHECKPOINT = "Salesforce/blip-vqa-base"
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"[smoke_test_vqa] Device: {device}")

print(f"[smoke_test_vqa] Loading {CHECKPOINT}...")
processor = BlipProcessor.from_pretrained(CHECKPOINT)
model = BlipForQuestionAnswering.from_pretrained(CHECKPOINT).to(device)
print("[smoke_test_vqa] Model loaded.")

# Create a test image — plain blue square
test_image = Image.new("RGB", (224, 224), color=(100, 149, 237))
test_question = "What colour is this image?"

print(f"[smoke_test_vqa] Running inference: '{test_question}'")
inputs = processor(images=test_image, text=test_question, return_tensors="pt").to(device)

t0 = time.time()
with torch.no_grad():
    output = model.generate(**inputs)
answer = processor.decode(output[0], skip_special_tokens=True)
elapsed = time.time() - t0

print(f"[smoke_test_vqa] Answer: '{answer}'  ({elapsed:.2f}s)")
print("[smoke_test_vqa] ✅ VQA checkpoint works. Delete this file before demo.")
