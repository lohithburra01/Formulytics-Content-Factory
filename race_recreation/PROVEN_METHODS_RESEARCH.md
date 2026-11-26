# Proven methods for getting vehicle positions from video (2026-11-26)

Scope: only existing, published or documented tools and workflows that turn video into
positions on a ground plane, map or track. Nothing here is a new design. Every claim has a
source. **UNVERIFIED** marks anything a source did not confirm.
This file does not repeat `RESEARCH.md` or `VIDEO_EXTRACTION_RESEARCH.md`. In particular,
DRM capture settings, onboard camera geometry, VROOM and creator methods are in
`VIDEO_EXTRACTION_RESEARCH.md` §1.2, §2, §3.3 and §7.

Use case: F1 TV Premium onboards, world feed and helicopter shots. The goal is each car's
along-track and across-track position in an incident window. It has to run on one laptop in
about an hour, and semi-manual work is fine.

---

## TL;DR: the most proven options for this use case, ranked

| # | Method (existing tools) | Evidence it works | Laptop / 1 h? | Fit to F1 video |
|---|---|---|---|---|
| 1 | **Click-based plane homography.** Click 4 or more known track features (kerb ends, line corners, marshal-post boards) in a frame, map them to the track map, then click or track each car's contact point. Tools: **Kinovea** perspective grid with coordinate export, or the OpenCV `findHomography` / `getPerspectiveTransform` path in **Roboflow `sports` / `supervision` ViewTransformer** | Kinovea grid calibration validated against AutoCAD on 4 camera perspectives ([PLoS ONE 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6550386/)). Kinovea linear position and velocity within 9 % from 30 Hz video ([PMC8544843](https://pmc.ncbi.nlm.nih.gov/articles/PMC8544843)). A documented homography speed workflow with ByteTrack ([Roboflow blog](https://roboflow.com/blog/estimate-speed-computer-vision)). DataFromSky's error model is about 0.5 m maximum on HD or 4K footage, and 4K gives half the HD error ([DataFromSky 2016](https://datafromsky.com/?p=2775)) | Yes. CPU only, minutes per clip | Works only on a locally flat patch with 4 or more identifiable features. A panning camera needs per-frame re-clicking or camera-motion compensation (option 5) |
| 2 | **Aerial (helicopter) frame to orthophoto registration**, as in the Geo-trax / Stabilo pipeline: register each frame to a georeferenced orthophoto or satellite image, then project detections | RTK-GNSS probe-vehicle validation over 9 intersections: mean position deviation 0.24 to 0.65 m at most sites (1.1 to 1.9 m at the worst two), speed within about ±1 km/h ([arXiv 2411.02136, Table 6](https://arxiv.org/html/2411.02136v3)). Same idea for fixed cameras: camera-to-satellite homography with MAGSAC++ ([arXiv 2601.17558](https://arxiv.org/abs/2601.17558)) | The automated pipeline was timed on an RTX 3090, about 42 s per orthophoto registration ([same paper](https://arxiv.org/html/2411.02136v3)). The manual equivalent (click points against a satellite image) is cheap | Proven for a near-static drone at 145 m. A moving, zooming TV helicopter is **UNVERIFIED**. A satellite image of the circuit stands in for the orthophoto |
| 3 | **fSpy / Blender camera match** for single key frames: solve the camera from vanishing lines, import it into Blender, and place cars on the track model by eye | Long-standing official tool and Blender importer ([fSpy](https://github.com/stuffmatic/fSpy), [fSpy-Blender](https://github.com/stuffmatic/fSpy-Blender)), the successor to BLAM ([blenderartists](https://blenderartists.org/t/retiring-blam-and-announcing-fspy-a-stand-alone-camera-matching-app)) | Yes, interactive | Good for a few "freeze frames" of an incident. No published metric accuracy (**UNVERIFIED**). Needs straight parallel lines in view |
| 4 | **Blender Movie Clip camera solve** for moving shots: track features, solve the camera, then read car positions on the 3D track | Documented reprojection-error guide: under 0.3 px is accurate, 0.3 to 3 px is usable ([Blender 2.79 manual](https://docs.blender.org/manual/ru/2.79/editors/movie_clip_editor/tracking/clip/editing/solve.html)) | Yes, CPU | Flat-only scenes are ill-posed and need 8 or more correspondences ([Blender T67089](https://developer.blender.org/T67089)). Large car motion and zoom are **UNVERIFIED** |
| 5 | **Kinovea camera-motion estimation + tracked coordinate system** for panning world-feed shots | Since 2024.1 Kinovea estimates camera rotation and zoom and renders trajectories stabilized ([2024.1 notes](https://www.kinovea.org/download/releases/2024.1.html)). The coordinate system and calibration objects can be tracked ([Kinovea docs](https://kinovea.readthedocs.io/en/latest/tracking/tracking.html)). 2025.1 adds auto-masks for static logos and graphics ([2025.1 notes](https://www.kinovea.org/download/releases/2025.1.html)) | Yes, Windows, free | No published accuracy for the camera-motion mode (**UNVERIFIED**). An older developer post says a grid coordinate system did not follow tracking ([forum](https://www.kinovea.org/en/forum/viewtopic.php?id=851)); newer docs say it can be tracked. Test this on your version |

Not ranked as primary:

- Automated sports field registration (PnLCalib, TVCalib, the SoccerNet pipelines) has the best published accuracy, about 0.2 to 0.6 m projection error. It needs a GPU-trained keypoint model for each field type, and no motorsport adaptation was found.
- Onboard lane detection and monocular SLAM have no published accuracy on race tracks.

---

## A. Manual and semi-manual measurement tools with plane calibration

### A1. Kinovea
- **What it does:** video player and analyser for sport and biomechanics. It provides calibrated 2D measurement, trajectory tracking of points and drawings, and kinematics ([features](https://www.kinovea.org/features.html), [tracking docs](https://kinovea.readthedocs.io/en/latest/tracking/tracking.html)).
- **Calibration:**
  - A flat axis-aligned calibration, or a **perspective grid** (4 corners on a known rectangle on the plane) ([features](https://www.kinovea.org/features.html)).
  - **Lens-distortion calibration** mode (2024.1). A calibration validation dialog checks the result against known reference points and shows the 3D camera position ([2024.1](https://www.kinovea.org/download/releases/2024.1.html)).
  - The grid has offset and axis-flip options, and shows the mean pixel size in world units (same source).
  - A forum answer advises a camera axis at about 30° or more to the plane ([forum pid 3441](https://www.kinovea.org/en/forum/viewtopic.php?pid=3441)).
- **Tracking:**
  - Several automatic tracking algorithms, with manual placement per frame ([docs](https://kinovea.readthedocs.io/en/latest/tracking/tracking.html)).
  - The coordinate system and calibration objects can be tracked (same docs).
  - 2D stabilization from a track, and a camera-motion mode for rotation and zoom ([2025.1](https://www.kinovea.org/download/releases/2025.1.html), [2024.1](https://www.kinovea.org/download/releases/2024.1.html)).
- **Output:** trajectories and kinematics to the clipboard or CSV. A smoothing pass is applied on export ([forum](https://www.kinovea.org/en/forum/viewtopic.php?id=768), as summarised by search, **UNVERIFIED** in the current version). JSON export includes comments ([2024.1](https://www.kinovea.org/download/releases/2024.1.html)).
- **Accuracy:**
  - Valid and reliable for coordinates, angles and distances in 4 perspectives against AutoCAD, using the perspective grid ([PLoS ONE 2019](https://pmc.ncbi.nlm.nih.gov/articles/PMC6550386/)).
  - Linear positions and velocities within 9 % at 30 Hz ([PMC8544843](https://pmc.ncbi.nlm.nih.gov/articles/PMC8544843)).
  - There is a user report of coordinate drift with a distorted camera ([forum pid 6619](https://www.kinovea.org/en/forum/viewtopic.php?pid=6619)).
- **Undo and edit:** manual point editing is per frame. Undo specifics are **UNVERIFIED** (not in the docs page read).
- **Compute and licence:** Windows desktop (.NET); GPL-2.0, free ([GitHub](https://github.com/Kinovea/Kinovea)).

### A2. Open Source Physics Tracker
- **What it does:** free video analysis and modelling tool ([help PDF](https://opensourcephysics.github.io/tracker-website/download/tracker_help.pdf)).
- **Calibration:**
  - A calibration stick or a calibration point pair sets the origin, angle and scale in world units. The help notes that the coordinate system can vary frame to frame for panning or zooming cameras (same PDF).
  - A **perspective filter** maps a distorted plane in the input to a straight-on rectangle. Its corners can be dragged or **autotracked** ([video filters](https://opensourcephysics.github.io/tracker-website/help/video_filters.html)).
- **Output:** tables of x, y and t in world units (help PDF).
- **Accuracy:** no published validation found for the perspective filter. A user question about its output scaling has no visible answer ([compadre](https://www.compadre.org/OSP/bulletinboard/TDetails.cfm?TID=5088)). **UNVERIFIED.**
- **Compute and licence:** Java, cross-platform, free (licence **UNVERIFIED** in the sources read).

### A3. DLTdv8 (with DLTcal8 and easyWand)
- **What it does:** 2D or 3D digitising of points in one or more videos. It has auto and markerless tracking, deep-learning tracking, epipolar-line feedback, sync offsets and mixed frame rates ([UNC DLTdv](https://biomech.web.unc.edu/dltdv/), [manual](https://biomech.web.unc.edu/dltdv8_manual/)).
- **Calibration:** DLT coefficients from DLTcal8 (known 3D points) or easyWand (wand calibration) ([manual](https://biomech.web.unc.edu/dltdv8_manual/), [easyWand6](https://biomech.web.unc.edu/easywand6-manual/)).
- **Output:** 2D or 3D point CSVs (manual).
- **Fit:** built for static calibrated cameras. TV cameras pan and zoom, so a DLT calibration holds only for a fixed framing.
- **Compute and licence:** MATLAB R2019b or newer, or a compiled free app for Windows, Mac or Linux ([UNC](https://biomech.web.unc.edu/dltdv/)).

### A4. CVAT
- **What it does:** video annotation with track mode. It interpolates boxes between keyframes and has SAM 2-assisted tracking ([CVAT SAM 2 blog](https://www.cvat.ai/resources/blog/video-annotation-sam-2)).
- **Output:** **pixel** tracks only, for example MOT `gt.txt` with frame, track id, x, y, w, h ([CVAT MOT format](https://docs.cvat.ai/docs/dataset_management/formats/format-mot/)). There is no ground-plane calibration, so it needs an external homography (TL;DR option 1).
- **Licence:** open source, self-hostable (licence name **UNVERIFIED** here).

### A5. Label Studio
- **What it does:** video object tracking with keyframes. Positions are linearly interpolated between keyframes, and the export can interpolate key frames ([template docs](https://labelstud.io/templates/video_object_detector)). Video tracking arrived in 1.6 ([release](https://labelstud.io/blog/label-studio-1-6-video-object-tracking-and-new-annotation-ui)).
- **Output:** JSON pixel boxes per frame. There is no world calibration.

### A6. Single-frame camera matching (fSpy) and Blender tracking
- **fSpy:** stand-alone camera match from 2 or 3 vanishing points. The official Blender importer creates the matched camera and background ([fSpy](https://github.com/stuffmatic/fSpy), [importer](https://github.com/stuffmatic/fSpy-Blender)). Users note a wrong principal point is the usual error ([blenderartists](https://blenderartists.org/t/complete-fspy-tutorial-all-options-explained/1394133)). No metric accuracy is published (**UNVERIFIED**).
- **Blender Movie Clip Editor:**
  - Feature tracking, camera solve and plane tracks. The reprojection-error guide is under 0.3 px accurate and 0.3 to 3 px usable ([manual 2.79](https://docs.blender.org/manual/ru/2.79/editors/movie_clip_editor/tracking/clip/editing/solve.html)).
  - Clean Tracks and Refine add-ons ([refine](https://www.blender.org/manual/en/addons/video_tools/refine_tracking.html)).
  - A purely flat scene is ill-posed ([T67089](https://developer.blender.org/T67089)).

---

## B. Sports broadcast calibration and field registration to a map

### B1. Roboflow `sports` (MIT)
- **What it does:**
  - YOLOv8 pitch keypoints (32 points), then `cv2.findHomography`. The `ViewTransformer` class maps image points to pitch coordinates (`sports/common/view.py`, read from the repo).
  - Modes include PLAYER_TRACKING (ByteTrack) and **RADAR** (top-down positions) (`examples/soccer/README.md`).
  - The README lists "add smoothing to eliminate flickering in RADAR mode" as a to-do, which is evidence of jitter ([repo](https://github.com/roboflow/sports)).
  - Keypoint training tutorial: [Roboflow blog](https://blog.roboflow.com/camera-calibration-sports-computer-vision/).
- **Accuracy:** no published metric numbers (**UNVERIFIED**).
- **Compute:** GPU recommended for YOLO. The `--device mps/cpu` flag exists; CPU speed is **UNVERIFIED**.
- **Motorsport adaptation:** none found. It would need a keypoint dataset of circuit features for each track.

### B2. TVCalib (WACV 2023) and PnLCalib (CVIU 2026)
- **TVCalib:** camera calibration (pose and focal length, optional distortion) from segmented field lines against a 3D field model ([paper](https://arxiv.org/abs/2207.11709), [code](https://github.com/MM4SPA/tvcalib)).
- **PnLCalib:** keypoint and line heatmaps, then PnL refinement ([code](https://github.com/mguti97/PnLCalib); code GPL-2.0+, weights CC BY 4.0, from the repo README).
- **Published accuracy** ([PnLCalib arXiv Table III, I](https://arxiv.org/html/2404.08401v5)):
  - WorldCup14 projection error 0.60 m mean / 0.42 m median.
  - TS-WorldCup 0.23 / 0.20 m.
  - Other methods score 0.26 to 0.84 m.
  - On SoccerNet-22 centre camera, JaC@5px is 80.6 % for PnLCalib and 54.8 % for TVCalib.
- **Compute:** 164 to 439 ms per frame with networks on an RTX 2080 Ti and refinement on a Xeon CPU (same paper, Table VI).
- **Benchmark caveat:** a "universal protocol" paper argues SoccerNet metrics are not comparable across annotations ([arXiv 2404.09807](https://arxiv.org/html/2404.09807v1)).

### B3. SoccerNet Game State Reconstruction (minimap positions)
- **Task:** track and identify players on a pitch minimap from single broadcast video. SoccerNet-GSR has 200 clips of 30 s ([arXiv 2404.11335](https://arxiv.org/abs/2404.11335v1)).
- **Baseline:** built on the **TrackLab** framework ([sn-gamestate](https://github.com/SoccerNet/sn-gamestate)).
- **Results:** GS-HOTA baseline 23.36 against 63.81 for the winner ([arXiv 2504.06357](https://arxiv.org/pdf/2504.06357)). This shows full automation is still error-prone even in soccer.
- Note: no tool named "TrafficLab" was found; TrackLab may be what was meant (**UNVERIFIED**).

### B4. Other sports
- **BroadTrack:** soccer broadcast camera tracking over time, with lens distortion modelled ([arXiv 2412.01721](https://arxiv.org/html/2412.01721v1), [code](https://github.com/playbox-dev/BroadTrack)).
- **KaliCalib:** basketball court registration, MMSports 2022 ([ar5iv 2209.07795](https://ar5iv.arxiv.org/html/2209.07795)).
- **Ice hockey:** rink homography from foot keypoints ([arXiv 2405.13397](https://arxiv.org/abs/2405.13397v1)).
- **Amazon American football:** homography refined with RFID positions, over 96 % player-ID accuracy, under 1 min latency ([CVPRW 2023](https://openaccess.thecvf.com/content/CVPR2023W/CVSports/papers/Pandya_Homography_Based_Player_Identification_in_Live_Sports_CVPRW_2023_paper.pdf)).
- **Eagle:** broadcast-to-coordinates for football. Its README warns that some angles lack 4 keypoints ([repo](https://github.com/nreHieW/Eagle)).

---

## C. Traffic and drone trajectory extraction

### C1. highD (and the levelXdata family)
- **Data:** 16.5 h of drone video, 110k vehicles, German highways. The drone hovers to minimise perspective distortion, with about 10 cm × 10 cm per pixel ([arXiv 1810.05642](https://arxiv.org/pdf/1810.05642)).
- **Accuracy:** positioning error "typically less than ten centimeters" ([levelXdata](https://www.levelxdata.com/highd-dataset)). A 2020 paper notes that highD itself gives no accuracy validation ([arXiv 2004.01288](https://arxiv.org/pdf/2004.01288)).
- **Tools:** the extraction tool is not public (**UNVERIFIED**).

### C2. Geo-trax and Stabilo (EPFL), MIT
- **Pipeline:** YOLO detection, tracking, video stabilisation (Stabilo, robust homographies), then frame-to-orthophoto registration. Outputs are lat/lon, local CRS, speed, acceleration and lane ([PyPI geo-trax](https://pypi.org/project/geo-trax/), [Zenodo v0.9.0, 2026-06](https://zenodo.org/records/20617907)).
- **Validation** ([arXiv 2411.02136](https://arxiv.org/html/2411.02136v3)):
  - 4K at 29.97 fps, about 145 m altitude, 13 RTK ground control points.
  - GSD 0.027 m/px; box-centre error 12.2 ± 10.9 cm.
  - Position deviation against an RTK probe car 0.24 to 1.88 m; speed within about ±1 km/h.
  - Runtime figures are for an i9 with an RTX 3090.
- **Relevance:** this is the closest proven analogue to helicopter shots of a circuit, using a satellite image as the orthophoto.

### C3. DataFromSky (commercial)
- **What it does:** post-processing of drone or fixed video into trajectories.
- **Validation:** a 64-landmark DGPS grid (about 5 cm placement). The error model gives about 0.5 m maximum; 4K is half the HD error; the best 4K slant range is about 140 m; incidence angle should stay under about 40° ([DataFromSky 2016](https://datafromsky.com/?p=2775)).
- **Gaps:** final measured numbers were not published. Pricing is not stated.

### C4. Roboflow `supervision` speed estimation (MIT)
- **Workflow:** 4 source pixel corners of a road stretch and a metric target rectangle, then `getPerspectiveTransform`. ByteTrack IDs; the bottom-centre anchor is transformed; speed is taken over about a 1 s window ([Roboflow blog](https://roboflow.com/blog/estimate-speed-computer-vision), [supervision](https://github.com/roboflow/supervision)).
- **Documented caveats** (same blog):
  - Per-frame speed is "very unstable and unrealistic".
  - Occlusion changes the box.
  - The ROI must be set for each camera view.
  - Assumes a flat road.
- **Accuracy:** no metric numbers.

### C5. Camera-to-satellite homography for fixed cameras
- **Method:** YOLO11, then a MAGSAC++ homography to satellite imagery, then trajectories and braking events ([arXiv 2601.17558](https://arxiv.org/abs/2601.17558)).
- **Accuracy:** no accuracy numbers in the abstract.

### C6. Other
- OpenVTER: open-source rotated-box trajectory extraction, used for the SWIFTraj dataset ([arXiv 2602.22563](https://arxiv.org/pdf/2602.22563)).
- Consistent aerial trajectory extraction with oriented detection ([PMC12304479](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12304479/)).

---

## D. Motorsport-specific

- **Roboflow Universe F1 detection datasets:**
  - About 19 projects. Examples: "F1 car detection" (CC BY 4.0, YOLO exports, [link](https://universe.roboflow.com/strawhat-2exsd/f1-car-detection-jfbu5)) and Aarhus "F1_car_identification" (2,421 images, [link](https://universe.roboflow.com/aarhus-uni/f1_car_identification/model/1)).
  - Team-class sets also exist ([formula1-instances](https://universe.roboflow.com/project-lyjxp/formula1-instances-detection)).
  - Image counts and licences of most were not confirmed (**UNVERIFIED**).
- **FormulaTracker:** YOLO11l detection and team classification. 442 train and 111 val images from one Grand Prix broadcast, AGPL-3.0, no numeric mAP in the README ([repo](https://github.com/theosorus/formulatracker)). Detection only: no track-map projection.
- **f1-tracking repo:** "f1-racing-cars-tracking" ([README](https://github.com/andrea-gasparini/f1-racing-cars-tracking/blob/master/README.md)) is a car tracking student project. Contents not examined (**UNVERIFIED**).
- **Searches for published systems:** none was found that maps F1, IndyCar, NASCAR or MotoGP broadcast or aerial video to track positions with stated accuracy.
- **Official series tracking (for comparison only):**
  - IndyCar uses RFID transponders on loops ([IndyCar T&S](https://indycar.com/Fan-Info/INDYCAR-101/Understanding-The-Sport/Timing-Scoring)).
  - NASCAR uses loops plus GPS (Sportvision RACEf/x), from 2005–2008 sources ([Tom's Hardware](https://www.tomshardware.com/reviews/nascars-mobile-technology-center,1860-3.html), [Frontstretch](https://frontstretch.com/2008/07/31/future-of-nascar-timing-scoring)).
  - Current accuracy specs were not found.
- **Replay viewers from timing data (not video):** f1-race-replay ([README](https://raw.githubusercontent.com/IAmTomShaw/f1-race-replay/main/README.md)).
- **Creators:** no stated method was found for Chain Bear or Driver61 ([Chain Bear Patreon](https://www.patreon.com/cw/chainbearf1)). A Lego stop-motion creator reshoots the F1 highlight reels frame by frame, matching contact moments by eye ([inkl](https://www.inkl.com/news/here-s-how-stop-motion-lego-films-capture-the-chaotic-charm-of-an-f1-weekend)). Film VFX (Framestore, *F1*) uses matchmove tracking for body motion, with suspension animated by hand ([beforesandafters](https://beforesandafters.com/2026/02/10/breaking-down-a-scene-from-f1-monza/), search excerpt).

---

## E. Onboard self-localisation (proven components only)

- **Ultra-Fast-Lane-Detection v1 / v2:**
  - v2 F1 on CULane is 75.0 (ResNet18) / 76.0 (ResNet34); TuSimple 96.1 / 96.2 ([UFLDv2](https://github.com/cfzd/Ultra-Fast-Lane-Detection-v2)).
  - v1 runs at about 306 to 324 FPS on a GTX 1080Ti ([UFLD](https://www.github.com/cfzd/Ultra-Fast-Lane-Detection)).
  - CPU FPS is not published (**UNVERIFIED**).
  - Trained on public-road lane markings; race-track kerbs and white lines are untested (**UNVERIFIED**).
- **CLRNet:** CULane F1 80.47, 206 FPS on a 1080Ti with TensorRT ([arXiv 2203.10350](https://arxiv.org/pdf/2203.10350)). Head compute is much higher than UFLDv2 ([arXiv 2401.14729](https://arxiv.org/pdf/2401.14729)).
- **ORB-SLAM3 monocular:**
  - EuRoC RMS ATE 0.03 to 0.28 m, but only up to scale (7-DoF alignment). True scale needs an IMU or stereo ([arXiv 2007.11898](https://arxiv.org/pdf/2007.11898)).
  - Scale drift is reported on long loop-free paths ([ORB-SLAM 2015](https://arxiv.org/pdf/1502.00956)).
  - Real time on CPU per the paper. No racing-onboard results were found.
- **Racing track detection dataset:** autonomous racing benchmark ([arXiv 2502.14068](https://arxiv.org/abs/2502.14068)).

---

## F. Getting frames off DRM streaming services

Already covered in `VIDEO_EXTRACTION_RESEARCH.md` §1.2 (browser hardware acceleration and OBS WGC). New documented items:

- **F1 TV Premium Multi View:** builds a custom multi-feed layout; mobile offers a limited onboard multi-view ([MultiViewer FAQ](https://multiviewer.app/docs/getting-started/faq), [AWS blog](https://aws.amazon.com/vi/blogs/media/f1-sets-new-standard-in-sports-streaming-with-f1-tv-premium-using-aws/)).
- **MultiViewer:** an unofficial fan app needing an F1 TV subscription. It has stream sync and quick sync to a reference player ([syncing docs](https://multiviewer.app/docs/usage/syncing-streams)). Its creator reportedly stays anonymous over terms-of-service uncertainty ([iMore](https://www.imore.com/music-movies-tv/multiviewer-for-f1-the-fan-built-formula-1-app-so-popular-even-f1-teams-use-it)). Capturing MultiViewer windows is still **UNVERIFIED**.
- Nothing beyond screen capture of normal playback is documented here.
