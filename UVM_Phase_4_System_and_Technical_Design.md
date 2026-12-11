# UVM (Universal Visual Machine)

# Phase 4 — System and Technical Design

**Project category:** General-purpose Visual Intelligence
**Project type:** AI-powered web application
**Tagline:** *See it. Question it. Verify it.*
**Phase status:** Design prepared from Phases 1–3. No implementation or testing has been performed; nothing in this document claims that any component already works.
**Source basis:** `idea.md`, `UVM_Phase_2_Requirements_Analysis.md`, `UVM_Phase_3_Project_Planning.md`, and Phase 4 of `development_model_uvm.md`.

---

## Table of Contents

1. [Purpose and design inputs](#40-purpose-and-design-inputs)
2. [Step 1 — High-level architecture](#41-step-1--high-level-architecture)
3. [Step 2 — Module responsibilities](#42-step-2--module-responsibilities)
4. [Step 3 — Data flow](#43-step-3--data-flow)
5. [Step 4 — Common result structure](#44-step-4--common-result-structure)
6. [Step 5 — Evidence policy](#45-step-5--evidence-policy)
7. [Step 6 — Failure handling](#46-step-6--failure-handling)
8. [Step 7 — Model lifecycle](#47-step-7--model-lifecycle)
9. [Supporting technical design](#48-supporting-technical-design)
10. [Step 8 — Design review against requirements](#49-step-8--design-review-against-requirements)
11. [Deliverables, exit criteria and gate](#410-phase-4-deliverables)
12. [Open decisions and hand-off to Phase 5](#413-open-decisions-and-hand-off-to-phase-5)

---

## 4.0 Purpose and design inputs

### Purpose

Define **how the UVM components communicate** before the main implementation begins: what each module receives, what it returns, how results are combined, how evidence is presented honestly, and how failures are contained.

### Inputs carried forward

| Source | What this phase takes from it |
|---|---|
| Phase 1 (`idea.md`) | Two complementary capabilities (VQA + object detection); differentiator is *structured, inspectable visual analysis*; limitations must be communicated. |
| Phase 2 | FR-01–FR-22, NFR-01–NFR-12, input limits (10 MB, 4096 × 4096, 500 characters), common result structure, evidence policy, AC-01–AC-18. |
| Phase 3 | Modules M-01–M-08, project structure, staged implementation order (A–F), risks, checkpoints CP-00–CP-06. |

### Design principles

| # | Principle | Consequence in the design |
|---|---|---|
| P1 | **Protect the core path first** | VQA path is designed to work with the detector entirely absent. |
| P2 | **Never fabricate output** | Every output field is either real model output or an explicit "not available" state. |
| P3 | **Separate by source** | VQA and detector outputs travel and display separately; their confidences are never merged. |
| P4 | **Isolate failures** | Each model sits behind a wrapper that returns a result object instead of raising. |
| P5 | **Keep UI and models apart** | Streamlit code never imports PyTorch/Ultralytics directly. |
| P6 | **Stay small** | No database, API server, queue, or authentication layer (Section 4.9.3). |
| P7 | **Process in memory** | Uploaded images are not written to disk or sent to a remote service by UVM code. |

### Fixed constraints (from earlier phases)

- One image and one question per request.
- Pretrained models only; no training.
- Local, single-user Streamlit prototype.
- Not a medical, legal, safety-critical, or other high-stakes system.

---

## 4.1 Step 1 — High-level architecture

### 4.1.1 Layered architecture

UVM is a single Python process with four layers. Dependencies point **downwards only**; no lower layer imports a higher one.

```mermaid
flowchart TB
    User(["User"])

    subgraph L1["Layer 1 - Presentation"]
        UI["M-01 Streamlit Interface (app.py)"]
        DISP["M-07 Evidence and Result Display"]
    end

    subgraph L2["Layer 2 - Application Logic (core/)"]
        VAL["M-02 Upload and Validation"]
        PRE["M-03 Image Preprocessing"]
        ORCH["M-06 Result Orchestration (pipeline.py)"]
    end

    subgraph L3["Layer 3 - Model Wrappers (models/)"]
        VQA["M-04 VQA Module (BLIP candidate)"]
        DET["M-05 Detection Module (lightweight YOLO)"]
    end

    subgraph L4["Layer 4 - Runtime and Libraries"]
        TORCH["PyTorch + Transformers"]
        ULTRA["Ultralytics YOLO"]
        IMG["Pillow + OpenCV"]
        CACHE["Streamlit resource cache"]
    end

    User --> UI
    UI --> VAL
    VAL --> PRE
    UI --> ORCH
    ORCH --> VQA
    ORCH --> DET
    ORCH --> DISP
    DISP --> User
    VQA --> TORCH
    DET --> ULTRA
    VAL --> IMG
    PRE --> IMG
    VQA -.loaded via.-> CACHE
    DET -.loaded via.-> CACHE
```

> M-08 (Error handling and testing) is a cross-cutting concern, not a layer. It appears as wrapper-level exception containment (Section 4.6) and the `tests/` directory.

### 4.1.2 Logical data-flow architecture

This is the Phase 4 refinement of the architecture diagram in the development model.

```mermaid
flowchart TD
    A(["User"]) --> B["Streamlit Interface"]
    B --> C["Image Upload and Validation"]
    C -->|valid image| D["Image Preprocessing"]
    C -->|invalid| ERR1["Validation error shown to user"]
    D --> E["YOLO Object Detection"]
    D --> F["VQA Model"]
    E --> G["Detected objects, boxes, detector confidence"]
    F --> H["Natural-language answer"]
    G --> I["Result Orchestration"]
    H --> I
    I --> J["Answer and Evidence Panel"]
    J --> A
```

### 4.1.3 Execution model: logical parallelism, physical sequencing

The two analysis branches are **logically independent** (neither consumes the other's output). In the prototype they run **sequentially in one process**:

1. **VQA first**, because it protects the core path (P1; Stage C before Stage D in Phase 3).
2. **Detection second.**

Rationale: parallel inference on one laptop-class machine would compete for the same CPU/GPU memory (risk R-04), complicate error handling, and add threading concerns inside Streamlit for little gain. Because the modules share no state, either could later move to a thread or process without changing the data contracts.

### 4.1.4 Deployment view (target: local machine)

```mermaid
flowchart LR
    subgraph Client["Browser (localhost)"]
        B["Streamlit web page"]
    end

    subgraph Host["Development laptop - single Python process"]
        S["Streamlit server (app.py)"]
        C["core/ modules"]
        M["models/ wrappers"]
        W[("Model weights - local cache")]
        S --> C --> M --> W
    end

    HF["Model hub / package index"]

    B <-->|"HTTP on localhost"| S
    HF -.->|"first run only: download weights"| W
```

- Network is needed **only** for first-time weight download. After weights are cached, the demo works offline (Phase 3 risk: no internet during demonstration).
- No persistent database, cloud storage, or external inference API.

---

## 4.2 Step 2 — Module responsibilities

### 4.2.1 Responsibility table

| ID | Module | File | Responsible for | Explicitly **not** responsible for |
|---|---|---|---|---|
| M-01 | User interface | `app.py` | Upload widget, preview, question field, **Analyse** action, processing indicator, session-state handling, calling the pipeline, passing results to display. | Model code, validation rules, result assembly. |
| M-02 | Upload and validation | `core/validation.py` | Presence, extension/format, file size, safe decode, pixel dimensions, question presence and length. Returns a validated image or a coded error. | Resizing for models, running inference. |
| M-03 | Image preprocessing | `core/image_utils.py` | EXIF orientation correction, RGB conversion, retaining the original display image, drawing detection boxes from schema data. | Choosing detections, deciding what to display. |
| M-04 | Visual question answering | `models/vqa.py` | Loading the VQA checkpoint, model-specific input formatting, running inference, returning a `VQAOutcome`. | UI messages, detector logic, answer confidence claims. |
| M-05 | Object detection | `models/detector.py` | Loading the YOLO checkpoint, inference, normalising raw output to the detection schema, applying the confidence threshold. | Annotating images (done by M-03), commenting on the VQA answer. |
| M-06 | Result orchestration | `core/pipeline.py` | Calling M-04 and M-05, isolating their failures, building the common result, deriving `status`, adding warnings and timings. | Rendering, loading models. |
| M-07 | Evidence and result display | `app.py` (render functions; may be split into `ui/` later) | Rendering answer, annotated image, detection table, warnings and limitation notes in separate labelled sections. | Computing or altering any result value. |
| M-08 | Error handling and testing | cross-cutting; `tests/` | Wrapper-level exception containment, readable messages, schema tests, validation tests, regression log. | — |

### 4.2.2 Responsibility rules

1. **UI contains no model code.** `app.py` calls `pipeline.run_analysis()` and never imports `torch`, `transformers`, or `ultralytics`.
2. **Models contain no UI code.** `models/*.py` never import `streamlit` for display. (Caching decorators are applied in the app's loader layer, Section 4.7.)
3. **Model wrappers never raise to callers.** They catch their own exceptions and return an outcome object with `ok=False` and an error message.
4. **Only the orchestrator builds the result.** No other module writes to the result structure.
5. **Display code is read-only.** It renders the result as received and does not recompute, round away, or reinterpret values beyond formatting.
6. **Detections are drawn from schema data.** The annotation function takes the normalised detection list, so boxes drawn always equal boxes reported (AC-13).

### 4.2.3 Module dependency map

```mermaid
flowchart LR
    app["app.py"] --> pipeline["core/pipeline.py"]
    app --> validation["core/validation.py"]
    app --> image_utils["core/image_utils.py"]
    app --> config["config.py"]
    pipeline --> vqa["models/vqa.py"]
    pipeline --> detector["models/detector.py"]
    pipeline --> image_utils
    pipeline --> config
    validation --> config
    vqa --> config
    detector --> config
```

Rule: **no cycles**, and `core/` may import `models/` only through the interfaces defined in Section 4.3.4.

---

## 4.3 Step 3 — Data flow

### 4.3.1 Context-level data flow

```mermaid
flowchart LR
    U(["User"]) -- "image file + question text" --> UVM["UVM system"]
    UVM -- "answer, annotated image, detections, warnings" --> U
    W[("Model weights (local cache)")] -- "weights at start-up" --> UVM
```

### 4.3.2 Primary sequence: a successful analysis

```mermaid
sequenceDiagram
    actor U as User
    participant UI as app.py (M-01)
    participant V as validation.py (M-02)
    participant P as image_utils.py (M-03)
    participant O as pipeline.py (M-06)
    participant Q as vqa.py (M-04)
    participant D as detector.py (M-05)
    participant R as Display (M-07)

    U->>UI: Upload image
    UI->>V: validate_upload(name, bytes)
    V-->>UI: ValidationResult(ok, image)
    UI->>U: Show preview
    U->>UI: Enter question, press Analyse
    UI->>V: validate_question(text)
    V-->>UI: QuestionResult(ok, cleaned)
    UI->>U: Show processing indicator
    UI->>O: run_analysis(image, question, vqa_model, detector)
    O->>P: prepare_image(image)
    P-->>O: PreparedImage(display, model_input)
    O->>Q: answer(model_input, question)
    Q-->>O: VQAOutcome(ok, answer, seconds)
    O->>D: detect(model_input)
    D-->>O: DetectionOutcome(ok, detections, seconds)
    O->>P: draw_detections(display, detections)
    P-->>O: annotated image
    O-->>UI: AnalysisResult (common structure)
    UI->>R: render(result)
    R-->>U: Answer, annotated image, detections, limitations
```

### 4.3.3 Validation flow (input specification from Phase 2, Section 2.4)

Validation order is fixed so the cheapest checks run first and nothing reaches a model until every check passes.

```mermaid
flowchart TD
    S(["Analyse pressed"]) --> A{"File selected?"}
    A -- no --> E1["E-IMG-MISSING"]
    A -- yes --> B{"Extension in jpg, jpeg, png, webp?"}
    B -- no --> E2["E-IMG-TYPE"]
    B -- yes --> C{"Size <= 10 MB?"}
    C -- no --> E3["E-IMG-SIZE"]
    C -- yes --> D{"Opens as an image? (lazy header read)"}
    D -- no --> E4["E-IMG-CORRUPT"]
    D -- yes --> F{"Decoded format matches allowed set?"}
    F -- no --> E2
    F -- yes --> G{"Width and height <= 4096?"}
    G -- no --> E5["E-IMG-DIM"]
    G -- yes --> H{"Full decode succeeds?"}
    H -- no --> E4
    H -- yes --> I{"Question non-empty after trim?"}
    I -- no --> E6["E-Q-EMPTY"]
    I -- yes --> J{"Question <= 500 characters?"}
    J -- no --> E7["E-Q-LONG"]
    J -- yes --> OK(["Inputs valid - inference may begin"])
```

Implementation notes for this flow:

- **Extension alone is never trusted.** The image must decode and its detected format must be in the allowed set.
- **Dimensions are checked before full decode.** Opening with Pillow reads the header lazily, so oversized images are rejected before a full pixel decode (defence against decompression-bomb-style input). `Image.MAX_IMAGE_PIXELS` is also set to a value consistent with the 4096 × 4096 limit.
- **Question text is plain text.** It is stripped, whitespace-normalised, length-checked, and displayed without HTML interpretation.

### 4.3.4 Module interface contracts

These are the **agreed inputs and outputs** for each module. Signatures are design contracts; exact names may be refined during implementation provided the contracts hold.

| Module | Function | Receives | Returns |
|---|---|---|---|
| M-02 | `validate_upload(file_name: str, data: bytes, cfg) -> ValidationResult` | Raw upload name and bytes | `ValidationResult(ok, image: PIL.Image \| None, error_code, message)` |
| M-02 | `validate_question(text: str, cfg) -> QuestionResult` | Raw question text | `QuestionResult(ok, cleaned: str \| None, error_code, message)` |
| M-03 | `prepare_image(image: PIL.Image) -> PreparedImage` | Validated image | `PreparedImage(display_image, model_image, original_size)` |
| M-03 | `draw_detections(image, detections: list[Detection]) -> PIL.Image` | Display image + normalised detections | New annotated image (original is not modified) |
| M-04 | `VQAModel.answer(image, question: str) -> VQAOutcome` | Model-ready image, cleaned question | `VQAOutcome(ok, answer: str \| None, error: str \| None, seconds: float)` |
| M-05 | `Detector.detect(image) -> DetectionOutcome` | Model-ready image | `DetectionOutcome(ok, detections: list[Detection], error: str \| None, seconds: float)` |
| M-06 | `run_analysis(image, question, vqa, detector, cfg) -> AnalysisResult` | Validated image and question, loaded models (either may be `None`) | Common result structure (Section 4.4) |
| M-07 | `render_result(result)` | `AnalysisResult` | Rendered Streamlit sections (no return value) |

**Contract rules**

- `ok=True` means the module completed and produced valid output (a detector returning **zero** detections is `ok=True` with an empty list — a valid empty result).
- `ok=False` means the module failed; `answer` / `detections` must not be populated with guessed data.
- `vqa` or `detector` passed as `None` means "model unavailable"; the orchestrator records a failed or disabled module state without raising.

### 4.3.5 Preprocessing rules (Phase 2, Section 2.4 "Image resizing")

| Step | Rule | Reason |
|---|---|---|
| 1 | Apply EXIF orientation (`ImageOps.exif_transpose`). | Prevents rotated photos misaligning preview and boxes. |
| 2 | Keep an untouched copy as `display_image`. | Original is preserved for preview and annotation (Phase 2). |
| 3 | Convert `model_image` to RGB (drops alpha / palette / greyscale modes). | Models expect 3-channel RGB. |
| 4 | **Do not manually resize** to model resolution. | The BLIP processor and YOLO's own letterboxing perform model-specific resizing internally. |
| 5 | Resize only if a resource limit forces it (e.g., memory failure); record the scale factor in `warnings`. | Keeps boxes mappable to original coordinates. |
| 6 | Run detection on the full-resolution `model_image`. | Ultralytics returns box coordinates in the input image's pixel space, so no coordinate remapping is needed. |

---

## 4.4 Step 4 — Common result structure

### 4.4.1 Design intent

The orchestrator returns **one predictable structure** — successful, partial, or failed — so the display layer needs no special cases and cannot accidentally show stale or invented values. This is the Phase 2 schema, extended **additively** with `request_id`, `timings`, `models`, and `image_size` (existing keys are unchanged).

### 4.4.2 Result schema

```python
result = {
    "request_id": "",            # fingerprint of image bytes + question (stale-result guard)
    "question": "",              # the cleaned question that was analysed
    "answer": None,              # str from VQA, or None if VQA did not succeed
    "detections": [],            # list[Detection]; [] is valid only when detection succeeded
    "annotated_image": None,     # PIL image drawn from `detections`, or None
    "warnings": [],              # list[Warning]; see 4.4.5
    "status": "failure",         # "success" | "partial" | "failure"
    "module_status": {
        "vqa": "not_run",        # "not_run" | "success" | "failed" | "disabled"
        "detection": "not_run"
    },
    "errors": {                  # human-readable cause per failed module
        "vqa": None,
        "detection": None
    },
    "timings": {                 # seconds, measured not estimated
        "vqa": None,
        "detection": None,
        "total": None
    },
    "models": {                  # exact identifiers actually loaded (for the project log)
        "vqa": None,
        "detection": None
    },
    "image_size": None           # (width, height) of the analysed image
}
```

### 4.4.3 Detection schema

```python
detection = {
    "label": "predicted class label",
    "confidence": 0.0,           # detector confidence, 0.0-1.0; NOT answer confidence
    "box": {"x1": 0, "y1": 0, "x2": 0, "y2": 0}   # pixel coords in the analysed image
}
```

The values above are **schema examples, not real predictions**. A detection is created only from real detector output.

### 4.4.4 Class view

```mermaid
classDiagram
    class AnalysisResult {
        +str request_id
        +str question
        +str answer
        +list~Detection~ detections
        +Image annotated_image
        +list~Warning~ warnings
        +str status
        +ModuleStatus module_status
        +Errors errors
        +Timings timings
        +ModelInfo models
        +tuple image_size
    }
    class Detection {
        +str label
        +float confidence
        +Box box
    }
    class Box {
        +int x1
        +int y1
        +int x2
        +int y2
    }
    class Warning {
        +str code
        +str source
        +str message
    }
    class ModuleStatus {
        +str vqa
        +str detection
    }
    class VQAOutcome {
        +bool ok
        +str answer
        +str error
        +float seconds
    }
    class DetectionOutcome {
        +bool ok
        +list~Detection~ detections
        +str error
        +float seconds
    }
    AnalysisResult "1" o-- "0..*" Detection
    AnalysisResult "1" o-- "0..*" Warning
    AnalysisResult "1" *-- "1" ModuleStatus
    Detection "1" *-- "1" Box
    VQAOutcome ..> AnalysisResult : orchestrator maps into
    DetectionOutcome ..> AnalysisResult : orchestrator maps into
```

### 4.4.5 Warning structure

| Field | Meaning | Example (illustrative) |
|---|---|---|
| `code` | Stable identifier for tests and display logic | `W-DET-FAILED` |
| `source` | `vqa`, `detection`, `input`, or `system` | `detection` |
| `message` | Plain-language text for the user | "Object detection could not run. The answer below is unaffected." |

Warning codes (initial set):

| Code | Raised when |
|---|---|
| `W-VQA-FAILED` | VQA failed; no answer is shown. |
| `W-VQA-EMPTY` | VQA returned an empty or whitespace-only answer; treated as failure, not shown as an answer. |
| `W-DET-FAILED` | Detector failed or is unavailable. |
| `W-DET-NONE` | Detector succeeded but found no objects above threshold (informational; valid empty result). |
| `W-DET-DISABLED` | Detection turned off in configuration. |
| `W-IMG-RESCALED` | An image was resized for resource reasons; scale factor recorded. |
| `W-SLOW` | Total time exceeded the soft time threshold (Section 4.6.4). |

### 4.4.6 Status and module-state rules

Module states:

| State | Meaning |
|---|---|
| `not_run` | Initial value; module was never reached (e.g., validation failed first). |
| `success` | Module completed and produced valid output (including a valid empty detection list). |
| `failed` | Module was attempted but failed or its model was unavailable. |
| `disabled` | Module deliberately switched off in configuration. |

Overall `status` is derived **only** from enabled modules:

| Condition | `status` |
|---|---|
| All enabled modules are `success` | `success` |
| At least one enabled module `success` **and** at least one enabled module `failed` | `partial` |
| No enabled module is `success` | `failure` |

Consistency invariants (to be verified by `tests/test_result_schema.py`):

1. `status == "success"` ⇒ no enabled module is `failed`.
2. `module_status["vqa"] != "success"` ⇒ `answer is None`.
3. `module_status["detection"] != "success"` ⇒ `detections == []` **and** `annotated_image is None`.
4. A `failed` module always has a non-empty `errors[...]` entry and a matching warning.
5. `annotated_image` exists only if `detections` is non-empty.
6. `question` and `request_id` always correspond to the image analysed in this request.

### 4.4.7 Illustrative result states

> These are **format illustrations only**; the values are placeholders, not model output.

| Scenario | `answer` | `detections` | `module_status` | `status` |
|---|---|---|---|---|
| Both succeed | text | list | vqa: success, detection: success | `success` |
| Detector finds nothing | text | `[]` | vqa: success, detection: success | `success` (+ `W-DET-NONE`) |
| Detector fails | text | `[]` | vqa: success, detection: failed | `partial` |
| VQA fails | `None` | list | vqa: failed, detection: success | `partial` |
| Both fail | `None` | `[]` | vqa: failed, detection: failed | `failure` |
| Detection disabled | text | `[]` | vqa: success, detection: disabled | `success` (+ `W-DET-DISABLED`) |

---

## 4.5 Step 5 — Evidence policy

### 4.5.1 Rules

1. **Evidence is tied to its producing model.** Every displayed output is labelled with its source module.
2. A **VQA answer** is a model-generated response; it is **not verified**.
3. A **detection + bounding box** shows only what the detector *predicted* and *where*.
4. **Detector confidence describes that detection only.** It is never presented as, averaged into, or implied to be the confidence of the VQA answer.
5. **An object box does not prove the answer.** The interface does not claim that detections confirm, support, or contradict the answer, and UVM does not compute an agreement score.
6. **No cross-model scoring.** There is no combined confidence, "verified" badge, or tick that links answer text to detections in this version.
7. **Missing ≠ empty.** A failed detector (`failed`) and a detector that found nothing (`success`, empty list) are displayed differently.
8. **Predictions, not facts.** Every result view carries a short limitation note (FR-15, AC-17).

### 4.5.2 Display-label contract

| Result element | Required label | Source module | Must **not** be described as |
|---|---|---|---|
| Answer text | "Answer (generated by the VQA model)" | M-04 | "Verified", "confirmed", "correct" |
| Annotated image | "Detected objects (object detector)" | M-05 + M-03 | Evidence that the answer is correct |
| Detection row confidence | "Detector confidence" | M-05 | "Answer confidence", "certainty of the answer" |
| Box coordinates | "Approximate location (pixels)" | M-05 | Exact or guaranteed location |
| Warnings | "Notices" | M-06 | — |
| Limitation note | "About these results" | Application | — |

### 4.5.3 Standard limitation text (starting wording; final copy decided in Phase 5)

> **About these results.** UVM combines predictions from pretrained AI models. The answer may be incomplete or wrong. Detected objects show only what the detector predicted; detector confidence applies to each detected object, not to the answer. The detector recognises a fixed set of object categories, not everything in an image. These results are not verified facts and should not be used for medical, legal, safety-critical, or other high-stakes decisions.

### 4.5.4 Layout rule for source separation

```mermaid
flowchart TB
    subgraph Result["Result view (single request)"]
        Q["Question analysed (echo)"]
        subgraph SecA["Section A - Answer (VQA model)"]
            A1["Generated answer or failure notice"]
        end
        subgraph SecB["Section B - Detected objects (object detector)"]
            B1["Annotated image"]
            B2["Table: label | detector confidence | location"]
        end
        subgraph SecC["Section C - Notices"]
            C1["Warnings and module status"]
        end
        subgraph SecD["Section D - About these results"]
            D1["Limitation note"]
        end
        Q --> SecA --> SecB --> SecC --> SecD
    end
```

Detailed wireframes belong to Phase 5; this phase fixes only the **separation and labelling constraints**.

---

## 4.6 Step 6 — Failure handling

### 4.6.1 Principles

- **Fail visibly, never silently.** A failure produces a readable message.
- **Fail small.** One module's failure must not remove another module's valid output (NFR-11, AC-15).
- **Never substitute.** No placeholder answer, no sample detections, no "default" text.
- **Never crash the page.** Every call from the UI into core logic is guarded.

### 4.6.2 Failure matrix

| ID | Failure | Detected by | System behaviour | User sees | Result state |
|---|---|---|---|---|---|
| F-01 | No image selected | M-02 | Block analysis; no inference. | "Please upload an image to analyse." | `not_run` / `not_run` |
| F-02 | Unsupported file type | M-02 | Reject file; clear stored image. | "This file type isn't supported. Use JPG, PNG, or WEBP." | `not_run` |
| F-03 | Corrupt / unreadable image | M-02 | Reject file. | "This file couldn't be read as an image." | `not_run` |
| F-04 | File over 10 MB | M-02 | Reject before decode. | "Image is larger than 10 MB. Please use a smaller file." | `not_run` |
| F-05 | Dimensions over 4096 × 4096 | M-02 | Reject before full decode. | "Image dimensions exceed 4096 × 4096 pixels." | `not_run` |
| F-06 | Empty question | M-02 | Block analysis; no inference. | "Please enter a question about the image." | `not_run` |
| F-07 | Question over 500 characters | M-02 | Block analysis. | "Question is too long (max 500 characters)." | `not_run` |
| F-08 | VQA model failed to load | M-04 loader | Model handle is `None`; VQA marked `failed`; detection still runs. | Notice: answer unavailable because the VQA model couldn't be loaded. | vqa `failed` → usually `partial` |
| F-09 | VQA inference error (incl. out-of-memory) | M-04 | Exception caught inside wrapper → `ok=False`. | Notice: "The VQA model couldn't produce an answer." | vqa `failed` |
| F-10 | VQA returns empty text | M-04 | Treated as failure, not shown as an answer. | Same notice as F-09 (`W-VQA-EMPTY`). | vqa `failed` |
| F-11 | Detector failed to load | M-05 loader | Handle `None`; detection `failed`; VQA proceeds. | Notice: object detection unavailable; answer unaffected. | detection `failed` → `partial` |
| F-12 | Detector inference error | M-05 | Exception caught → `ok=False`. | Notice: "Object detection could not run." | detection `failed` |
| F-13 | Detector finds nothing | M-05 | Valid empty list; no annotated image. | "No objects from the detector's supported categories were found above the threshold." | detection `success` |
| F-14 | Both modules fail | M-06 | `status="failure"`; no answer, no detections. | Clear failure message; invitation to retry or check the log. | `failure` |
| F-15 | Inference slower than soft threshold | M-06 | Result still returned if it completes; slow-run warning added. | Notice with measured time. | unchanged |
| F-16 | Inference never returns (hang) | Streamlit / user | Cannot be force-killed safely in-process; user stops or restarts the app (see 4.6.4). | Processing indicator remains; README documents restart. | n/a |
| F-17 | Unexpected exception in orchestrator | M-06 outer guard | Caught; returns `failure` with generic message; full trace logged to console only. | "Something went wrong while analysing this image." | `failure` |
| F-18 | Input changed after a result was produced | M-01 | Previous result is cleared (Section 4.8.3). | Prompt to press Analyse again. | no stale result |

### 4.6.3 Orchestration failure flow

```mermaid
flowchart TD
    S(["run_analysis called"]) --> P["Prepare image"]
    P -->|exception| F17["F-17: failure result"]
    P --> V{"VQA model available?"}
    V -- "no" --> VF["vqa = failed (F-08)"]
    V -- "yes" --> VQ["Run VQA (wrapper catches errors)"]
    VQ -->|ok and non-empty| VS["vqa = success"]
    VQ -->|"error or empty"| VF2["vqa = failed (F-09 / F-10)"]
    VS --> D
    VF --> D
    VF2 --> D
    D{"Detection enabled?"}
    D -- "no" --> DD["detection = disabled"]
    D -- "yes" --> DA{"Detector available?"}
    DA -- "no" --> DF["detection = failed (F-11)"]
    DA -- "yes" --> DR["Run detector (wrapper catches errors)"]
    DR -->|ok| DS["detection = success"]
    DR -->|error| DF2["detection = failed (F-12)"]
    DS --> AN{"Any detections?"}
    AN -- "yes" --> DRAW["Draw annotated image from detections"]
    AN -- "no" --> NONE["Add W-DET-NONE"]
    DRAW --> DERIVE
    NONE --> DERIVE
    DD --> DERIVE
    DF --> DERIVE
    DF2 --> DERIVE
    DERIVE["Derive status (4.4.6), attach warnings, timings"] --> OUT(["Return AnalysisResult"])
```

### 4.6.4 Timeouts and honesty about cancellation

- A **soft time threshold** (configurable; recorded in `config.py`) triggers the `W-SLOW` notice if analysis completes slowly. No response-time promise is made (Phase 2: no unsupported performance claims).
- Python cannot safely terminate a running PyTorch inference from within the same process. The design therefore does **not** claim hard timeouts. If a hang occurs (F-16), the recovery is to stop and restart the Streamlit process; this is documented in the README.
- If a hard timeout becomes necessary, running inference in a subprocess is a future option — **out of scope** for the prototype (P6).

### 4.6.5 Error-message rules

1. Plain language, no stack traces in the UI.
2. Say **what happened** and **what the user can do**.
3. Technical details (exception class, trace) go to the console / project log only.
4. Never reuse a success-style heading for a failure.
5. Messages use stable codes internally (`E-IMG-…`, `E-Q-…`, `W-…`) so tests can assert on codes instead of wording.

| Code | Origin | Maps to |
|---|---|---|
| `E-IMG-MISSING` | M-02 | F-01 |
| `E-IMG-TYPE` | M-02 | F-02 |
| `E-IMG-CORRUPT` | M-02 | F-03 |
| `E-IMG-SIZE` | M-02 | F-04 |
| `E-IMG-DIM` | M-02 | F-05 |
| `E-Q-EMPTY` | M-02 | F-06 |
| `E-Q-LONG` | M-02 | F-07 |

---

## 4.7 Step 7 — Model lifecycle

### 4.7.1 Policy

Models are **loaded once per application process** through Streamlit's resource-caching mechanism and **reused for every question** (NFR-05). Loading never happens inside the per-request inference path.

### 4.7.2 Lifecycle diagram

```mermaid
stateDiagram-v2
    [*] --> NotLoaded
    NotLoaded --> Loading : first page load / first Analyse
    Loading --> Ready : weights loaded
    Loading --> LoadFailed : error caught
    Ready --> Ready : inference calls reuse cached object
    LoadFailed --> NotLoaded : user presses Retry or restarts app
    Ready --> [*] : server stops
```

### 4.7.3 Lifecycle rules

| Rule | Detail |
|---|---|
| **Load once** | `load_vqa_model()` and `load_detector()` are wrapped with Streamlit's resource cache (`st.cache_resource`) in the app's loading layer. Models are global, read-only resources shared by reruns. |
| **Independent loading** | The two models load separately. A failed detector load must not prevent the VQA model from loading, and vice versa. |
| **Failure is a value** | A loader that fails returns `None` (and logs the cause) rather than raising into the page, so the orchestrator can mark that module `failed` (F-08, F-11). |
| **No re-loading per question** | Verified by checking that loading logs appear once across multiple analyses (NFR-05 check). |
| **Inference-only mode** | Models are put in evaluation mode and run without gradient tracking. |
| **Device selection** | Detect CUDA availability at load time; use GPU if available and working, otherwise CPU. Record the chosen device in the project log. Do not assume a GPU (risk R-03). |
| **Memory discipline** | Keep one instance of each model; do not duplicate weights per request. If memory is exhausted, fall back to a smaller checkpoint (Phase 3 fallback) rather than adding complexity. |
| **Exact identifiers recorded** | The checkpoint names actually loaded are stored in `result["models"]` and in the project log. |
| **Warm-up (optional)** | A single dummy inference at start-up may be used to surface errors early; if used, its output is discarded and never shown. |
| **Retry** | Failed loads are not retried automatically in a loop. A manual "Retry" or app restart re-attempts loading (cache cleared). |

### 4.7.4 Candidate checkpoints (to be confirmed — Phase 2 open decisions 1 and 2)

| Role | Candidate family | Status |
|---|---|---|
| VQA | A pretrained **BLIP VQA** checkpoint through Hugging Face Transformers | Exact checkpoint to be selected and smoke-tested. |
| Detection | A **lightweight pretrained YOLO** model through Ultralytics | Exact checkpoint to be selected and smoke-tested. |

The design is **checkpoint-agnostic**: swapping a checkpoint changes only `models/vqa.py` or `models/detector.py` and `config.py`, not the interfaces in Section 4.3.4. Licence and usage conditions of each chosen checkpoint must be checked and recorded before use.

---

## 4.8 Supporting technical design

### 4.8.1 Configuration (`config.py`)

All limits and tunables live in one place so Phase 2's "confirm limits against hardware" decision is a one-file change.

| Setting | Initial value | Source / note |
|---|---|---|
| `ALLOWED_EXTENSIONS` | `jpg`, `jpeg`, `png`, `webp` | Phase 2, Section 2.4 |
| `MAX_UPLOAD_MB` | `10` | Phase 2 initial default; confirm against hardware |
| `MAX_IMAGE_WIDTH` / `MAX_IMAGE_HEIGHT` | `4096` / `4096` | Phase 2 initial default |
| `MAX_QUESTION_CHARS` | `500` | Phase 2 initial default (application limit, not a model guarantee) |
| `ENABLE_DETECTION` | `True` | Allows the core VQA path to run alone (P1) |
| `DETECTION_CONF_THRESHOLD` | `0.25` (initial; tune during testing) | Detections below it are not reported |
| `SLOW_RUN_SECONDS` | to be set after measuring | Drives `W-SLOW` |
| `VQA_CHECKPOINT` / `DETECTOR_CHECKPOINT` | to be recorded | Open decisions 1–2 |
| `DEVICE_PREFERENCE` | `auto` (GPU if working, else CPU) | Open decision 4 |

### 4.8.2 Application state machine

Streamlit reruns the script on each interaction, so persistent values live in `st.session_state`. The logical states are:

```mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> ImageReady : valid image uploaded
    Empty --> Empty : invalid file (error shown)
    ImageReady --> Ready : non-empty valid question entered
    ImageReady --> ImageReady : question empty or invalid
    Ready --> Processing : Analyse pressed
    Processing --> ResultShown : result returned (success or partial)
    Processing --> FailureShown : status = failure
    ResultShown --> Ready : question changed (result cleared)
    ResultShown --> ImageReady : image changed or removed (result cleared)
    FailureShown --> Ready : edit input and retry
    ImageReady --> Empty : image removed
```

### 4.8.3 Session state and stale-result prevention (FR-10, AC-16)

| Key | Content | Lifetime |
|---|---|---|
| `image_fingerprint` | SHA-256 of the uploaded bytes | Until a different image is uploaded |
| `validated_image` | Decoded, validated `PIL.Image` | Same |
| `last_result` | The `AnalysisResult` for the most recent Analyse press | Until inputs change |
| `last_request_id` | Fingerprint of (image bytes + cleaned question) | Same |

Rules:

1. On every rerun, recompute the current request fingerprint from the current image and question.
2. Display `last_result` **only if** `last_result["request_id"]` equals the current fingerprint.
3. If the image or question has changed, **clear** `last_result` and show "Inputs changed — press Analyse to update the results" instead of the old result.
4. Results are written to session state **only by the orchestrator's return value**, never by display code.
5. Using a form (`st.form`) with **Analyse** as the submit control prevents inference from starting on every keystroke or widget change.

### 4.8.4 Privacy and data handling (NFR-06)

| Aspect | Design decision |
|---|---|
| Storage | Uploaded images are held **in memory** for the session; UVM code does not write them to disk or a database. |
| Network | No UVM code sends the image or question to a remote service. Network use is limited to first-time weight/package downloads. |
| Logging | Logs record module status, timings, checkpoint names, and error classes — **not** image content or question text by default. |
| Test images | Only permitted, non-sensitive images are committed to the repository; user uploads are never committed (`.gitignore`). |
| Caching note | Model caching holds weights, not user data. This is stated in the README. |
| Disclosure | If any temporary file is introduced during implementation, it must be documented and deleted after use. |

### 4.8.5 Logging and diagnostics (supports M-08 and the project log)

- Use Python `logging` with levels: `INFO` for lifecycle events (model loaded, device, analysis finished with timings), `WARNING` for degraded results, `ERROR` for caught exceptions (class + message).
- Log to the console only in the prototype.
- Timings per module are stored in `result["timings"]` and may be shown in a collapsed "Technical details" area.

### 4.8.6 Mapping design to repository structure

```text
uvm/
├── app.py                  # M-01 interface + M-07 rendering; session state; model-loading (cached)
├── config.py               # Section 4.8.1 settings
├── requirements.txt        # Pinned, mutually tested versions (Phase 2 compatibility rule)
├── README.md
├── .gitignore
├── models/
│   ├── vqa.py              # M-04  VQAModel.answer() -> VQAOutcome
│   └── detector.py         # M-05  Detector.detect() -> DetectionOutcome
├── core/
│   ├── validation.py       # M-02  validate_upload(), validate_question()
│   ├── image_utils.py      # M-03  prepare_image(), draw_detections()
│   ├── pipeline.py         # M-06  run_analysis() -> AnalysisResult
│   └── schema.py           # Result/Detection/Warning definitions and invariant checks  (new, small)
├── tests/
│   ├── test_validation.py
│   └── test_result_schema.py
└── docs/
    ├── idea.md
    ├── phase_2_requirements.md
    ├── phase_3_project_planning.md
    ├── phase_4_system_and_technical_design.md
    └── project_log.md
```

`core/schema.py` and `config.py` are the only additions to the Phase 3 layout. Both are needed to meet the single-source-of-truth requirement for the result structure and limits; they add no new dependencies.

### 4.8.7 Design-level test hooks (feeding Phase 7)

| Design element | Test that verifies it | Acceptance criteria |
|---|---|---|
| Validation order and codes | `test_validation.py` with valid / unsupported / corrupt / oversized / empty cases | AC-02 – AC-07 |
| Result invariants (4.4.6) | `test_result_schema.py` with simulated module outcomes | AC-14, AC-15 |
| Module isolation | Orchestrator test with stub VQA/detector that raise or return `ok=False` | AC-15 |
| Stale-result guard | Two-image sequence in the UI | AC-16 |
| Single model load | Log inspection over repeated analyses | NFR-05 |
| Source labelling | Visual check of result view | AC-14, AC-17 |

Stub models that return deliberate failures are **test fixtures only**; they are never reachable from the application's normal run path.

### 4.8.8 Key design decisions

| ID | Decision | Alternatives considered | Why this choice |
|---|---|---|---|
| DD-01 | Single-process Streamlit app | Separate REST backend + frontend | Simplest to run, demo, and debug in a 4-hour timebox (P6). |
| DD-02 | Sequential VQA → detection | Parallel threads | Avoids memory contention (R-04) and keeps the core path protected. |
| DD-03 | Wrappers return outcome objects instead of raising | Let exceptions propagate | Enables partial results and failure isolation (NFR-11). |
| DD-04 | Orchestrator is the only result builder | UI assembles results | Keeps the schema consistent and testable. |
| DD-05 | Detect on the full-resolution image | Resize before detection | Boxes come back in original coordinates, so annotation matches the detector's actual output. |
| DD-06 | Annotation drawn from the normalised detection list | Use detector library's built-in plotting | Guarantees boxes shown equal detections listed (AC-13). |
| DD-07 | No combined confidence or agreement score | Compute "answer vs detections" match | Would overstate evidence and violate the evidence policy. |
| DD-08 | Results cleared when inputs change | Show stale result with a warning | Strongest protection against misleading output (FR-10). |
| DD-09 | In-memory image handling only | Temp files or database | Meets privacy requirements with the least complexity. |
| DD-10 | Config in one module | Constants scattered in code | Phase 2 limits must be confirmable and changeable in one place. |
| DD-11 | Soft timeout only | Hard-kill inference | Safe hard-kill is not available in-process; claiming it would be dishonest. |

---

## 4.9 Step 8 — Design review against requirements

### 4.9.1 Functional requirement traceability

| Requirement | Priority | Satisfied by | Design reference |
|---|---|---|---|
| FR-01 Open application | Must | M-01 (`streamlit run app.py`) | 4.1.4 |
| FR-02 Upload one image | Must | M-01 uploader (single file) | 4.2.1 |
| FR-03 Validate image | Must | M-02 | 4.3.3 |
| FR-04 Preview image | Must | M-01 + M-03 (`display_image`) | 4.3.5 |
| FR-05 Enter question | Must | M-01 + M-02 (`validate_question`) | 4.3.3 |
| FR-06 Start analysis | Must | M-01 (form submit) → M-06 | 4.8.3 |
| FR-07 Run VQA | Must | M-04 via M-06 | 4.3.2, 4.3.4 |
| FR-08 Display answer | Must | M-07 Section A | 4.5.4 |
| FR-09 Handle errors | Must | M-02, M-04/05 wrappers, M-06 guard | 4.6 |
| FR-10 Results tied to input | Must | `request_id` + clearing rules | 4.8.3 |
| FR-11 Run object detection | Should | M-05 via M-06 | 4.3.4 |
| FR-12 Annotated image | Should | M-03 `draw_detections` | DD-06 |
| FR-13 Detection list | Should | M-07 Section B table | 4.5.2 |
| FR-14 Separate outputs by source | Should | Label contract + layout rule | 4.5.2, 4.5.4 |
| FR-15 Explain uncertainty | Should | Limitation note + label contract | 4.5.3 |
| FR-16 OCR | Could | **Deferred**; extension point only (see 4.9.3) | — |
| FR-17 Download summary | Could | **Deferred** | — |
| FR-18 Compare / history | Could | **Deferred** | — |
| FR-19 – FR-22 | Won't | Excluded by design (no training, accounts, video, high-stakes use) | 4.0 |

### 4.9.2 Non-functional requirement traceability

| Requirement | Satisfied by | Design reference |
|---|---|---|
| NFR-01 Usability | Linear state machine; one primary action; labelled sections | 4.8.2, 4.5.4 (details in Phase 5) |
| NFR-02 Input robustness | Ordered validation with coded errors | 4.3.3, 4.6.2 |
| NFR-03 Processing feedback | `Processing` state with spinner/status in the UI | 4.8.2 |
| NFR-04 Practical resource use | Lightweight checkpoints, sequential run, CPU/GPU auto-select, recorded timings | 4.1.3, 4.7.3 |
| NFR-05 Model lifecycle | Cached once-per-process loading | 4.7 |
| NFR-06 Privacy-conscious handling | In-memory only, no remote calls, minimal logging | 4.8.4 |
| NFR-07 Honest output | Evidence policy, labels, limitation note | 4.5 |
| NFR-08 Output separation | Separate result fields and display sections | 4.4, 4.5.4 |
| NFR-09 Maintainability | Layered modules, one-way dependencies, interface contracts | 4.1.1, 4.2.3, 4.3.4 |
| NFR-10 Reproducibility | `requirements.txt`, recorded checkpoints, `config.py` | 4.8.1, 4.8.6 |
| NFR-11 Failure isolation | Outcome objects, orchestration flow, status rules | 4.6.2, 4.6.3, 4.4.6 |
| NFR-12 Scope control | Optional features excluded from the design | 4.9.3 |

### 4.9.3 Components removed or deferred to keep the design small

The review step requires removing anything that does not support a first-version requirement. The following were **considered and excluded**:

| Component | Decision | Reason |
|---|---|---|
| Database / persistent storage | Excluded | FR-20 and NFR-06: no persistence required. |
| REST/API backend, message queue, task workers | Excluded | Single-user local prototype; adds no requirement coverage. |
| Authentication / user accounts | Excluded | FR-20 (Won't have). |
| Model training or fine-tuning code | Excluded | FR-19 (Won't have). |
| Answer-to-detection agreement scoring | Excluded | Violates evidence policy (DD-07). |
| Multi-image or comparison logic | Deferred | FR-18 (Could have). |
| OCR module | Deferred | FR-16 (Could have). **Extension point:** a future `models/ocr.py` returning an `OCROutcome` could be added to the orchestrator with its own `module_status["ocr"]`, a new section in the display, and a new warning code — without altering existing contracts. |
| Report export | Deferred | FR-17 (Could have). The structured `AnalysisResult` is already a suitable export source. |
| Hard-timeout subprocess execution | Deferred | Complexity not justified for the prototype (DD-11). |

No component in this design exists without a requirement or a principle in Section 4.0.

### 4.9.4 Risk coverage (from Phase 3)

| Risk | Design response |
|---|---|
| R-02 Package versions conflict | Checkpoint-agnostic wrappers; versions pinned in `requirements.txt` after a joint smoke test. |
| R-04 Memory too high | Sequential execution; single cached instance per model; lightweight checkpoints; smaller-model fallback. |
| R-05 VQA input format differs from assumptions | All model-specific formatting is encapsulated in `models/vqa.py` behind a stable `answer(image, question)` contract. |
| R-07 Detection output misrepresented | Evidence policy, label contract, schema separating `confidence` from `answer`, annotation drawn from real detections. |
| R-08 One module failure breaks the app | Outcome objects, independent loading, status derivation, partial results. |
| R-09 Inference too slow | Processing state, measured timings, `W-SLOW` notice; smaller checkpoint fallback. |

### 4.9.5 Design consistency checks

| Check | Result |
|---|---|
| Every Must-have FR maps to at least one module | Yes — Section 4.9.1. |
| Every module has a defined input and output | Yes — Section 4.3.4. |
| No module has overlapping responsibility | Yes — "not responsible for" column in 4.2.1. |
| Dependency graph is acyclic | Yes — Section 4.2.3. |
| Failure of each module has defined behaviour | Yes — Section 4.6.2. |
| Result schema covers success, partial, and failure | Yes — Sections 4.4.6–4.4.7. |
| Evidence is not overstated | Yes — Section 4.5 and DD-07. |
| Design is implementable within Phase 3's staged order (A–F) | Yes — see mapping below. |

**Mapping to the Phase 3 stages**

| Phase 3 stage | Design elements it builds |
|---|---|
| A — Environment and skeleton | `config.py`, repository layout (4.8.6) |
| B — Upload, validation, preview | M-01, M-02, M-03 partial; validation flow (4.3.3) |
| C — VQA integration | M-04, VQA loader, minimal M-06 with `vqa` only; display Section A |
| D — Object detection | M-05, `draw_detections`, detector loader |
| E — Orchestration and evidence | Full schema + status rules (4.4), `schema.py`, display Sections B–D, stale-result guard (4.8.3) |
| F — Testing and demo | Test hooks (4.8.7), failure matrix verification, README |

---

## 4.10 Phase 4 deliverables

| Deliverable required by the development model | Where it is provided |
|---|---|
| Architecture diagram | Sections 4.1.1, 4.1.2, 4.1.4 |
| Module responsibility descriptions | Section 4.2 |
| Data-flow definition | Section 4.3 (context flow, sequence, validation flow, interface contracts) |
| Common result schema | Section 4.4 (schema, detection schema, class diagram, status rules) |
| Evidence and error-handling rules | Sections 4.5 and 4.6 |
| *Additional:* model lifecycle, configuration, state design, privacy, traceability | Sections 4.7–4.9 |

## 4.11 Phase 4 exit criteria

| Exit criterion | Status | Evidence |
|---|---|---|
| Every required feature maps to one or more modules | ✅ Documented | Section 4.9.1 (FR) and 4.9.2 (NFR) |
| Module inputs and outputs are defined | ✅ Documented | Section 4.3.4 |
| The result structure is agreed | ✅ Documented | Section 4.4 (agreed on review of this document) |
| Evidence is not overstated | ✅ Documented | Section 4.5, DD-07 |
| Failure cases have defined behaviour | ✅ Documented | Section 4.6.2 (F-01 – F-18) |
| The design is small enough for the prototype schedule | ✅ Documented | Section 4.9.3 and stage mapping in 4.9.5 |

> "Documented" means the design is specified and internally consistent. It does **not** mean the design has been validated by running code. Validation happens through the Phase 6 build and the Phase 7 tests.

## 4.12 Gate decision

**Phase 4 document status: DESIGN PREPARED; IMPLEMENTATION NOT YET VERIFIED.**

All design exit criteria are satisfied on paper. The architecture and data flow are consistent with the requirements and plan, so the project may **proceed to Phase 5 — UI/UX Design**. Two items remain to be confirmed by experiment rather than by writing:

1. The exact VQA and detector checkpoints load and run together in one environment (smoke test).
2. The initial limits (10 MB, 4096 × 4096, 500 characters) are practical on the target hardware.

If either check forces a change, update `config.py` and the project log; the interfaces in this document should not need to change.

---

## 4.13 Open decisions and hand-off to Phase 5

### Decisions still to record (carried from Phases 2 and 3)

| # | Decision | Where it will be recorded |
|---|---|---|
| 1 | Exact BLIP VQA checkpoint | `config.py`, `docs/project_log.md` |
| 2 | Exact lightweight YOLO checkpoint and licence note | `config.py`, `docs/project_log.md` |
| 3 | Python and package versions that work together | `requirements.txt`, project log |
| 4 | CPU vs CUDA device | Project log |
| 5 | Confirmation of input limits | `config.py` |
| 6 | Value of `SLOW_RUN_SECONDS` after measurement | `config.py` |
| 7 | OCR remains deferred unless the core path is stable | Project log / task board |

### Constraints Phase 5 (UI/UX) must respect

- Show **four separated result areas**: Answer, Detected objects, Notices, About these results (Section 4.5.4).
- Use the **label contract** in Section 4.5.2; never present detector confidence as answer confidence.
- Support every **UI state** in Section 4.8.2, including a visible Processing state and the cleared-result prompt.
- Display validation and failure messages from Section 4.6.2 in plain language.
- Distinguish a **failed** detector from a detector that found **no objects**.
- Keep the question/answer interaction single-image, single-question, as defined in scope.

### Phase 4 summary

UVM is a layered, single-process Streamlit application. Validation and preprocessing feed two independent pretrained-model wrappers — VQA first, detection second — whose outcomes are combined by a single orchestrator into one result structure with per-module status. Display code renders that structure in clearly labelled, source-separated sections. Failures are contained within the module that produced them, and no output is ever invented to fill a gap.
