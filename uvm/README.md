# UVM — Universal Visual Machine

**See it. Question it. Verify it.**

UVM is a general-purpose visual intelligence web application.  
Upload an image, ask a natural-language question, and explore the answer alongside
structured object-detection evidence from two separate pretrained AI models.

---

## What it does

1. You upload one image (JPG, PNG, or WEBP, up to 10 MB).
2. You ask a natural-language question about it.
3. UVM runs two pretrained models:
   - **BLIP VQA** — answers your question.
   - **YOLOv8n** — detects objects and returns their locations and detector confidence scores.
4. Results are shown in clearly separated sections so you can inspect what each model produced.

> Model outputs are predictions, not verified facts. Detector confidence describes each
> detection only — it is not a confidence score for the answer.

---

## Setup

### Requirements

- Python 3.10 or 3.11
- An internet connection on first run (to download model weights; ~1–2 GB total)
- 4 GB RAM minimum; 8 GB recommended
- GPU optional — CPU inference works but is slower (~30–60 s per analysis)

### Install

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install dependencies
pip install -r requirements.txt
```

### Run

```powershell
streamlit run app.py
```

The app opens at **http://localhost:8501**.

The first run downloads the BLIP VQA checkpoint (~1 GB) and the YOLOv8n weights (~6 MB).
Subsequent runs use the local cache.

---

## Running tests

```powershell
pytest tests/
```

The validation and schema tests run without a GPU and without downloading models.

---

## Project structure

```
uvm/
├── app.py                  # Streamlit interface (M-01, M-07)
├── config.py               # Shared constants and limits
├── requirements.txt
├── README.md
├── .gitignore
├── models/
│   ├── vqa.py              # BLIP VQA wrapper (M-04)
│   └── detector.py         # YOLO detector wrapper (M-05)
├── core/
│   ├── validation.py       # Upload and question validation (M-02)
│   ├── image_utils.py      # Preprocessing and annotation (M-03)
│   └── pipeline.py         # Result orchestration (M-06)
└── tests/
    ├── test_validation.py
    └── test_result_schema.py
```

---

## Configuration

Edit `config.py` to change:

| Setting | Default | Description |
|---|---|---|
| `MAX_UPLOAD_BYTES` | 10 MB | Maximum file size |
| `MAX_IMAGE_DIM` | 4096 px | Maximum image width or height |
| `MAX_QUESTION_LEN` | 500 chars | Maximum question length |
| `CONFIDENCE_THRESHOLD` | 0.25 | Minimum detector confidence |
| `VQA_CHECKPOINT` | `Salesforce/blip-vqa-base` | HuggingFace model identifier |
| `DETECTOR_CHECKPOINT` | `yolov8n.pt` | YOLO checkpoint filename |
| `DEVICE_PREFERENCE` | `auto` | `"auto"`, `"cpu"`, or `"cuda"` |

Set `DEVICE_PREFERENCE = "cpu"` if you get GPU memory errors.

---

## Known limitations

- The VQA model answers may be incomplete, vague, or incorrect.
- The detector recognises 80 COCO object categories — not every object in every image.
- Object detection and VQA are independent; they may appear to disagree.
- Visible text in images is not extracted (OCR is a future enhancement).
- First-run inference can take 1–2 minutes on a CPU-only machine.
- This application is an exploratory tool and must not be used for medical, legal,
  safety-critical, or other high-stakes decisions.

---

## Future enhancements

1. OCR to extract visible text
2. Image comparison
3. Downloadable analysis report
4. Region-focused questions
5. Additional visual-analysis models

---

## Development phases

This project was built through 8 phases documented in the `../` parent directory:

| Phase | Document |
|---|---|
| 1 — Idea | `idea.md` |
| 2 — Requirements | `UVM_Phase_2_Requirements_Analysis.md` |
| 3 — Planning | `UVM_Phase_3_Project_Planning.md` |
| 4 — System Design | `UVM_Phase_4_System_and_Technical_Design.md` |
| 5 — UI/UX | `ui/` (14 HTML mockups) |
| 6 — Development | This codebase |
| 7 — Testing | `pytest tests/` |
| 8 — Deployment | Follow this README |
