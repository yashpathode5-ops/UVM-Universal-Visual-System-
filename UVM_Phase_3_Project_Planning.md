# UVM (Universal Visual Machime)

# Phase 3 --- Project Planning

**Project category:** General-purpose Visual Intelligence\
**Project type:** AI-powered web application\
**Phase status:** Planning baseline prepared from Phase 1 (`idea.md`)
and Phase 3 of `development_model_uvm.md`.\
**Dependency:** Phase 2 requirements must be reviewed and its open
technical choices confirmed before implementation begins.

------------------------------------------------------------------------

## Purpose

Plan the implementation order, allocate time, identify dependencies and
risks, define fallbacks, organise tasks, and establish a version-control
checkpoint. The plan protects the smallest useful working path first and
adds object detection and evidence presentation only after the core VQA
workflow works.

## 3.1 Planning assumptions and boundaries

The first version is a local, single-image Streamlit prototype using
pretrained models. It does not require custom model training, user
accounts, persistent cloud image storage, real-time video, or
high-stakes decision support.

Planning assumptions: - Python is the application language. - Streamlit
is the web interface. - PyTorch and Transformers are used for the
selected pretrained VQA model. - Ultralytics YOLO is the proposed object
detector. - Pillow and OpenCV support image handling and annotation. -
Git records stable checkpoints. - The target machine, model checkpoints,
package compatibility, and actual inference speed must be confirmed
rather than assumed.

The four-hour schedule below is the baseline timebox from the
development model. It is a target, not a guarantee. Model downloads,
package conflicts, and hardware limits may require extra time. If that
happens, preserve a working end-to-end VQA path and defer optional
features.

------------------------------------------------------------------------

## 3.2 Step 1 --- Break the project into modules

The modules below are small enough to test independently but fit
together into the UVM user journey.

  ----------------------------------------------------------------------------------
  Module          Responsibility      Receives       Produces       Dependencies
  --------------- ------------------- -------------- -------------- ----------------
  M-01 User       Present the         User actions   User input and Streamlit;
  interface       application, image  and pipeline   rendered       validation and
                  uploader, preview,  result         result         pipeline
                  question field,                                   interfaces
                  Analyse action,                                   
                  processing state,                                 
                  answer, evidence,                                 
                  and warnings.                                     

  M-02 Image      Check presence,     Uploaded file  Validated      Streamlit upload
  upload and      format, size,                      image or clear object;
  validation      dimensions, and                    validation     Pillow/OpenCV
                  decodability of the                error          
                  uploaded image.                                   

  M-03 Image      Convert image       Validated      Model-ready    Pillow/OpenCV;
  preprocessing   colour format and   image          image and      model
                  apply                              retained       requirements
                  model-required                     display image  
                  resizing without                                  
                  losing the original                               
                  display image.                                    

  M-04 Visual     Load and call the   Model-ready    Answer or      PyTorch;
  question        selected pretrained image and      explicit       Transformers;
  answering       VQA checkpoint.     question       module failure selected
                                                                    checkpoint

  M-05 Object     Load and call the   Model-ready    Actual         Ultralytics
  detection       selected            image          detections,    YOLO; image
                  lightweight                        boxes, scores, utilities
                  pretrained YOLO                    and annotated  
                  checkpoint.                        image when     
                                                     successful     

  M-06 Result     Coordinate modules, Validated      Common result  VQA and
  orchestration   keep module states  input and      object with    detection
                  separate, and       module results status and     interfaces
                  combine successful                 warnings       
                  outputs without                                   
                  fabricating missing                               
                  data.                                             

  M-07 Evidence   Render the answer   Common result  Structured     Streamlit;
  and result      separately from     object         results shown  result schema
  display         detector output,                   to the user    
                  annotated image,                                  
                  scores, and                                       
                  limitations.                                      

  M-08 Error      Handle invalid      Test cases and Readable       All relevant
  handling and    input,              failure states messages, test modules
  testing         loading/inference                  log, fixes     
                  failures, partial                                 
                  module failure,                                   
                  stale results, and                                
                  regression checks.                                
  ----------------------------------------------------------------------------------

### Suggested project structure

``` text
uvm/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── models/
│   ├── vqa.py
│   └── detector.py
├── core/
│   ├── validation.py
│   ├── image_utils.py
│   └── pipeline.py
├── tests/
│   ├── test_validation.py
│   └── test_result_schema.py
└── docs/
    ├── idea.md
    ├── phase_2_requirements.md
    ├── phase_3_project_planning.md
    └── project_log.md
```

This is a proposed initial layout. Keep it lean: do not add modules or
dependencies that do not support a requirement in the first version.

### Module design rules

-   Keep model-specific code separate from Streamlit UI code.
-   Keep model loading separate from individual inference calls.
-   Return a predictable result structure from the pipeline.
-   Keep the original image available for preview and display.
-   Treat VQA and detection as complementary outputs, not as mutual
    proof.
-   Record each module as Not Started, In Progress, Blocked, or Complete
    on the task board.

------------------------------------------------------------------------

## 3.3 Step 2 --- Identify dependencies

### Dependency relationships

  -----------------------------------------------------------------------
  Work item               Depends on              Why
  ----------------------- ----------------------- -----------------------
  Input validation        Input specification     The code needs defined
                          from Phase 2            formats and limits.

  Basic UI                Agreed user journey and The interface must
                          input specification     collect the correct
                                                  inputs.

  Image preprocessing     Validation and model    Only valid images
                          input requirements      should reach the
                                                  models, and
                                                  preprocessing must
                                                  match each checkpoint.

  VQA integration         Environment, exact      The selected model must
                          checkpoint,             load and accept the
                          preprocessing, and      expected inputs.
                          question format         

  Answer display          A stable VQA return     The UI must know how to
                          format                  display a successful
                                                  result or failure.

  Object detection        Environment, exact YOLO The detector must load
                          checkpoint, and image   and return usable boxes
                          preprocessing           and scores.

  Annotated image         Detector output and     Boxes must be drawn
                          image annotation        from actual
                          utility                 coordinates.

  Result orchestration    Agreed result schema    Successful and failed
                          and module interfaces   outputs need a
                                                  consistent
                                                  representation.

  Evidence panel          Orchestration and real  The display must
                          module outputs          distinguish answer,
                                                  detections, and
                                                  warnings.

  End-to-end testing      Working UI, validation, Integration tests
                          model integrations, and require a functioning
                          result schema           path through the
                                                  application.

  Clean run/demo          Stable code, dependency The demo must be
                          record, model           reproducible outside
                          availability, README    the current development
                                                  session.
  -----------------------------------------------------------------------

### Critical dependency chain

``` text
Phase 2 requirements
        |
        v
Environment + checkpoint compatibility
        |
        v
Image upload and validation
        |
        v
Image preview + question input
        |
        v
VQA inference
        |
        v
Answer displayed in UI
        |
        v
Object detection integration
        |
        v
Result orchestration + evidence panel
        |
        v
End-to-end tests + fixes
        |
        v
Rehearsed local demonstration
```

### Dependency management rules

1.  Confirm the Python version and package compatibility before
    implementing the model integrations.
2.  Test each pretrained model in a small standalone script before
    wiring it into Streamlit.
3.  Establish the result schema before the final evidence UI is
    connected.
4.  Do not start optional OCR work while the core VQA path is broken.
5.  If one module is blocked, continue independent work where sensible,
    but do not mark dependent work Complete.
6.  Keep the application runnable at each stable checkpoint.

------------------------------------------------------------------------

## 3.4 Step 3 --- Choose the implementation order

Build a thin end-to-end path first, then extend it.

### Stage A --- Environment and project skeleton

1.  Confirm Python availability and whether CPU or CUDA will be used.
2.  Create and activate a virtual environment.
3.  Install the minimum interface and image-processing packages.
4.  Create the project structure, dependency file, README, and
    `.gitignore`.
5.  Initialise Git and commit the initial structure.
6.  Confirm that a minimal Streamlit page launches.

**Exit check:** The environment and minimal application start without
errors.

### Stage B --- Upload, validation, and preview

1.  Add the single-image uploader.
2.  Implement file presence, format, size, dimension, and decode checks.
3.  Display the valid image preview.
4.  Add the question field and Analyse action.
5.  Add readable validation messages for missing or invalid inputs.

**Exit check:** A valid image can be uploaded and previewed; invalid
inputs are handled without a crash.

### Stage C --- VQA integration (protect this path first)

1.  Select and record the exact compatible BLIP VQA checkpoint.
2.  Test checkpoint loading and inference independently.
3.  Confirm the expected image and question input format.
4.  Create a separate VQA inference function.
5.  Connect the function to the Analyse action.
6.  Add a processing indicator.
7.  Display the answer or a clear model error.
8.  Test more than one ordinary image/question pair.

**Exit check:** The UI supports upload → question → VQA inference →
answer or clear error without manual code edits between steps.

### Stage D --- Object detection

1.  Select and record the exact lightweight pretrained YOLO checkpoint.
2.  Test detection independently.
3.  Normalise detector outputs into labels, scores, and box coordinates.
4.  Generate an annotated image using actual detector boxes.
5.  Connect detection to the application.
6.  Display detections and detector confidence scores separately from
    the VQA answer.
7.  Show a clear status if detection is unavailable.

**Exit check:** Detection outputs and the annotated image display
correctly, or a clear detector failure state is shown.

### Stage E --- Orchestration and evidence presentation

1.  Implement the common result schema from Phase 2.
2.  Track VQA and detection module statuses independently.
3.  Combine successful outputs without fabricating missing results.
4.  Display answer, annotated image, detection list, and warnings in
    distinct sections.
5.  Explain that detector confidence applies to detections, not to the
    VQA answer.
6.  Verify that changing the image or question does not show stale
    results.

**Exit check:** The result display is consistent, transparent about
output sources, and robust to a partial module failure.

### Stage F --- Testing, fixes, and demo preparation

1.  Run the acceptance tests from Phase 2.
2.  Fix critical issues first.
3.  Retest each affected area after a change.
4.  Run a final regression test using several images.
5.  Record performance observations and known limitations.
6.  Verify the README in a clean environment.
7.  Rehearse the local demonstration and prepare backup
    images/screenshots.

**Exit check:** No known critical issue blocks the planned
demonstration, and the remaining limitations are documented.

### Optional feature rule

OCR, downloadable reports, image comparison, and richer history are
deferred until Stages A--F are stable. They are not allowed to displace
the core workflow within the initial timebox.

------------------------------------------------------------------------

## 3.5 Step 4 --- Four-hour target schedule

This schedule follows the allocation in `development_model_uvm.md`.
Actual timing may vary.

  -------------------------------------------------------------------------------
  Elapsed time                  Duration Work               Target deliverable
  ---------------- --------------------- ------------------ ---------------------
  00:00--00:20                    20 min Confirm scope,     Environment notes and
                                         environment,       runnable skeleton or
                                         hardware/device,   a recorded blocker.
                                         exact checkpoints  
                                         where possible,    
                                         and project        
                                         skeleton.          

  00:20--00:50                    30 min Build upload,      Working input
                                         validation,        interface.
                                         preview, question  
                                         input, and Analyse 
                                         control.           

  00:50--01:40                    50 min Integrate and test Core upload →
                                         VQA independently, question → answer
                                         then connect it to path.
                                         the UI.            

  01:40--02:25                    45 min Integrate and test Detector outputs and
                                         object detection.  annotated image, or a
                                                            clearly documented
                                                            blocker.

  02:25--03:05                    40 min Connect outputs,   Structured answer and
                                         implement common   evidence panel.
                                         result schema, and 
                                         build evidence     
                                         display.           

  03:05--03:40                    35 min End-to-end         Test log and resolved
                                         acceptance tests,  critical issues.
                                         fixes, and         
                                         retests.           

  03:40--04:00                    20 min Prepare and run    Demonstration-ready
                                         the local          build and backup.
                                         demonstration;     
                                         verify             
                                         instructions and   
                                         fallback           
                                         materials.         
  -------------------------------------------------------------------------------

**Total: 240 minutes.**

### Timebox adjustment rule

If VQA integration takes longer than planned, do not sacrifice the
working core path to add extras. Reduce or defer optional features
first. If detection cannot be made reliable within the available time,
record the blocker honestly and keep the application capable of
reporting that detection is unavailable; do not simulate detector
output.

------------------------------------------------------------------------

## 3.6 Step 5 --- Identify technical risks

Risk ratings are planning estimates and should be updated as real
evidence becomes available.

  ------------------------------------------------------------------------------------------
  ID             Risk             Likely impact   Early warning sign   Mitigation
  -------------- ---------------- --------------- -------------------- ---------------------
  R-01           Model downloads  Integration     Checkpoint download  Download early when
                 take too long or delay           is slow,             possible; record
                 fail                             interrupted, or      checkpoint; keep a
                                                  unavailable          small set of local
                                                                       test images; document
                                                                       network requirements.

  R-02           Package versions Environment     Import errors,       Select compatible
                 conflict         does not run    dependency resolver  versions together,
                                  reliably        conflicts, or        test the environment
                                                  incompatible APIs    early, and pin
                                                                       working versions in
                                                                       `requirements.txt`.

  R-03           GPU/CUDA is      Slow or failed  Device check fails   Check device
                 unavailable or   inference       or CUDA errors       availability rather
                 incorrectly                      appear               than assuming it; use
                 configured                                            CPU if feasible or
                                                                       choose a smaller
                                                                       compatible model.

  R-04           Memory usage is  Crashes or      Out-of-memory errors Prefer a lightweight
                 too high         unusable        or system becomes    checkpoint, reduce
                                  latency         unresponsive         model input size
                                                                       where supported, and
                                                                       fall back to CPU if
                                                                       practical.

  R-05           VQA checkpoint   Inference       Processor/model      Read checkpoint usage
                 input format     errors or poor  errors or unexpected requirements, test
                 differs from     answers         return values        standalone inference,
                 assumptions                                           and keep
                                                                       model-specific
                                                                       preprocessing in its
                                                                       own module.

  R-06           Predictions are  User may        Answers do not match Test varied images,
                 incorrect or     misunderstand   the image or         record failure cases,
                 vague            image content   detections miss      label outputs as
                                                  expected objects     predictions, and
                                                                       communicate
                                                                       limitations.

  R-07           Detection output False           Scores are labelled  Keep detector and VQA
                 is               impression of   as answer confidence outputs separate;
                 misrepresented   evidence        or boxes are not     test box coordinates
                                                  tied to actual       and confidence
                                                  detections           formatting.

  R-08           One module       Loss of         A detector error     Track module statuses
                 failure breaks   otherwise valid prevents an          separately and
                 the whole        results         otherwise successful implement
                 application                      VQA answer from      partial-result
                                                  displaying           handling.

  R-09           Inference is too Poor            Long wait with no    Add a processing
                 slow for a demo  demonstration   feedback             indicator, cache
                                  experience                           loaded models, record
                                                                       actual timings, and
                                                                       use a smaller
                                                                       checkpoint if needed.

  R-10           Invalid or       Crashes or      Decode exceptions or Validate before
                 oversized images resource        excessive memory use inference, set
                 cause errors     exhaustion                           configurable limits,
                                                                       and handle image
                                                                       decoding errors.

  R-11           UI displays      Misleading      Previous answer      Tie results to the
                 stale results    output          remains attached to  current request and
                 after new input                  a new image/question clear or update prior
                                                                       results when inputs
                                                                       change.

  R-12           Scope expands    Core path       OCR/report/history   Enforce priority
                 into optional    remains         work begins before   categories and defer
                 features         unfinished      VQA and detection    optional work until
                                                  are stable           core acceptance
                                                                       checks pass.

  R-13           Network is       Models or       Checkpoint download  Cache required
                 unavailable      dependencies    fails on demo day    checkpoints where
                 during the demo  cannot be                            permitted, test the
                                  retrieved                            demo offline where
                                                                       practical, and
                                                                       prepare screenshots
                                                                       or a recording as
                                                                       fallback.

  R-14           Setup            Application     Clean environment    Verify README
                 instructions are cannot be       fails to launch      instructions from a
                 incomplete       reproduced                           clean environment
                                                                       before calling the
                                                                       prototype ready.
  ------------------------------------------------------------------------------------------

------------------------------------------------------------------------

## 3.7 Step 6 --- Define fallback options

  -----------------------------------------------------------------------
  Situation               Fallback action         What must not happen
  ----------------------- ----------------------- -----------------------
  Model exceeds memory or Use a smaller           Do not claim
  is too slow             compatible checkpoint   performance that has
                          or reduce input size    not been measured.
                          where supported; record 
                          the change.             

  CUDA/GPU setup fails    Try CPU inference if    Do not assume CUDA is
                          feasible; otherwise     available.
                          record the model/device 
                          blocker and choose a    
                          compatible smaller      
                          option.                 

  VQA integration is      Keep the UI and         Do not fabricate a
  delayed                 validation working;     sample answer and
                          test the VQA module     present it as live
                          independently and       inference.
                          protect the VQA core    
                          path before adding      
                          optional features.      

  Detector integration    Keep the VQA path       Do not display invented
  fails                   working and show        boxes, labels, or
                          detection as            confidence scores.
                          unavailable with a      
                          clear explanation.      
                          Revisit detection after 
                          the core path is        
                          stable.                 

  OCR cannot be installed Defer OCR to future     Do not make OCR a
  or tested               work.                   release blocker.

  Model download/network  Use a checkpoint        Do not imply that a
  access fails            already available       model is locally
                          locally if compatible;  available if it is not.
                          otherwise document the  
                          requirement and use a   
                          prepared backup demo.   

  One module fails during Display successful      Do not silently replace
  a request               module output and a     missing results with
                          separate failure        made-up content.
                          warning for the failed  
                          module.                 

  Live demo fails         Use previously captured Do not present a
                          screenshots or a short  screenshot as a live
                          recording, while        inference run.
                          clearly identifying     
                          them as backup          
                          demonstration material. 

  Core features take      Defer optional features Do not skip critical
  longer than four hours  and extend the schedule testing just to claim
                          if possible; retain the completion.
                          last working            
                          checkpoint.             
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 3.8 Step 7 --- Create a project folder and task board

### Project folder

Use `uvm/` as the project root. Keep code, tests, requirements,
documentation, and the project log together. Store model weights only
where appropriate for their size and licence; do not commit large
weights or private data to Git by default.

``` text
uvm/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── models/
│   ├── vqa.py
│   └── detector.py
├── core/
│   ├── validation.py
│   ├── image_utils.py
│   └── pipeline.py
├── tests/
│   ├── test_validation.py
│   └── test_result_schema.py
└── docs/
    ├── idea.md
    ├── phase_2_requirements.md
    ├── phase_3_project_planning.md
    └── project_log.md
```

### Task board

Use the statuses **Not Started**, **In Progress**, **Blocked**, and
**Complete**. The initial status for implementation tasks is Not Started
unless the work has actually been completed and verified.

  -------------------------------------------------------------------------------------
  Task ID     Task            Depends on      Priority      Initial     Definition of
                                                            status      done
  ----------- --------------- --------------- ------------- ----------- ---------------
  T-01        Confirm         Phase 2 model   Must          Not Started Environment
              Python/device   shortlist                                 details
              and compatible                                            recorded; core
              dependency                                                packages import
              versions                                                  successfully.

  T-02        Create project  T-01            Must          Not Started Project
              folder, files,                                            structure
              README, and                                               exists and
              `.gitignore`                                              basic run
                                                                        instructions
                                                                        are started.

  T-03        Initialise Git  T-02            Must          Not Started Initial
              and create                                                checkpoint is
              initial commit                                            committed.

  T-04        Build minimal   T-02            Must          Not Started Application
              Streamlit page                                            launches
                                                                        locally.

  T-05        Implement image Phase 2 input   Must          Not Started Valid and
              validation      specification                             invalid upload
                                                                        cases behave as
                                                                        specified.

  T-06        Add image       T-04, T-05      Must          Not Started Image and
              preview and                                               question can be
              question field                                            entered through
                                                                        the UI.

  T-07        Confirm and     T-01            Must          Not Started Exact
              smoke-test VQA                                            checkpoint
              checkpoint                                                recorded and
                                                                        standalone
                                                                        inference
                                                                        returns an
                                                                        answer or a
                                                                        clearly
                                                                        recorded
                                                                        blocker.

  T-08        Connect VQA to  T-06, T-07      Must          Not Started Upload →
              the UI                                                    question →
                                                                        answer/error
                                                                        works end to
                                                                        end.

  T-09        Add processing  T-08            Must          Not Started User sees
              feedback and                                              progress and
              VQA error                                                 readable
              handling                                                  errors.

  T-10        Confirm and     T-01            Should        Not Started Exact
              smoke-test YOLO                                           checkpoint
              checkpoint                                                recorded and
                                                                        detector
                                                                        outputs are
                                                                        inspected.

  T-11        Build detection T-10, T-05      Should        Not Started Real boxes,
              and annotation                                            labels, scores,
              module                                                    and annotated
                                                                        image are
                                                                        produced where
                                                                        available.

  T-12        Implement       T-08; T-11 when Must for      Not Started Module statuses
              common result   available       stable                    and successful
              schema and                      integration               outputs are
              orchestration                                             represented
                                                                        consistently.

  T-13        Build           T-12            Should        Not Started Answer,
              structured                                                detector
              evidence panel                                            evidence, and
                                                                        warnings appear
                                                                        separately.

  T-14        Add tests and   T-05, T-08,     Must          Not Started Results are
              run acceptance  T-12; T-13 for                            recorded in the
              checks          evidence tests                            test log;
                                                                        critical
                                                                        failures are
                                                                        fixed and
                                                                        retested.

  T-15        Update README   Ongoing; final  Must          Not Started Setup, run
              and project log review after                              steps,
                              T-14                                      checkpoints,
                                                                        limitations,
                                                                        and known
                                                                        issues match
                                                                        the actual
                                                                        build.

  T-16        Prepare and     T-14, T-15      Must          Not Started Local demo is
              rehearse                                                  rehearsed; test
              demonstration                                             images and
              and fallback                                              backup material
                                                                        are available.

  T-17        Consider OCR or Core workflow   Could         Not Started Only begin if
              other optional  stable                                    core acceptance
              features                                                  checks pass and
                                                                        time remains.
  -------------------------------------------------------------------------------------

### Project log template

Record decisions and changes as they happen.

``` text
Date/time:
Phase:
Decision or change:
Reason:
Files/modules affected:
Tests run:
Test result:
Known issue or limitation:
Next action:
```

The log should record exact model checkpoint identifiers, package
versions, device choice, input-limit changes, bugs, test results, and
scope changes. Do not record a task as Complete just because code was
written; use the definition of done and test evidence.

------------------------------------------------------------------------

## 3.9 Step 8 --- Set a version-control checkpoint

### Initial setup

1.  Initialise Git in the project root.
2.  Add a `.gitignore` that excludes the virtual environment, Python
    cache files, secrets, temporary uploads, and large model weights
    unless there is a specific reason to version them.
3.  Add the initial source structure, dependency file, README, Phase 2
    requirements, and Phase 3 plan.
4.  Make an initial commit before major model integration.
5.  Commit again after each stable milestone.

### Suggested checkpoints

  ---------------------------------------------------------------------------------------
  Checkpoint              Suggested commit label                  Required condition
  ----------------------- --------------------------------------- -----------------------
  CP-00                   `chore: initialise UVM project`         Project structure,
                                                                  initial docs, and
                                                                  ignore rules exist.

  CP-01                   `feat: add validated image upload UI`   Upload, validation,
                                                                  preview, and question
                                                                  input work.

  CP-02                   `feat: integrate VQA core flow`         VQA runs from the UI
                                                                  and returns an answer
                                                                  or clear error.

  CP-03                   `feat: add object detection evidence`   Detector outputs and
                                                                  annotated image work,
                                                                  if detector integration
                                                                  is included.

  CP-04                   `feat: combine analysis results`        Common result structure
                                                                  and evidence panel
                                                                  handle successful and
                                                                  partial results.

  CP-05                   `test: stabilise prototype workflow`    Critical acceptance
                                                                  tests pass and the
                                                                  README is updated.

  CP-06                   `release: UVM prototype demo`           Demo has been rehearsed
                                                                  and known limitations
                                                                  are documented.
  ---------------------------------------------------------------------------------------

Commit labels are suggestions. Use messages that accurately describe the
actual change. Never tag a release or claim a checkpoint is stable until
the corresponding condition has been verified.

### Checkpoint policy

-   Keep the last working version available before risky model changes.
-   Make commits after cohesive, tested milestones rather than only at
    the end.
-   Do not commit credentials, private user images, or unnecessary model
    weights.
-   If a change breaks the core workflow, return to the last stable
    checkpoint or fix the regression before continuing.
-   Record package and checkpoint changes in the project log.

------------------------------------------------------------------------

## 3.10 Phase 3 deliverables

  -----------------------------------------------------------------------
  Deliverable required by the         Prepared output
  development model                   
  ----------------------------------- -----------------------------------
  Module breakdown                    Eight modules with
                                      responsibilities, inputs, outputs,
                                      and dependencies.

  Dependency/order plan               Dependency table, critical chain,
                                      and staged implementation order.

  Timeboxed schedule                  Four-hour baseline with
                                      deliverables for each time block.

  Risk and fallback list              Fourteen identified risks with
                                      mitigations and fallback actions.

  Task board                          Task IDs, dependencies, priorities,
                                      initial statuses, and definitions
                                      of done.

  Project repository                  Proposed repository structure and
                                      initial Git checkpoint procedure.
                                      The repository itself still needs
                                      to be created in the development
                                      environment.
  -----------------------------------------------------------------------

------------------------------------------------------------------------

## 3.11 Phase 3 exit criteria

  -----------------------------------------------------------------------
  Exit criterion from the development Status in this plan
  model                               
  ----------------------------------- -----------------------------------
  Modules and dependencies are        Defined in Sections 3.2 and 3.3.
  identified.                         

  The core end-to-end path is         Explicitly prioritised in Stages B
  scheduled first.                    and C.

  Risks have practical fallback       Defined in Sections 3.6 and 3.7.
  options.                            

  Tasks have a clear implementation   Defined in Sections 3.4 and 3.8.
  order.                              

  A project repository and initial    Repository structure and Git
  checkpoint exist.                   procedure are specified; actual
                                      repository creation and initial
                                      commit remain to be performed.
  -----------------------------------------------------------------------

### Gate decision

**Phase 3 document status: PLAN PREPARED; EXECUTION NOT YET VERIFIED.**

The planning deliverables are defined. Before passing the gate in
practice, create the repository, establish the working environment, make
the initial Git commit, confirm model/device compatibility, and ensure
the task board reflects actual progress. A written plan is not evidence
that the environment or repository already exists.

------------------------------------------------------------------------

## 3.12 Planning decisions and unresolved items

Confirm and record these items before or during the first implementation
session:

1.  Exact BLIP VQA checkpoint and its compatibility with the selected
    Transformers/PyTorch versions.
2.  Exact lightweight YOLO checkpoint and its compatibility with
    Ultralytics.
3.  Python version, package versions, and CPU/CUDA device choice.
4.  Whether the initial upload limits (10 MB, 4096 × 4096 pixels,
    500-character question) fit the selected models and target hardware.
5.  Whether detection can be completed within the initial timebox; if
    not, retain a working VQA path and document the detector blocker.
6.  Confirm that OCR and other optional features remain deferred until
    the core workflow is stable.

These are technical implementation decisions. They do not change UVM's
Phase 1 concept, target users, value proposition, or first-version
boundaries.
