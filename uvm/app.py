# app.py
# UVM — Universal Visual Machine
# Streamlit entry point.
# This file contains only UI and session-state logic.
# It never imports torch, transformers, or ultralytics directly.

import streamlit as st
from PIL import Image
import io, hashlib, traceback

import config
from core.validation import validate_upload, validate_question
from core.pipeline import run_analysis, AnalysisResult

# ─────────────────────────────────────────────
# Page config (must be first Streamlit call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="UVM — Universal Visual Machine",
    page_icon="🔍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# Model loading (cached: runs once per session)
# ─────────────────────────────────────────────
@st.cache_resource(show_spinner="Loading VQA model…")
def _load_vqa():
    import torch
    from models.vqa import VQAModel
    device = (
        "cuda" if (config.DEVICE_PREFERENCE == "auto"
                   and __import__("torch").cuda.is_available())
        else "cpu" if config.DEVICE_PREFERENCE == "auto"
        else config.DEVICE_PREFERENCE
    )
    model = VQAModel(config.VQA_CHECKPOINT, device)
    try:
        model.load()
    except Exception as exc:
        st.warning(f"VQA model could not be loaded: {exc}")
        return None
    return model


@st.cache_resource(show_spinner="Loading object detector…")
def _load_detector():
    from models.detector import Detector
    import torch
    device = (
        "cuda" if (config.DEVICE_PREFERENCE == "auto"
                   and torch.cuda.is_available())
        else "cpu" if config.DEVICE_PREFERENCE == "auto"
        else config.DEVICE_PREFERENCE
    )
    det = Detector(config.DETECTOR_CHECKPOINT, device, config.CONFIDENCE_THRESHOLD)
    try:
        det.load()
    except Exception as exc:
        st.warning(f"Detector model could not be loaded: {exc}")
        return None
    return det


# ─────────────────────────────────────────────
# Session state initialisation
# ─────────────────────────────────────────────
def _init_state():
    defaults = {
        "image":          None,   # PIL.Image — validated uploaded image
        "image_name":     None,   # original filename
        "image_size_kb":  None,   # file size in KB
        "result":         None,   # AnalysisResult
        "last_q":         "",     # last submitted question (for stale-result guard)
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init_state()


# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────
col_title, col_about = st.columns([4, 1])
with col_title:
    st.markdown("## 🔍 UVM — Universal Visual Machine")
    st.caption("*See it. Question it. Verify it.*")
with col_about:
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("About"):
        st.markdown(
            "**About these results.**  \n"
            "UVM combines predictions from pretrained AI models. "
            "The answer may be incomplete or wrong. "
            "Detected objects show only what the detector predicted; "
            "detector confidence applies to each detected object, **not to the answer**. "
            "The detector recognises a fixed set of object categories, not everything in an image. "
            "These results are not verified facts and should not be used for medical, legal, "
            "safety-critical, or other high-stakes decisions."
        )

st.divider()

# ─────────────────────────────────────────────
# Step indicator
# ─────────────────────────────────────────────
has_image  = st.session_state.image is not None
has_result = st.session_state.result is not None

step1 = "✅ Upload an image" if has_image  else "**1** Upload an image"
step2 = "✅ Ask a question"  if has_result else ("**2** Ask a question" if has_image else "~~2 Ask a question~~")
step3 = "✅ Review results"  if has_result else "~~3 Review results~~"

st.markdown(f"{step1} &nbsp;&nbsp;→&nbsp;&nbsp; {step2} &nbsp;&nbsp;→&nbsp;&nbsp; {step3}")
st.divider()


# ─────────────────────────────────────────────
# Input area
# ─────────────────────────────────────────────
col_upload, col_question = st.columns([1, 1], gap="large")

with col_upload:
    st.markdown("**Upload an image**")
    uploaded_file = st.file_uploader(
        "Upload an image",
        type=list(config.ALLOWED_EXTENSIONS),
        help="JPG, PNG or WEBP · up to 10 MB · up to 4 096 × 4 096 px · one image at a time",
        label_visibility="collapsed",
    )

    # Validate the upload whenever a new file arrives
    if uploaded_file is not None:
        raw_bytes = uploaded_file.getvalue()
        # Only revalidate if it's a different file than what we already have
        file_hash = hashlib.md5(raw_bytes).hexdigest()
        if st.session_state.get("_file_hash") != file_hash:
            st.session_state["_file_hash"] = file_hash
            val = validate_upload(uploaded_file.name, raw_bytes, config)
            if val.ok:
                st.session_state.image         = val.image
                st.session_state.image_name    = uploaded_file.name
                st.session_state.image_size_kb = round(len(raw_bytes) / 1024, 1)
                # Clear stale result when a new image is uploaded
                st.session_state.result = None
                st.session_state.last_q = ""
            else:
                st.session_state.image = None
                st.error(f"⚠️ {val.message}")

    if st.session_state.image is not None:
        st.image(
            st.session_state.image,
            caption=f"{st.session_state.image_name}  •  "
                    f"{st.session_state.image_size_kb} KB  •  "
                    f"{st.session_state.image.width} × {st.session_state.image.height} px",
            use_container_width=True,
        )
        if st.button("🗑 Remove image", key="btn_remove"):
            st.session_state.image  = None
            st.session_state.result = None
            st.session_state.last_q = ""
            st.session_state.pop("_file_hash", None)
            st.rerun()
    else:
        st.markdown(
            "<div style='border:2px dashed #ccc; border-radius:10px; "
            "padding:40px; text-align:center; color:#888;'>"
            "🖼 Drag an image here or use Browse files<br>"
            "<small>JPG · PNG · WEBP · up to 10 MB</small></div>",
            unsafe_allow_html=True
        )


with col_question:
    st.markdown("**Your question**")
    q_disabled = st.session_state.image is None
    question_text = st.text_area(
        "Your question",
        value="",
        placeholder=(
            "e.g. What is happening in this image?"
            if not q_disabled
            else "Upload an image first, then ask a question about it."
        ),
        height=120,
        disabled=q_disabled,
        label_visibility="collapsed",
        key="question_input",
    )

    if not q_disabled:
        char_count = len(question_text)
        bar_color  = "red" if char_count > config.MAX_QUESTION_LEN else ("orange" if char_count > 450 else "steelblue")
        st.markdown(
            f"<small style='color:{bar_color};'>{char_count} / {config.MAX_QUESTION_LEN} characters</small>",
            unsafe_allow_html=True,
        )

    # Example question chips
    if not q_disabled:
        st.markdown("<small>**Example questions:**</small>", unsafe_allow_html=True)
        example_qs = [
            "What objects are visible in this image?",
            "What is happening in the scene?",
            "What colour is the main object?",
            "Describe what you see in this image.",
        ]
        eq_cols = st.columns(2)
        for i, eq in enumerate(example_qs):
            if eq_cols[i % 2].button(eq, key=f"eq_{i}", use_container_width=True):
                st.session_state["_eq_text"] = eq
                st.rerun()

    # Apply example question if clicked
    if "_eq_text" in st.session_state:
        question_text = st.session_state.pop("_eq_text")

    # Analyse button
    can_analyse = (
        st.session_state.image is not None
        and question_text.strip() != ""
        and len(question_text.strip()) <= config.MAX_QUESTION_LEN
    )
    analyse_btn = st.button(
        "🔍 Analyse",
        disabled=not can_analyse,
        type="primary",
        use_container_width=True,
    )
    if not can_analyse and st.session_state.image is not None:
        if not question_text.strip():
            st.caption("Enter a question to continue.")
        elif len(question_text.strip()) > config.MAX_QUESTION_LEN:
            st.error(f"Question is too long (max {config.MAX_QUESTION_LEN} characters).")


# ─────────────────────────────────────────────
# Analysis execution
# ─────────────────────────────────────────────
if analyse_btn and can_analyse:
    q_result = validate_question(question_text, config)
    if not q_result.ok:
        st.error(q_result.message)
    else:
        # Clear stale result if the question changed
        if st.session_state.last_q != q_result.cleaned:
            st.session_state.result = None

        with st.spinner("Analysing your image… (the first run can take a little while while models load)"):
            vqa_model = _load_vqa()
            detector  = _load_detector()
            st.session_state.result = run_analysis(
                image=st.session_state.image,
                question=q_result.cleaned,
                vqa_model=vqa_model,
                detector=detector,
                cfg=config,
            )
            st.session_state.last_q = q_result.cleaned


# ─────────────────────────────────────────────
# Result display
# ─────────────────────────────────────────────
result: AnalysisResult = st.session_state.result

if result is not None:
    st.divider()

    # --- Status chip ---
    if result.status == "success":
        st.success("✅ Analysis complete — both models finished running. This does not mean the results are correct.")
    elif result.status == "partial":
        st.warning("⚠️ Partial result — one of the analysis steps could not be completed.")
    else:
        st.error("❌ Analysis failed — neither model could produce output.")

    # Echo of question
    st.markdown(f"**Your question:** *{result.question}*")

    st.divider()

    # --- SECTION A: VQA Answer ---
    st.markdown(
        "### 💬 Answer *(generated by the VQA model)*",
        help="This is a prediction from a pretrained vision-language model, not a verified fact."
    )

    if result.module_status.get("vqa") == "success" and result.answer:
        st.markdown(
            f"<div style='background:#EFF6FF; border-left:4px solid #2563EB; "
            f"padding:16px 20px; border-radius:0 8px 8px 0; font-size:1.1rem;'>"
            f"{result.answer}"
            f"</div>",
            unsafe_allow_html=True
        )
        st.caption("Source: VQA model (Salesforce BLIP). Generated by a pretrained model — may be incomplete or wrong.")
    elif result.module_status.get("vqa") == "disabled":
        st.info("🔇 The VQA model isn't available. Check the setup instructions.")
    else:
        st.markdown(
            "<div style='border:2px dashed #cbd5e1; border-radius:8px; padding:16px; color:#64748b;'>"
            "⚠️ <strong>No answer available.</strong> The VQA model couldn't produce an answer to your question. "
            "The detected objects below may still be useful."
            "</div>",
            unsafe_allow_html=True,
        )
        if result.errors.get("vqa"):
            st.caption(f"Reason: {result.errors['vqa']}")

    st.divider()

    # --- SECTION B: Detected Objects ---
    st.markdown(
        "### 🧩 Detected objects *(object detector)*",
        help="These are predictions from the object detector only. "
             "Detector confidence applies to each detection, not to the answer above."
    )

    det_status = result.module_status.get("detection")

    if det_status == "success" and len(result.detections) > 0:
        # Annotated image + table side by side
        col_ann, col_tbl = st.columns([1, 1], gap="large")

        with col_ann:
            st.markdown("**Annotated image**")
            if result.annotated_image is not None:
                st.image(result.annotated_image, use_container_width=True)
            st.caption("Source: Object detector")

        with col_tbl:
            st.markdown("**Detection table**")
            rows = []
            for i, det in enumerate(result.detections, 1):
                b = det["box"]
                rows.append({
                    "#":                      i,
                    "Label":                  det["label"],
                    "Detector confidence":    f"{det['confidence']*100:.1f}%",
                    "Approximate location (pixels)": f"{b['x1']}, {b['y1']} → {b['x2']}, {b['y2']}",
                })
            st.dataframe(rows, use_container_width=True, hide_index=True)

        st.caption(
            "⚠️ Detector confidence describes each detection only — "
            "it is **not** a confidence score for the answer above.  \n"
            "The detector recognises a fixed set of object categories, not everything in an image."
        )

    elif det_status == "success" and len(result.detections) == 0:
        st.markdown(
            "<div style='background:#F0FDFA; border:2px solid #0D9488; border-radius:8px; "
            "padding:16px; color:#134E4A;'>"
            "🔍 <strong>No objects detected.</strong> The detector ran successfully but didn't find any objects "
            "from its supported categories above the confidence threshold.  \n"
            "This doesn't mean the image contains no objects, and it doesn't say anything about the answer."
            "</div>",
            unsafe_allow_html=True,
        )
    elif det_status == "disabled":
        st.markdown(
            "<div style='border:2px dashed #cbd5e1; border-radius:8px; padding:16px; color:#94a3b8;'>"
            "🚫 <strong>Object detection unavailable.</strong> The detector model isn't loaded."
            "</div>",
            unsafe_allow_html=True,
        )
    else:
        # failed
        st.markdown(
            "<div style='border:2px dashed #fca5a5; border-radius:8px; padding:16px; color:#7f1d1d;'>"
            "⚠️ <strong>Object detection unavailable.</strong> The object detector couldn't run for this image. "
            "No annotated image or object list is available. The answer above is not affected."
            "</div>",
            unsafe_allow_html=True,
        )
        if result.errors.get("detection"):
            st.caption(f"Reason: {result.errors['detection']}")

    st.divider()

    # --- SECTION C: Notices ---
    if result.warnings:
        st.markdown("### 🔔 Notices")
        for w in result.warnings:
            if w.code.startswith("W-VQA") or w.code.startswith("W-DET-FAILED"):
                st.warning(f"**[{w.code}]** {w.message}")
            elif w.code == "W-DET-NONE":
                st.info(f"**[{w.code}]** {w.message}")
            elif w.code == "W-SLOW":
                st.warning(f"**[{w.code}]** {w.message}")
            else:
                st.info(f"**[{w.code}]** {w.message}")

    # --- SECTION D: About these results ---
    st.markdown("### ℹ️ About these results")
    st.markdown(
        "_UVM combines predictions from pretrained AI models. The answer may be incomplete "
        "or wrong. Detected objects show only what the detector predicted; detector confidence "
        "applies to each detected object, not to the answer. The detector recognises a fixed "
        "set of object categories, not everything in an image. These results are not verified "
        "facts and should not be used for medical, legal, safety-critical, or other high-stakes decisions._"
    )

    # --- Technical details ---
    with st.expander("🔧 Technical details"):
        t = result.timings
        m = result.models
        st.markdown(f"""
| Field | Value |
|---|---|
| VQA model | `{m.get('vqa') or '—'}` |
| Detector model | `{m.get('detection') or '—'}` |
| VQA time | `{f"{t.get('vqa'):.2f}s" if t.get('vqa') else '—'}` |
| Detection time | `{f"{t.get('detection'):.2f}s" if t.get('detection') else '—'}` |
| Total time | `{f"{t.get('total'):.2f}s" if t.get('total') else '—'}` |
| VQA status | `{result.module_status.get('vqa', '—')}` |
| Detection status | `{result.module_status.get('detection', '—')}` |
| Image size | `{result.image_size or '—'}` |
| Request ID | `{result.request_id}` |
""")
        st.caption("Sample values only where values are unavailable. These are real measurements from your session.")

    # --- Action row ---
    st.divider()
    act1, act2 = st.columns(2)
    with act1:
        if st.button("💬 Ask another question", use_container_width=True, type="primary"):
            st.session_state.result = None
            st.session_state.last_q = ""
            st.rerun()
    with act2:
        if st.button("🖼 Upload another image", use_container_width=True):
            st.session_state.image  = None
            st.session_state.result = None
            st.session_state.last_q = ""
            st.session_state.pop("_file_hash", None)
            st.rerun()


# ─────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────
st.divider()
st.caption(
    "UVM — Universal Visual Machine · *See it. Question it. Verify it.* · "
    "Results are model predictions, not verified facts."
)
