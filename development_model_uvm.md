**Project:** RealityCheck  
**Project type:** General-purpose visual intelligence web application  
**Core concept:** Upload an image, ask a question about it, and receive a natural-language response supported by visible analysis evidence.  
**Primary technical areas:** Computer vision, natural-language processing, deep learning, multimodal AI, and web application development.

---

## How to use this development model

Work through the phases **in order**. Do not begin a later phase until the current phase's exit criteria are met.

Each phase contains:

1. **Steps** — actions to perform in the listed order.
2. **Deliverables** — tangible outputs to save or produce.
3. **Exit criteria** — checks that must pass before moving forward.

If an exit criterion fails, fix the issue in the current phase and repeat the relevant checks. Keep decisions and changes in a project log.

### Project constraints

- Build a working prototype first; do not attempt to build a universal AI system in the first version.
- Use pretrained models. Do not spend the prototype schedule training a model.
- Keep the first version to one uploaded image and one question at a time.
- Treat model outputs as predictions, not guaranteed facts.
- Show the user what the system detected and where possible, rather than presenting generated text as unquestionable truth.
- Do not position the prototype as a medical, legal, safety, or other high-stakes decision system.

---

# Phase 1 — Idea and Problem Definition

**Purpose:** Establish exactly what the project is, who it helps, and what problem it solves.

## Sequential steps

1. **Identify the problem.**  
   People often need help interpreting visual information such as photographs, screenshots, diagrams, objects, and other images. Manually extracting meaning can take time or require specialist knowledge.

2. **Define the proposed solution.**  
   RealityCheck is a web application that accepts an image and a natural-language question, analyses the image using pretrained AI models, and returns an answer with supporting visual-analysis information.

3. **Define the broad application domain.**  
   Set the domain as **General-purpose Visual Intelligence**. The prototype should be useful for exploring different kinds of ordinary images rather than being restricted to one industry.

4. **Identify the intended user.**  
   Define the initial user as someone who wants to understand or inspect an image without manually running separate computer-vision tools.

5. **Write the core value proposition.**  
   Example: *“RealityCheck turns an image into an explorable source of information by combining visual detection and natural-language question answering.”*

6. **Define the differentiator.**  
   Do not claim that image question-answering alone is unique. Focus on combining visual analysis with an evidence panel that shows detected objects, model outputs, and limitations alongside the answer.

7. **Set the first-version boundary.**  
   Decide what the prototype will and will not do. Keep the initial scope small enough to implement and test within the available time.

## Deliverables

- One-paragraph problem statement.
- One-paragraph proposed solution.
- Defined application domain and intended user.
- One-sentence value proposition.
- Initial scope statement.

## Exit criteria

- [ ] The problem is clearly stated.
- [ ] The proposed solution directly addresses that problem.
- [ ] The application domain is defined.
- [ ] The intended user is identified.
- [ ] The differentiator is realistic and not based on unsupported claims.
- [ ] The first-version scope is achievable.

**Gate:** Proceed to Phase 2 only when all items above are checked.

---

# Phase 2 — Requirements Analysis

**Purpose:** Convert the idea into specific, testable requirements.

## Sequential steps

1. **List the functional requirements.**  
   Define what the user must be able to do:
   - Open the application.
   - Upload an image.
   - Preview the uploaded image.
   - Enter a question about the image.
   - Start the analysis.
   - View a natural-language answer.
   - View detected objects and their confidence scores, where available.
   - View the annotated image with detection boxes, where supported.
   - Receive a clear error or limitation message when analysis cannot be completed.

2. **List the non-functional requirements.**  
   Define how the application should behave:
   - Interface should be simple and understandable.
   - Invalid or unsupported files should be handled gracefully.
   - The application should provide useful feedback while processing.
   - Model loading and inference should be practical on the available hardware.
   - The application should not expose private uploaded images unnecessarily.
   - Results should distinguish model predictions from verified facts.

3. **Define input requirements.**  
   Specify supported image formats, maximum upload size, and any image-dimension limits. Choose practical limits based on the selected models and framework.

4. **Define output requirements.**  
   Specify the minimum response structure:
   - Answer to the user's question.
   - Detected-object list, if detection is enabled.
   - Annotated image, if detection is enabled.
   - Short limitations or uncertainty note.

5. **Define model requirements.**  
   Select pretrained models that match the tasks:
   - Object detection: a lightweight YOLO model.
   - Visual question answering: a suitable pretrained vision-language model such as a BLIP VQA checkpoint.
   - Optional text extraction: an OCR model or library, only if time and compatibility permit.

6. **Define the technology stack.**  
   A practical prototype stack is:
   - Python for application logic.
   - Streamlit for the web interface.
   - PyTorch and Transformers for pretrained deep-learning models.
   - Ultralytics YOLO for object detection.
   - OpenCV and Pillow for image handling.
   - Optional OCR library for text extraction.

7. **Prioritise requirements.**  
   Classify each requirement:
   - **Must have:** image upload, question input, model inference, answer display, basic error handling.
   - **Should have:** object detection, annotated image, confidence display.
   - **Could have:** OCR, downloadable report, image comparison, analysis history.
   - **Won't have in the first prototype:** user accounts, cloud database, model training, multi-user collaboration, high-stakes recommendations.

8. **Write acceptance criteria.**  
   For every must-have requirement, write a simple pass/fail test. Example: “Given a supported image and a non-empty question, the application runs inference and displays a response or a clear error.”

## Deliverables

- Functional requirements list.
- Non-functional requirements list.
- Input/output specification.
- Model and technology shortlist.
- Prioritised feature list.
- Acceptance criteria.

## Exit criteria

- [ ] Every must-have feature is specific and testable.
- [ ] Input and output limits are defined.
- [ ] Model choices are compatible with the intended tasks.
- [ ] Features are prioritised.
- [ ] Acceptance criteria exist for every must-have feature.

**Gate:** Proceed to Phase 3 only when the requirements are clear and testable.

---

# Phase 3 — Project Planning

**Purpose:** Decide the implementation order, allocate time, identify dependencies, and reduce project risk.

## Sequential steps

1. **Break the project into modules.**
   - User interface.
   - Image upload and validation.
   - Image preprocessing.
   - Object detection.
   - Visual question answering.
   - Result orchestration.
   - Evidence and result display.
   - Error handling and testing.

2. **Identify dependencies.**  
   The interface depends on the input specification. Inference depends on successful model installation and loading. Result display depends on a stable output format. Testing depends on a working end-to-end flow.

3. **Choose the implementation order.**  
   Build a thin end-to-end path first: upload image → ask question → run VQA → display answer. Add object detection and evidence display after that path works.

4. **Create a task schedule.**  
   For a four-hour prototype, use this as a target allocation:
   - 0–20 minutes: finalise scope and environment.
   - 20–50 minutes: build upload and preview interface.
   - 50–100 minutes: integrate and test visual question answering.
   - 100–145 minutes: integrate object detection.
   - 145–185 minutes: connect outputs and build evidence display.
   - 185–220 minutes: end-to-end testing and fixes.
   - 220–240 minutes: prepare and run the deployment/demo.

   This is a timebox, not a guarantee. If a model integration takes longer, protect the working end-to-end path and defer optional features.

5. **Identify technical risks.**
   - Model downloads may take time.
   - Package versions may conflict.
   - Model inference may exceed available GPU memory.
   - A model may not support the question format expected by the application.
   - Predictions may be inaccurate or inconsistent.
   - Internet access may be unavailable during the demonstration.

6. **Define fallback options.**
   - Use a smaller model if memory or latency is a problem.
   - Run inference on CPU if GPU setup fails and the model remains usable.
   - Defer OCR if the core flow is not stable.
   - Show a clear model-unavailable message rather than fabricating a result.
   - Keep a small set of test images available locally.

7. **Create a project folder and task board.**  
   Track each task as Not Started, In Progress, Blocked, or Complete.

8. **Set a version-control checkpoint.**  
   Initialise Git and commit the project structure and dependency files before major integration work.

## Deliverables

- Module breakdown.
- Dependency/order plan.
- Timeboxed schedule.
- Risk and fallback list.
- Task board.
- Project repository.

## Exit criteria

- [ ] Modules and dependencies are identified.
- [ ] The core end-to-end path is scheduled first.
- [ ] Risks have practical fallback options.
- [ ] Tasks have a clear implementation order.
- [ ] A project repository and initial checkpoint exist.

**Gate:** Proceed to Phase 4 when the implementation path and fallback plan are ready.

---

# Phase 4 — System and Technical Design

**Purpose:** Define how the application components communicate before writing the main implementation.

## Sequential steps

1. **Draw the high-level architecture.**

   ```text
   User
     |
     v
   Streamlit Interface
     |
     v
   Image Upload and Validation
     |
     v
   Image Preprocessing
     |
     +-------------------------+
     |                         |
     v                         v
   YOLO Object Detection    VQA Model
     |                         |
     v                         v
   Detected Objects         Natural-language Answer
     |                         |
     +------------+------------+
                  |
                  v
        Result Orchestration
                  |
                  v
       Answer and Evidence Panel
   ```

2. **Define module responsibilities.**
   - **Interface:** collects the image and question and displays results.
   - **Validation:** checks file type, size, and whether an image can be opened.
   - **Preprocessing:** converts and resizes images as required by the models.
   - **YOLO module:** returns detected classes, confidence scores, and bounding boxes.
   - **VQA module:** returns an answer to a question about the image.
   - **Orchestration:** combines available outputs into a consistent result structure.
   - **Presentation:** displays the answer, annotated image, detections, and limitations.

3. **Define the data flow.**  
   Decide what each module receives and returns. Keep model-specific code separate from interface code.

4. **Define a common result structure.**  
   For example:

   ```python
   result = {
       "question": "",
       "answer": "",
       "detections": [],
       "annotated_image": None,
       "warnings": [],
       "status": "success"
   }
   ```

   Each detection may contain a class label, confidence score, and bounding-box coordinates.

5. **Define the evidence policy.**  
   Keep evidence tied to the model that produced it. A YOLO detection is evidence that the detector predicted an object in a region; it does not prove that every sentence in the VQA answer is correct. Do not present detector confidence as the confidence of the generated answer.

6. **Define failure handling.**  
   Specify what happens if an image is invalid, a model fails to load, inference times out, or one analysis module fails while another succeeds.

7. **Define model lifecycle.**  
   Load models once when the application starts or through an appropriate caching mechanism. Avoid reloading large models for every question.

8. **Review the design against the requirements.**  
   Remove any component that does not support a requirement in the first version.

## Deliverables

- Architecture diagram.
- Module responsibility descriptions.
- Data-flow definition.
- Common result schema.
- Evidence and error-handling rules.

## Exit criteria

- [ ] Every required feature maps to one or more modules.
- [ ] Module inputs and outputs are defined.
- [ ] The result structure is agreed.
- [ ] Evidence is not overstated.
- [ ] Failure cases have defined behaviour.
- [ ] The design is small enough for the prototype schedule.

**Gate:** Proceed to Phase 5 only when the architecture and data flow are understandable and consistent.

---

# Phase 5 — UI/UX Design

**Purpose:** Plan a clear user journey and a practical interface before implementing the screens.

## Sequential steps

1. **Define the main user journey.**
   1. User opens RealityCheck.
   2. User sees a short explanation of the application.
   3. User uploads an image.
   4. User previews the image.
   5. User enters a question.
   6. User selects Analyse.
   7. User sees a processing indicator.
   8. User receives an answer and supporting analysis.
   9. User can change the question or upload another image.

2. **Sketch the page layout.**  
   Use a simple single-page layout:
   - Header: project name and short description.
   - Input area: image uploader and question field.
   - Action area: Analyse button and processing status.
   - Main result area: answer.
   - Evidence area: annotated image and detected-object list.
   - Footer or note: model limitations.

3. **Design the empty state.**  
   Explain what the user should upload and how to ask a question.

4. **Design the loading state.**  
   Show that analysis is in progress. Avoid leaving the user unsure whether the button worked.

5. **Design the success state.**  
   Give the answer visual priority, then show detections and the annotated image as supporting information.

6. **Design error states.**  
   Include readable messages for unsupported formats, missing questions, oversized images, and model failures.

7. **Apply basic visual consistency.**  
   Use a small, consistent colour palette, readable typography, clear spacing, and consistent button styles. Prioritise clarity over decoration.

8. **Review the interface against the user journey.**  
   Check that the next action is obvious at every step and that the result does not imply certainty the models cannot guarantee.

## Deliverables

- User-flow sequence.
- Rough wireframe or screen sketch.
- Defined empty, loading, success, and error states.
- Basic visual style decisions.

## Exit criteria

- [ ] The user journey is complete from upload to result.
- [ ] The main page layout is defined.
- [ ] Loading, success, empty, and error states are covered.
- [ ] Evidence is visually distinct from generated answers.
- [ ] The interface can be implemented with the selected framework.

**Gate:** Proceed to Phase 6 when the screen structure and user journey are settled.

---

# Phase 6 — Development and Coding

**Purpose:** Implement the application in small, testable steps, preserving a working version throughout development.

## Sequential steps

1. **Prepare the development environment.**
   - Create and activate a Python virtual environment.
   - Install the minimum required packages.
   - Record package versions in a requirements file.
   - Confirm Python, PyTorch, and the selected device are available.
   - Test GPU availability if using CUDA; do not assume it is configured correctly.

2. **Create the project structure.**

   ```text
   realitycheck/
   ├── app.py
   ├── requirements.txt
   ├── README.md
   ├── models/
   │   ├── detector.py
   │   └── vqa.py
   ├── core/
   │   ├── image_utils.py
   │   ├── validation.py
   │   └── pipeline.py
   └── tests/
       └── test_validation.py
   ```

3. **Build the basic interface.**
   - Create the Streamlit application.
   - Add the title and short explanation.
   - Add image upload.
   - Add image preview.
   - Add a question input.
   - Add the Analyse button.

4. **Implement image validation.**
   - Check that a file was uploaded.
   - Check that the format is supported.
   - Check that the file can be opened as an image.
   - Apply the defined size and dimension limits.
   - Display a useful error message for invalid input.

5. **Implement image preprocessing.**
   - Convert images to the colour format expected by the models.
   - Preserve the original image for display.
   - Resize only where required by a model.
   - Keep preprocessing consistent between tests and application use.

6. **Integrate the VQA model.**
   - Select and load a suitable pretrained checkpoint.
   - Write a separate inference function.
   - Pass the image and user's question in the format expected by the checkpoint.
   - Return the answer in a predictable format.
   - Test the model independently before connecting it to the interface.

7. **Connect VQA to the interface.**
   - Call the inference function when Analyse is selected.
   - Display a loading indicator.
   - Display the returned answer.
   - Handle model errors without crashing the application.

8. **Integrate the YOLO detector.**
   - Load a lightweight pretrained detector.
   - Write a separate detection function.
   - Return class labels, confidence values, and bounding boxes.
   - Generate an annotated image for display.
   - Test detection independently before connecting it to the interface.

9. **Connect object detection to the interface.**
   - Display the annotated image.
   - Display a list or table of detected objects and their scores.
   - Explain that confidence scores belong to the detector, not the VQA answer.

10. **Build the orchestration layer.**
    - Call the required analysis modules.
    - Collect successful outputs in the common result structure.
    - Keep module failures separate so one failure does not silently become a fabricated result.
    - Add warnings when an output is unavailable or uncertain.

11. **Implement the evidence panel.**
    - Show detections and their locations where available.
    - Keep the VQA answer visually separate from detector output.
    - Avoid claiming that a detected object directly proves a broader interpretation.

12. **Add optional features only after the core works.**
    - OCR for visible text.
    - Downloadable analysis summary.
    - Comparison of two images.
    - Additional visual-analysis modules.

13. **Refactor and document.**
    - Remove duplicated code.
    - Keep model loading separate from inference.
    - Add comments where the logic is not self-explanatory.
    - Update the README with setup and run instructions.

14. **Commit a stable version.**  
    Save a Git commit after the end-to-end workflow works.

## Deliverables

- Running Streamlit application.
- Working image upload and validation.
- Working VQA inference.
- Working object detection, if included in the must-have scope.
- Result orchestration and evidence display.
- Requirements file and README.

## Exit criteria

- [ ] The application starts without errors.
- [ ] A valid image can be uploaded and previewed.
- [ ] A question can be submitted.
- [ ] The VQA module returns a result or a clear error.
- [ ] The detector returns and displays detections, if included.
- [ ] The result structure is consistent.
- [ ] Model failures are handled safely.
- [ ] The core workflow works without manual code changes between steps.

**Gate:** Proceed to Phase 7 only when the complete core workflow runs from the user interface.

---

# Phase 7 — Testing and Validation

**Purpose:** Confirm that the application behaves correctly, handles failures, and communicates model limitations honestly.

## Sequential steps

1. **Prepare a small test set.**  
   Collect a varied set of permitted, non-sensitive test images, such as everyday objects, indoor scenes, signs, and simple diagrams. Include images with different lighting, backgrounds, and object counts.

2. **Test image upload.**
   - Valid image.
   - Unsupported file.
   - Corrupted image.
   - Oversized image.
   - No file selected.

3. **Test question input.**
   - Normal question.
   - Empty question.
   - Very long question.
   - Question unrelated to visible image content.

4. **Test the VQA module.**
   - Check whether answers relate to the image and question.
   - Record incorrect, vague, or unsupported answers.
   - Do not treat a fluent answer as proof of correctness.

5. **Test the object detector.**
   - Check whether expected objects are detected.
   - Check whether bounding boxes appear in sensible locations.
   - Record missed objects and false detections.
   - Check whether confidence values are displayed accurately.

6. **Test integration.**
   - Confirm that the UI receives the expected result structure.
   - Confirm that annotated images display correctly.
   - Confirm that a failure in one module does not corrupt another module's output.
   - Confirm that warnings are visible.

7. **Test performance.**
   - Measure approximate time from clicking Analyse to seeing results.
   - Observe memory usage and whether the application remains responsive.
   - Try a smaller model or image size if resource usage is excessive.

8. **Test usability.**
   - Ask someone unfamiliar with the project to complete the upload-and-question workflow.
   - Observe where they hesitate or misunderstand the output.
   - Fix unclear labels, instructions, and error messages.

9. **Record results.**  
   Maintain a test log with test case, expected result, actual result, pass/fail status, and notes.

10. **Fix and retest.**  
    Fix critical issues first. Re-run affected tests after each change.

11. **Perform a final regression test.**  
    Run the full user journey again using several different images.

## Deliverables

- Test image set.
- Test cases and test log.
- Bug list with severity.
- Performance observations.
- Final regression-test result.

## Exit criteria

- [ ] The main workflow passes on multiple test images.
- [ ] Invalid inputs produce understandable errors.
- [ ] Model failures do not crash the entire application.
- [ ] Outputs are displayed in the correct sections.
- [ ] Evidence and confidence are described accurately.
- [ ] No known critical issue blocks the demonstration.
- [ ] The README matches the current implementation.

**Gate:** Proceed to Phase 8 only when critical tests pass and remaining limitations are documented.

---

# Phase 8 — Deployment and Demonstration

**Purpose:** Make the application runnable in the target environment and prepare a reliable demonstration.

## Sequential steps

1. **Choose the deployment target.**  
   For a short prototype, choose the simplest reliable option: run locally on the development laptop. Use a hosted deployment only after checking model size, hardware availability, network requirements, and platform limits.

2. **Prepare the application for deployment.**
   - Confirm the entry-point file.
   - Confirm dependency versions.
   - Remove unused packages and files.
   - Avoid placing credentials or private tokens in source code.
   - Confirm model download and cache behaviour.

3. **Prepare setup instructions.**  
   Document environment creation, package installation, model requirements, and the command needed to start the application.

4. **Run from a clean environment.**  
   Follow the README from the beginning, rather than relying on an already configured development session.

5. **Verify the deployed or demo instance.**
   - Open the application.
   - Upload a test image.
   - Enter a question.
   - Run analysis.
   - Check the answer and evidence panel.
   - Confirm errors are understandable.

6. **Prepare a demonstration sequence.**
   - Introduce the problem.
   - Explain the proposed solution.
   - Show image upload and question input.
   - Run a representative example.
   - Explain how VQA and object detection contribute different outputs.
   - Point out the evidence panel and limitations.
   - Summarise the technical stack and future improvements.

7. **Prepare a fallback demonstration.**
   - Keep test images locally available.
   - Ensure required model files are cached where possible.
   - Keep a known-working version of the code.
   - Prepare screenshots or a short recording in case the live environment fails.

8. **Tag the prototype release.**  
   Mark the stable version in version control and record any known limitations.

9. **Collect feedback.**  
   Record jury or user feedback as issues or future improvements rather than changing the live demonstration at the last minute.

## Deliverables

- Runnable local or hosted application.
- Setup and usage instructions.
- Verified demonstration workflow.
- Backup demonstration material.
- Stable version tag.
- Known-limitations and future-work list.

## Exit criteria

- [ ] The application runs in the chosen target environment.
- [ ] Setup instructions work from a clean environment.
- [ ] The demonstration workflow has been rehearsed.
- [ ] A fallback is available.
- [ ] Known limitations are documented.
- [ ] The stable version is saved.

**Gate:** The prototype is ready to present when all deployment exit criteria are met.

---

# Final Project Completion Checklist

Use this checklist before declaring the prototype complete.

- [ ] Problem and solution are clearly defined.
- [ ] Requirements are documented and prioritised.
- [ ] Architecture and data flow are documented.
- [ ] UI/UX flow is defined and implemented.
- [ ] Image upload and validation work.
- [ ] Pretrained VQA model is integrated.
- [ ] Object detection is integrated, if included in the agreed scope.
- [ ] Answers and visual evidence are displayed separately.
- [ ] Error handling and testing are complete.
- [ ] Application runs in the target environment.
- [ ] README and demonstration plan are ready.
- [ ] Limitations and future improvements are documented.

# Suggested Future Enhancements

These are deliberately outside the first prototype unless the core application is already stable:

1. OCR to extract text from signs, screenshots, and documents.
2. Image comparison to identify visible changes between two images.
3. Downloadable structured analysis reports.
4. Additional specialised visual-analysis models.
5. User-selectable analysis modules.
6. Evaluation datasets and quantitative performance metrics.
7. Improved grounding methods that connect answer claims to specific image regions.

## Important technical limitation

RealityCheck combines outputs from pretrained models; it does not automatically guarantee that the generated answer is correct or that every sentence is supported by a detected object. Object detection, visual question answering, and OCR each have different capabilities and failure modes. The interface should identify which module produced each result, show uncertainty where appropriate, and avoid presenting predictions as verified facts.
"""

output_path = "/mnt/data/RealityCheck_Sequential_Development_Model.md"
pypandoc.convert_text(content, "md", format="md", outputfile=output_path, extra_args=["--standalone"])
print(output_path)
