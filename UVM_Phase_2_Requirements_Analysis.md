# UVM (Universal Visual Machime)

# Phase 2 --- Requirements Analysis

**Project category:** General-purpose Visual Intelligence\
**Project type:** AI-powered web application\
**Phase status:** Prepared from the Phase 1 idea definition;
implementation and acceptance testing have not yet been performed.\
**Source basis:** `idea.md` and the Phase 2 instructions in
`development_model_uvm.md`.

------------------------------------------------------------------------

## Purpose

Convert the Phase 1 idea into requirements that are specific,
prioritised, and testable. This document defines what the first UVM
prototype must do, how it should behave, what inputs and outputs it
supports, which technologies and models are proposed, and how completion
will be checked.

## 2.1 Product definition carried forward from Phase 1

### Problem statement

Users need a simple way to ask questions about visual information and
receive useful explanations supported by inspectable image-analysis
outputs, without having to operate several separate AI tools.

### Proposed solution

UVM provides one web interface where a user uploads one image, asks a
natural-language question, and receives a response from a pretrained
visual question-answering (VQA) model. A separate pretrained object
detector identifies supported object categories and approximate
locations. The interface presents these outputs in structured, distinct
sections so users can inspect the answer and the detector's results.

### Target users

-   Students exploring educational images, diagrams, and common objects.
-   General users asking questions about photographs and everyday
    scenes.
-   Learners exploring unfamiliar visual concepts.
-   Technical learners inspecting supported technical images.
-   Developers and AI enthusiasts exploring how pretrained models can be
    combined.

### Value proposition

UVM brings image-based question answering and structured visual analysis
into one accessible web application, helping users explore images
through natural-language questions and inspect relevant model outputs in
one place.

### Differentiator

The differentiator is **structured, inspectable visual analysis**. UVM
must distinguish the VQA answer from the object detector's predictions,
show detector evidence where available, and communicate uncertainty. It
must not claim that a detector's confidence score proves the generated
answer is correct.

------------------------------------------------------------------------

## 2.2 Step 1 --- Functional requirements

Functional requirements describe actions the user can perform and
observable behaviour the application must provide.

Priority labels: - **Must have:** required for the first working
prototype. - **Should have:** important to the intended
evidence-oriented experience; implement after the core path works. -
**Could have:** optional if time and compatibility permit. - **Won't
have in the first prototype:** explicitly outside the initial release.

  ----------------------------------------------------------------------------
  ID                Priority          Requirement        Acceptance-oriented
                                                         expected behaviour
  ----------------- ----------------- ------------------ ---------------------
  FR-01             Must have         Open the           The user can start
                                      application        and access the
                                                         Streamlit application
                                                         using the documented
                                                         run instructions.

  FR-02             Must have         Upload one image   The user can select
                                                         one supported image
                                                         file at a time.

  FR-03             Must have         Validate the       The application
                                      uploaded image     checks that the file
                                                         is supported,
                                                         readable, and within
                                                         the configured size
                                                         and dimension limits.

  FR-04             Must have         Preview the image  A valid uploaded
                                                         image is shown before
                                                         analysis.

  FR-05             Must have         Enter a            The user can enter a
                                      natural-language   non-empty question
                                      question           about the image.

  FR-06             Must have         Start analysis     Selecting **Analyse**
                                                         starts processing the
                                                         current image and
                                                         question.

  FR-07             Must have         Run visual         The application
                                      question answering passes the image and
                                                         question to a
                                                         compatible pretrained
                                                         VQA model and
                                                         receives an answer or
                                                         a clear failure
                                                         result.

  FR-08             Must have         Display the answer A successful VQA
                                                         result is displayed
                                                         in a clearly labelled
                                                         answer section.

  FR-09             Must have         Handle analysis    Invalid inputs and
                                      errors             model or inference
                                                         failures produce
                                                         readable messages
                                                         rather than a
                                                         fabricated answer or
                                                         an unhandled
                                                         application crash.

  FR-10             Must have         Keep results tied  The displayed answer
                                      to the submitted   and detections must
                                      input              correspond to the
                                                         image currently being
                                                         analysed, not an
                                                         earlier upload.

  FR-11             Should have       Run object         A lightweight
                                      detection          pretrained YOLO
                                                         detector returns
                                                         supported object
                                                         labels, bounding-box
                                                         coordinates, and
                                                         confidence scores
                                                         where detections are
                                                         available.

  FR-12             Should have       Display an         The application shows
                                      annotated image    an image with
                                                         detector bounding
                                                         boxes when object
                                                         detection succeeds.

  FR-13             Should have       Display a          Each displayed
                                      detection list     detection includes
                                                         its label and
                                                         detector confidence;
                                                         location information
                                                         is available through
                                                         its box or
                                                         coordinates.

  FR-14             Should have       Separate outputs   The VQA answer,
                                      by source          detector output, and
                                                         warnings appear in
                                                         distinct labelled
                                                         areas.

  FR-15             Should have       Explain            The interface makes
                                      uncertainty and    clear that model
                                      limitations        outputs are
                                                         predictions and that
                                                         detection confidence
                                                         is not the confidence
                                                         of the VQA answer.

  FR-16             Could have        Extract visible    If time and package
                                      text with OCR      compatibility permit,
                                                         OCR may be added as a
                                                         separately labelled
                                                         optional analysis
                                                         output.

  FR-17             Could have        Download an        A user may download a
                                      analysis summary   structured summary
                                                         after the core
                                                         prototype is stable.

  FR-18             Could have        Compare two images Defer until the
                                      or maintain richer single-image workflow
                                      history            is reliable; neither
                                                         feature is required
                                                         for the first
                                                         version.

  FR-19             Won't have        Train a custom     Use compatible
                                      model or build a   pretrained
                                      foundation model   checkpoints for the
                                                         prototype.

  FR-20             Won't have        Accounts,          These features are
                                      authentication,    outside the
                                      persistent cloud   first-version scope.
                                      image storage, or  
                                      multi-user         
                                      collaboration      

  FR-21             Won't have        Real-time video    The first version
                                      analysis or        processes one
                                      guaranteed         uploaded image and
                                      interpretation of  provides best-effort
                                      every image        model predictions.
                                      category           

  FR-22             Won't have        Medical, legal,    UVM is an exploratory
                                      safety-critical,   information tool, not
                                      or other           an authoritative
                                      high-stakes        decision system.
                                      decisions          
  ----------------------------------------------------------------------------

### Core end-to-end workflow

1.  Open UVM.
2.  Upload one supported image.
3.  Preview the image.
4.  Enter a question.
5.  Select **Analyse**.
6.  Show processing feedback while inference runs.
7.  Run VQA and, when included in the working scope, object detection.
8.  Display the VQA answer separately from detections and
    annotated-image evidence.
9.  Show any limitations or module failures.
10. Allow the user to ask another question or upload another image.

**Implementation order:** First make the upload → question → VQA →
answer path work end to end. Integrate detection and richer evidence
presentation after that path is stable.

------------------------------------------------------------------------

## 2.3 Step 2 --- Non-functional requirements

These requirements define quality, reliability, usability, and
operational behaviour.

  -----------------------------------------------------------------------------
  ID                Requirement         Definition for    How to check it
                                        the first         
                                        prototype         
  ----------------- ------------------- ----------------- ---------------------
  NFR-01            Usability           The interface     Ask someone
                                        should make the   unfamiliar with the
                                        next action       project to complete
                                        obvious and use   the
                                        understandable    upload-and-question
                                        labels.           workflow and record
                                                          confusion.

  NFR-02            Input robustness    Unsupported,      Run the invalid-input
                                        unreadable,       tests listed in Phase
                                        corrupted,        7.
                                        oversized, or     
                                        missing inputs    
                                        must be handled   
                                        gracefully.       

  NFR-03            Processing feedback The user must see Observe the UI during
                                        that analysis is  inference.
                                        in progress after 
                                        selecting         
                                        Analyse.          

  NFR-04            Practical resource  Model size,       Record approximate
                    use                 inference time,   inference time and
                                        and memory use    note CPU/GPU and
                                        must be practical memory constraints.
                                        on the available  
                                        development       
                                        machine.          

  NFR-05            Model lifecycle     Models should be  Inspect the
                                        loaded once per   model-loading path
                                        application       and repeat inference
                                        session or        to check that loading
                                        through an        is not repeated
                                        appropriate       unnecessarily.
                                        Streamlit caching 
                                        mechanism, rather 
                                        than              
                                        unnecessarily     
                                        reloaded for each 
                                        question.         

  NFR-06            Privacy-conscious   Uploaded images   Review file-handling
                    handling            should not be     and storage
                                        exposed or        behaviour; document
                                        persistently      any temporary
                                        stored            processing or
                                        unnecessarily.    caching.
                                        The first version 
                                        does not require  
                                        persistent cloud  
                                        storage.          

  NFR-07            Honest output       Predictions must  Review answer,
                                        be labelled as    detector, and warning
                                        model outputs;    sections for
                                        uncertainty and   unsupported claims.
                                        module            
                                        limitations must  
                                        be communicated.  

  NFR-08            Output separation   VQA answers and   Check the result
                                        detector scores   display and common
                                        must remain       result structure.
                                        distinct and      
                                        correctly         
                                        labelled.         

  NFR-09            Maintainability     Interface,        Review project
                                        validation,       structure and module
                                        preprocessing,    responsibilities.
                                        VQA, detection,   
                                        orchestration,    
                                        and presentation  
                                        logic should be   
                                        separated into    
                                        understandable    
                                        modules.          

  NFR-10            Reproducibility     Dependency        Follow the README in
                                        versions and run  a clean environment.
                                        instructions      
                                        should be         
                                        recorded.         

  NFR-11            Failure isolation   If one optional   Simulate or trigger a
                                        analysis module   module failure and
                                        fails, the        inspect the remaining
                                        application       result.
                                        should report     
                                        that failure and  
                                        preserve other    
                                        valid results     
                                        where possible.   

  NFR-12            Scope control       Optional features Review the task board
                                        must not delay a  and defer OCR or
                                        working core      other extras if core
                                        flow.             acceptance tests are
                                                          not passing.
  -----------------------------------------------------------------------------

No unsupported promise is made about a particular response time or
accuracy percentage. Performance and quality will be measured on the
available hardware and the selected pretrained checkpoints.

------------------------------------------------------------------------

## 2.4 Step 3 --- Input requirements

The Phase 1 idea specifies image upload but does not prescribe exact
limits. The following are **initial prototype defaults** to make
validation implementable; they should be confirmed against the selected
model and available hardware before coding.

  -----------------------------------------------------------------------
  Input property                      Initial requirement
  ----------------------------------- -----------------------------------
  Image count                         One image per analysis request.

  File formats                        JPEG/JPG, PNG, and WEBP, subject to
                                      successful decoding by
                                      Pillow/OpenCV and compatibility
                                      with the selected models.

  Maximum upload size                 10 MB per image as an initial
                                      configurable limit.

  Maximum dimensions                  4096 × 4096 pixels as an initial
                                      configurable limit.

  File validity                       The file must decode as a valid
                                      image. Extension alone is not
                                      sufficient.

  Colour handling                     Convert to RGB where required by
                                      the selected model; preserve the
                                      original image for preview and
                                      presentation.

  Question                            A non-empty natural-language
                                      question related to the image.

  Question length                     Set a practical configurable
                                      character limit in the interface;
                                      initial default: 500 characters.
                                      This is an application input limit,
                                      not a model capability guarantee.

  Missing input                       If no image or no question is
                                      supplied, show a clear message and
                                      do not start inference.

  Unsupported/corrupt input           Reject the file with a useful
                                      explanation rather than crashing.

  Privacy                             Process the uploaded image for the
                                      requested analysis; do not add
                                      persistent cloud image storage in
                                      this version.
  -----------------------------------------------------------------------

### Input validation sequence

1.  Confirm a file was selected.
2.  Check the file type against the supported formats.
3.  Check file size before model inference.
4.  Attempt to decode the image safely.
5.  Check width and height against the configured limits.
6.  Convert to the model's expected colour format as needed.
7.  Confirm the question is not empty and is within the configured
    length limit.
8.  Only then allow inference to begin.

### Image resizing

Do not resize every image arbitrarily. Apply resizing only where
required by a model or to meet the chosen resource limits. Preserve the
original image for user display and ensure the preprocessing used in
tests matches the application preprocessing.

------------------------------------------------------------------------

## 2.5 Step 4 --- Output requirements

### Required minimum output

  -----------------------------------------------------------------------
  Output                  Required content        Source
  ----------------------- ----------------------- -----------------------
  Question                The question submitted  User input
                          for the current         
                          analysis.               

  Answer                  Natural-language        VQA model
                          response to the         
                          question, or a clear    
                          failure message if VQA  
                          cannot complete.        

  Status                  Success, partial        Application
                          success, or failure     orchestration
                          state appropriate to    
                          the completed modules.  

  Limitations/warnings    Relevant uncertainty,   Application and model
                          unavailable-module, or  status
                          processing warnings.    
  -----------------------------------------------------------------------

### Intended evidence-oriented output

  -----------------------------------------------------------------------
  Output                  Required content when   Source
                          the detector succeeds   
  ----------------------- ----------------------- -----------------------
  Annotated image         Original image with     Object detector and
                          predicted bounding      image-annotation code
                          boxes and labels.       

  Detected-object list    Predicted class label   Object detector
                          for each detection.     

  Confidence              Detector's confidence   Object detector
                          score for each          
                          detection, shown with   
                          an appropriate label or 
                          percentage format.      

  Approximate location    Bounding-box            Object detector
                          coordinates or visible  
                          box on the image.       

  Module labels           Clear identification of Application UI
                          which output came from  
                          VQA and which came from 
                          object detection.       
  -----------------------------------------------------------------------

### Common internal result structure

The orchestration layer should return one predictable structure, even
when a module fails. A practical starting schema is:

``` python
result = {
    "question": "",
    "answer": None,
    "detections": [],
    "annotated_image": None,
    "warnings": [],
    "status": "failure",
    "module_status": {
        "vqa": "not_run",
        "detection": "not_run"
    }
}
```

Each detection should carry the fields actually returned by the
detector, normalised into a consistent format, for example:

``` python
{
    "label": "predicted class label",
    "confidence": 0.0,
    "box": {
        "x1": 0,
        "y1": 0,
        "x2": 0,
        "y2": 0
    }
}
```

The example values are schema examples, not real model predictions. Do
not manufacture missing detection values. If a module is not run or
fails, represent that state explicitly.

### Evidence policy

-   A VQA answer is a model-generated answer to a question; it is not
    automatically verified.
-   A detection and bounding box indicate what the detector predicted
    and where.
-   A detector confidence score describes the detector's prediction
    only. It is **not** a confidence score for the VQA answer.
-   Do not imply that an object box proves an entire natural-language
    explanation.
-   Keep missing or failed outputs visibly distinct from valid empty
    results.

------------------------------------------------------------------------

## 2.6 Step 5 --- Model requirements

### Model A: Visual question answering

**Purpose:** Answer a user's natural-language question in relation to
the uploaded image.

**Proposed model family:** A compatible pretrained vision-language
model, with a BLIP VQA checkpoint as the initial candidate specified in
the development model.

**Requirements:** 1. Accept an image and a question in the checkpoint's
expected format. 2. Return an answer in a predictable form. 3. Be
loadable through the chosen Python/PyTorch/Transformers environment. 4.
Run within the available CPU/GPU memory and practical inference time. 5.
Be tested independently before UI integration. 6. Fail with a clear
error state rather than fabricated text if loading or inference fails.

**Selection checks before implementation:** - Confirm the exact
checkpoint and its documented input format. - Confirm compatibility with
installed Transformers and PyTorch versions. - Confirm the model can run
on the target hardware. - Run a small local smoke test with a permitted
test image and question. - Record the exact checkpoint identifier and
any limitations in the project log.

### Model B: Object detection

**Purpose:** Identify supported object categories and return approximate
locations and detector confidence scores.

**Proposed model family:** A lightweight pretrained YOLO model, as
specified in the development model.

**Requirements:** 1. Return predicted class labels, confidence values,
and bounding boxes where available. 2. Produce an annotated image for
display. 3. Use the detector's actual output values; do not invent
labels or scores. 4. Keep detector confidence distinct from VQA answer
confidence. 5. Be tested independently before connecting it to the
interface. 6. Explain that the detector recognises supported categories,
not every possible object.

**Selection checks before implementation:** - Confirm the exact
lightweight YOLO checkpoint and its licence/usage conditions. - Confirm
package and checkpoint compatibility. - Confirm that inference runs on
the available device. - Test bounding-box rendering and confidence
formatting. - Record the exact checkpoint and any category limitations.

### Optional Model C: OCR

OCR is a **Could have**, not a must-have. Add it only after the upload →
question → VQA → answer workflow and the planned detection/evidence path
are stable. OCR output must be labelled separately and must not be
implied to be available if the OCR module is not installed or fails.

------------------------------------------------------------------------

## 2.7 Step 6 --- Technology stack

The following stack follows the development model and the Phase 1 idea.
Exact versions should be selected and recorded during environment setup.

  -----------------------------------------------------------------------
  Area                    Proposed technology     Responsibility
  ----------------------- ----------------------- -----------------------
  Language                Python                  Application logic and
                                                  model integration

  Web interface           Streamlit               Upload, preview,
                                                  question input,
                                                  processing state, and
                                                  result display

  Deep-learning framework PyTorch                 Model execution

  Model integration       Hugging Face            Loading and running the
                          Transformers            selected VQA checkpoint

  Object detection        Ultralytics YOLO        Detection, class
                                                  labels, confidence
                                                  values, and bounding
                                                  boxes

  Image processing        Pillow and OpenCV       Image decoding, colour
                                                  conversion,
                                                  preprocessing, and
                                                  annotation

  Optional text           OCR library/model,      Reading visible text if
  extraction              selected later          time and compatibility
                                                  permit

  Version control         Git                     Stable checkpoints and
                                                  change history

  Dependency record       `requirements.txt`      Documenting installable
                                                  package dependencies

  Documentation           `README.md` and project Setup, run
                          log                     instructions,
                                                  decisions, and
                                                  limitations
  -----------------------------------------------------------------------

### Compatibility rule

Do not assume that arbitrary latest package versions are mutually
compatible. Select and smoke-test the Python, PyTorch, Transformers,
Ultralytics, Pillow, OpenCV, and Streamlit versions together. Record the
working versions in `requirements.txt`.

------------------------------------------------------------------------

## 2.8 Step 7 --- Prioritised scope

### Must have --- first working end-to-end path

-   Start the Streamlit application.
-   Upload and validate one image.
-   Preview the image.
-   Enter a non-empty question.
-   Run the selected pretrained VQA model.
-   Display the generated answer.
-   Show processing feedback and clear errors.
-   Keep output tied to the current image and question.

### Should have --- intended first-version evidence experience

-   Integrate a lightweight pretrained YOLO detector.
-   Display detected objects, detector confidence scores, and bounding
    boxes.
-   Display an annotated image.
-   Separate VQA output from detector output.
-   Show uncertainty and module limitations.
-   Handle partial module failures without inventing results.

### Could have --- only after core stability

-   OCR for visible text.
-   Downloadable analysis summary.
-   Image comparison.
-   Additional visual-analysis modules.
-   More detailed analysis history.

### Won't have in the first prototype

-   Training a custom model or building a foundation model from scratch.
-   User accounts or authentication.
-   Persistent cloud image storage or large-scale database
    infrastructure.
-   Real-time video analysis.
-   Multi-user collaboration.
-   Guaranteed interpretation of every image category.
-   Medical, legal, safety-critical, or other high-stakes
    decision-making.

**Priority rule:** If time, hardware, or package compatibility becomes a
problem, protect the working VQA end-to-end path first. Defer optional
features rather than displaying simulated or fabricated results.

------------------------------------------------------------------------

## 2.9 Step 8 --- Acceptance criteria

These are pass/fail checks for the first prototype. They define what
must be demonstrated; they do not claim that any test has already
passed.

  -----------------------------------------------------------------------------------
  Test ID           Requirement under Test input/action Pass condition
                    test                                
  ----------------- ----------------- ----------------- -----------------------------
  AC-01             Application       Run the           Streamlit starts and the main
                    startup           documented start  page opens without an
                                      command.          unhandled error.

  AC-02             Valid upload      Upload a valid    The file is accepted and
                                      supported image.  previewed.

  AC-03             No image          Attempt analysis  Analysis is blocked and a
                                      without selecting clear message appears.
                                      an image.         

  AC-04             Unsupported file  Select a          The file is rejected with a
                                      non-supported     readable explanation.
                                      file type.        

  AC-05             Corrupt file      Upload a file     The application reports an
                                      that cannot be    invalid image without
                                      decoded as an     crashing.
                                      image.            

  AC-06             Size/dimension    Upload an image   The application rejects it or
                    limit             exceeding the     explains the required
                                      configured limit. corrective action before
                                                        inference.

  AC-07             Empty question    Submit a valid    Inference is not started and
                                      image with an     a clear validation message
                                      empty question.   appears.

  AC-08             Normal question   Submit a valid    VQA returns an answer, or a
                                      image and a       clear
                                      relevant          model-unavailable/inference
                                      question.         error is displayed.

  AC-09             Answer            Complete a        The answer appears in the
                    presentation      successful VQA    labelled answer section and
                                      request.          corresponds to the current
                                                        request.

  AC-10             Loading feedback  Run a request     The UI visibly indicates that
                                      that takes        processing is underway.
                                      measurable time.  

  AC-11             Detector          Run detection on  The detector returns its
                    integration       a supported test  actual outputs or a clear
                                      image.            failure status.

  AC-12             Detection         Use an image      Labels, scores, and boxes are
                    evidence          where the         displayed from the detector's
                                      detector returns  actual output.
                                      detections.       

  AC-13             Annotated image   Complete          The annotated image is shown
                                      detection         and its boxes correspond to
                                      successfully.     the detector coordinates.

  AC-14             Output-source     Inspect a result  VQA answer and detector
                    separation        with both modules scores are labelled
                                      available.        separately; detector
                                                        confidence is not described
                                                        as answer confidence.

  AC-15             Module failure    Make one module   The failure is reported;
                    isolation         unavailable or    other successful outputs
                                      trigger a         remain available where
                                      controlled test   possible; no missing output
                                      failure.          is fabricated.

  AC-16             Result            Analyse one       The second result does not
                    consistency       image, then       incorrectly display stale
                                      upload a          output from the first
                                      different image   request.
                                      and ask another   
                                      question.         

  AC-17             Limitations       Inspect the       The user is told that
                                      result view and   predictions can be inaccurate
                                      explanatory text. and are not verified facts.

  AC-18             Clean setup       Follow the README Dependencies and startup
                                      in a clean        instructions are sufficient
                                      environment.      to reproduce the run, subject
                                                        to model download and
                                                        hardware requirements.
  -----------------------------------------------------------------------------------

### Evidence to collect during acceptance testing

For each test, record: - Test ID. - Date and environment. - Expected
result. - Actual result. - Pass/fail. - Relevant error text or
screenshot where useful. - Follow-up issue if the test fails.

------------------------------------------------------------------------

## 2.10 Phase 2 deliverables

-   [x] Functional requirements list.
-   [x] Non-functional requirements list.
-   [x] Input specification, including initial configurable limits.
-   [x] Output specification and common result structure.
-   [x] Proposed model and technology shortlist.
-   [x] Prioritised feature list.
-   [x] Acceptance criteria for the must-have workflow and supporting
    first-version features.

## 2.11 Phase 2 exit criteria

  -----------------------------------------------------------------------
  Exit criterion from the development Status in this document
  model                               
  ----------------------------------- -----------------------------------
  Every must-have feature is specific Defined in FR requirements and AC
  and testable.                       tests.

  Input and output limits are         Initial limits and output schema
  defined.                            are defined; limits must be
                                      confirmed against selected
                                      models/hardware.

  Model choices are compatible with   Model families and compatibility
  the intended tasks.                 checks are specified; actual
                                      compatibility still requires a
                                      smoke test.

  Features are prioritised.           Must have / Should have / Could
                                      have / Won't have categories are
                                      defined.

  Acceptance criteria exist for every Acceptance tests AC-01 through
  must-have feature.                  AC-10 cover the core workflow;
                                      additional tests cover evidence and
                                      integration.
  -----------------------------------------------------------------------

### Gate decision

**Phase 2 document status: PREPARED.** The requirements are defined
sufficiently to plan implementation. The gate should be considered fully
satisfied after the input limits and exact model checkpoints are
confirmed against the available hardware and a compatibility smoke test
is completed. Do not treat written requirements as proof that the
application already works.

------------------------------------------------------------------------

## 2.12 Open decisions to record before coding

These items are implementation choices, not changes to the project idea:

1.  Exact pretrained BLIP VQA checkpoint.
2.  Exact lightweight YOLO checkpoint.
3.  Python and package versions that work together.
4.  Whether the target machine will use CPU or a configured CUDA GPU.
5.  Confirmation of the initial 10 MB, 4096 × 4096, and 500-character
    input limits.
6.  Whether OCR remains deferred (recommended unless the core path is
    already stable).

Record the final decisions in the project log before or during Phase 3
planning.
