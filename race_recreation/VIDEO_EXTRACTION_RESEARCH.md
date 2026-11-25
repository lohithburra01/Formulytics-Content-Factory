# Extracting car positions from F1 video: research notes

Date: 2026-11-26. Scope: get each car's along-track position `s` and across-track offset `n` (inside/outside, side-by-side, forced off), and the gaps between cars, from F1 TV Premium onboard, broadcast and multi-feed video. Everything runs on one laptop, mostly with classical geometry, and finishes within about an hour of a session. The user picks the cars and time windows and clicks the points.

Tags used below:
- **[SRC]** a primary source, linked.
- **[CODE]** read in a cloned repository.
- **[DERIVED]** my own geometry or arithmetic from sourced numbers.
- **UNVERIFIED** a guess or an untested claim. Test it before relying on it.

---

## 0. Key conclusions

1. **Scale-free trick (the core of the method):** On a flat road, everything on the same image row is at the same distance. So the across-track fraction `f = (u_P - u_Ledge) / (u_Redge - u_Ledge)`, measured on that row, is independent of camera height, pitch, focal length and distance. Here `u_P` is the image column of a point: the own car's straight-ahead ray, or another car's tyre contact point. `n = (f - 0.5) * W(s)`, where `W(s)` is the track width from your own SVG track model. This works for both the own car and other visible cars. "Forced off track" can then be read directly: the tyre's `u` lies outside the white line's `u` on the same row. [DERIVED]
2. **Distance to another car:** use its apparent width. A 2026 car is 1.900 m wide (FIA C2.3.1, excluding tyres). The pinhole relation gives `Z = f_px * W / w_px`, which is about ±0.3 m at 20 m and about ±1.7 m at 50 m. The ground-contact row gives a second distance estimate but is pitch-sensitive. [SRC + DERIVED]
3. **Along-track `s`:** frame-accurate landmark crossings on the onboard (S/F line, DRS line, braking boards, kerb starts, all placed on your SVG), plus the speed between landmarks. Speed comes from integrated speed telemetry, or from OCR of the onboard speed graphic. About ±1–3 m. [DERIVED]
4. **Time sync for all feeds:** F1 TV replays are cut from the live stream, and the DASH manifest's `presentationTimeOffset/timescale` is epoch time. As a fallback, match the engine-sound harmonics (multiples of rpm/120) against the RPM trace. Both methods are implemented in F1ReplayTiming. [CODE]
5. **Frames:** F1 TV onboards are 1280×720 at 50 fps (VROOM paper, 2023 F1 TV footage) [SRC]. AWS says Premium onboards are "up to HD HDR" [SRC, search excerpt]. Screen capture of DRM video goes black when the browser uses hardware-secure decryption. The commonly reported fix is Chrome with hardware acceleration off, or the hardware-secure-decryption flag off. This is UNVERIFIED for F1 TV specifically, so test it on a replay first.

---

## 1. Getting frames

### 1.1 What F1 TV gives you

| Item | Finding | Source |
|---|---|---|
| All-driver onboards | "Ride onboard with any driver at any time in any session, including in replays" (F1 TV Pro/Premium) | [SRC: What is F1 TV Pro](https://www.formula1.com/en/page/what-is-f1-tv-pro), search excerpt |
| Multiview | Premium multiview combines the live feed, the 20 (now 22) onboards and timing on one screen. Available on iOS/tvOS and Google Chrome | [SRC: F1 TV Premium launch](https://www.formula1.com/en/latest/article/f1-tv-launches-new-f1-tv-premium-subscription-tier.46ULoJHnve3zgO0pmiKzrF), [Apple support](https://support.apple.com/en-gb/guide/tv/atvbc353f9e7/tvos) |
| Resolution | Main feeds up to UHD HDR, onboards "up to HD HDR" | [SRC: AWS M&E blog](https://aws.amazon.com/blogs/media/f1-sets-new-standard-in-sports-streaming-with-f1-tv-premium-using-aws) (quoted via search; the page body did not load in my fetch) |
| Onboard pixel format | 1280×720, 50 fps (2023 Monaco onboards from F1 TV) | [SRC: VROOM, arXiv 2508.17172 §data](https://arxiv.org/html/2508.17172v1) |
| Replay availability delay | No official figure. Forum reports say "within a few hours, up to a day" for replay timing. MultiViewer notes recording-start errors (e.g. 2026 Mexico FP3 ~15 min offset) | [forum](https://www.f1technical.net/forum/viewtopic.php?p=1121477) (weak), [SRC: MultiViewer changelog v2.15.1/v2.14.0](https://multiviewer.app/changelog) |
| Live edge | F1 TV's live edge is about 24 s behind real time | [SRC: MultiViewer changelog v2.17.0](https://multiviewer.app/changelog) |
| 2026 onboards | A new rear-facing camera in the rain-light ring. "Dual stream": two signals per car at once | [SRC: Autosport](https://www.autosport.com/f1/news/what-to-expect-from-f1s-new-rear-facing-camera/10603409/), [auto-motor-und-sport](https://www.auto-motor-und-sport.de/formel-1/ruecklicht-signale-led-blinker-kamera/) |

The ~1 h budget works for **live** sessions: you can record the live onboards yourself while the session runs. A replay may appear later than that, so recording live is the safer choice. Recording an onboard live only works for the cars you chose beforehand; each multiview tile is roughly 1/4 to 1/9 of the full resolution. UNVERIFIED: how many concurrent streams one account allows. F1ReplayTiming surfaces a "too many videos" refusal from F1 TV [CODE].

### 1.2 DRM and screen capture

- F1 TV web streams use Widevine. F1ReplayTiming forwards "a Widevine licence challenge" and reads `drmType` and `laURL` from `CONTENT/PLAY` [CODE: `backend/services/f1tv_video.py`].
- Desktop Chrome on Windows normally runs Widevine **L3 (software)**. Edge and newer Chrome builds can use **hardware-secure PlayReady (SL3000)** through the Windows media pipeline. The hardware-secure path is what makes captures black. Chrome has a `chrome://flags/#enable-hardware-secure-decryption` toggle, and `chrome://media-internals` → CDMs shows which CDM and robustness level is active [SRC: [DoveRunner PlayReady SL3000/Chrome guide](https://docs.doverunner.com/content-security/multi-drm/advanced-guides/playready-sl3000-windows-chrome/), [Chromium commit "persistent hardware secure decryption disabling"](https://chromium.googlesource.com/chromium/src/+/259f34c7aa9acecccb1c982ac9ccf9f48ecea27a)].
- Reported fixes for black OBS captures of browser DRM video:
  1. Disable browser hardware acceleration. This is the most-reported fix, not guaranteed, and costs CPU and smoothness [[OBS forum 149761](https://obsproject.com/forum/threads/capturing-video-with-hardware-acceleration-doesnt-work.149761), [OBS forum 136578](https://obsproject.com/forum/threads/black-screen-for-tv-in-web-browser-after-upgrading-downgraded-but-still-black-screen.136578/)].
  2. Mozilla bug 1866638: Windows blocks capture of DRM content when Widevine goes hardware (L1). The workaround is hardware acceleration off [[Bugzilla 1866638](https://bugzilla.mozilla.org/show_bug.cgi?id=1866638)].
  3. In OBS, prefer **Window Capture → Windows 10 (1903+) / WGC** for the browser window, or Display Capture [[OBS forum](https://obsproject.com/forum/threads/improved-window-capture-on-hardware-accelerated-windows-auto-crop-to-window-for-display-capture.85860/latest)].
- **Recommended test (5 min, UNVERIFIED for F1 TV):**
  1. In Chrome, open Settings → System and turn off "Use graphics acceleration".
  2. In `chrome://flags`, disable hardware-secure-decryption, then restart Chrome.
  3. Check `chrome://media-internals` to confirm a software Widevine CDM is active.
  4. Pop out one onboard full-screen at 1280×720 or larger.
  5. In OBS, use WGC Window Capture with a canvas and output of 1280×720 at **50 fps** (match the source so no frames are duplicated or dropped). Record with x264 CRF ≤ 16 or NVENC CQP ≤ 18, in MKV.
  6. If the capture is still black, try Firefox with hardware acceleration off, then the MultiViewer desktop app's pop-out windows with WGC. Whether the MultiViewer pop-out can be captured is UNVERIFIED.
- Capture the **audio** too. It is the sync channel (§1.3).

### 1.3 Frame-accurate timestamps

You need, for each recorded file, a map from video time to session time in UTC.

- **Manifest epoch:** F1 TV replays "are cut from the live stream, whose media timeline is epoch time: the manifest's presentationTimeOffset / timescale", with a fallback to the URL `start=` parameter [CODE: F1ReplayTiming `f1tv_video._video_start_utc`]. When you screen-capture, note the player position at record start. Then `UTC = video_start_utc + player_pos + (t_rec - t_rec0)`. MultiViewer reports earlier timing offsets of up to ~0.5 s and ~6 s, since fixed [SRC: changelog v2.17.0].
- **Engine-sound ↔ RPM matching (robust, no manifest needed):** F1ReplayTiming's method [CODE: `backend/services/broadcast_sync.py`]:
  1. Decode the audio at 12 kHz and take an STFT (2048-sample window, 0.1 s hop) on a log-frequency axis from 60 to 3000 Hz.
  2. Remove the steady tones and normalise each frame.
  3. For each candidate offset, score the mean energy at harmonics n·rpm/120 (n = 3..14) minus the energy at the half-harmonics, over a 120 s flying-lap window. Search coarse (0.5 s), then fine (0.1 s).
  4. Accept the match only if it clearly beats the other offsets and two drivers agree within 0.3 s.

  The same algorithm can be pointed at your own capture's audio track. Resolution is about 0.1 s; at 300 km/h that is about 8 m, so finish with step 3.
- **Visual refinement to one frame (20 ms):** take the frame where the onboard crosses the timing line (S/F or a sector line visible on the road) and pin it to the lap/sector time. Then `s` is exact at that frame. At 300 km/h one frame is 1.67 m [DERIVED].
- **Broadcast feed:** the timing tower and lap-completion graphics give a coarse anchor (±0.5 s, UNVERIFIED). Prefer the manifest or audio method; all feeds of a session share one timeline [CODE: broadcast_sync docstring "Every feed of a session (broadcast, onboards, tracker) shares one timeline"].

---

## 2. Onboard camera geometry (2026)

Primary source: **FIA 2026 F1 Regulations Section C, Issue 17 (28 Apr 2026), Art. C8.16 and Appendix C3 Drawing 2 "Camera and Transponder Locations"** [SRC: [PDF](https://api.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_c_technical_-_iss_17_-_2026-04-28.pdf), pp. C99–C101 and C221]. Coordinates are in mm.

- **Z = 0** is "the bottom of the sprung part of the car, except the Plank". Real height above the road = Z + ride height. The plank and ride height are roughly 20–60 mm (UNVERIFIED).
- **Y = 0** is the centreline. **XC** is the cockpit/chassis reference, **XF** the front-axle reference.

| Pos | Where (Drawing 2) | Rule text | Use for this project |
|---|---|---|---|
| 1 | On the survival cell ahead of the cockpit, facing the **driver** | C8.16.6 | Driver-facing, not useful for position |
| 2 | Pair low on the nose sides, near the front wheels. Left = camera, right = housing or FIA diagnostic camera | Inside RV-CAMERA-2: XF −150…−450, Y 0…−330, Z 325…550. Axis must not hit the car ahead of it (C8.16.7) | **Low "nose cam"**, ~0.35–0.6 m above the road. Large parallax and good for wheel-to-white-line contact, but limited view (UNVERIFIED usage) |
| 3 | Either side of the roll-hoop/airbox | Forward point XC 0…300, **Z 840–900**, inner face Y 120–170 (C8.16.8). Axis ≤ 1° to Z = 0 (C8.16.5) | Side "airbox" cams, forward or rear facing. Offset ±0.12–0.17 m laterally |
| 4 | **Top of the roll hoop ("T-cam")**, centred | Forward point ahead of XC = 80 (C8.16.9). Axis ≤ 1° to Z = 0, lateral axis normal to Y = 0 (C8.16.5). The roll structure must have structure at [XC = 55, 0, **Z = 968**] (C12.4.1) | **Main onboard.** Mandatory. Height about Z ≈ 970–1050 + ride height → **~1.0–1.1 m above the road** [DERIVED, UNVERIFIED exact]. Level (pitch ≤ 1° at legality setup), centred on Y = 0 |
| 5 | On top of the nose/chassis ahead of the halo, **360° camera** | Lens centre ahead of XC = −1250, lower surface ≤ 6° to Z = 0, no shrouding above "Shoulder X" (C8.16.10) | 360° feed. Projection unknown (UNVERIFIED), so calibrate it per clip |
| 6 | Inside the rear impact structure, facing rearwards | Lens face ≤ 1° to X = 0 (C8.16.11). On request of the Commercial Rights Holder | **Rear view**: sees the attacking car. Pair it with the attacker's forward cam |

- Cameras 4 and 5 are mandatory; 1 and 2 may be a camera or a housing. The helmet camera and camera 6 are carried on request of the Commercial Rights Holder (C8.16.1). Full technical specs are in FIA-F1-DOC-022, which is not public.
- **FOV, lens and sensor:** no public FOM or FIA spec found (searched). They must be **self-calibrated** (§8). The onboards are a wide-angle lens with visible barrel distortion (UNVERIFIED; check straight lines such as barriers).
- **Fixed vs moving:** all housings are rigidly fixed to the chassis, so the camera moves with chassis pitch, roll and heave. The FIA rules "≤ 1°" apply at legality setup only. On track, pitch changes of 1–2° under braking are plausible (UNVERIFIED). A 1° pitch change at a focal length of ~800 px moves the horizon by ~14 px [DERIVED]. Never rely on a fixed horizon row.
- In 2019 the halo-era moves raised the shoulder camera and kept the nose and roll-hoop positions [SRC: [Autosport](https://www.autosport.com/f1/news/138395/f1-to-change-onboard-camera-positions)]. Historical only.
- The halo centre pillar obscures the middle of the T-cam image. Use the road on either side of it.

---

## 3. Own car: lateral position and heading from onboard video

### 3.1 Geometry (pinhole model, after undistortion)

Camera at height `h`, focal length `f` (px), principal point `(cx, cy)`, horizon row `y_h`, which comes from pitch. A road point at distance `Z` ahead and lateral `X` projects to `u = cx + f·X/Z` and `y = y_h + f·h/Z` [standard IPM; Mallot 1991 and Bertozzi & Broggi GOLD 1998; Aly 2008 uses a top-view IPM + RANSAC, 50 Hz — [arXiv 1411.7113](https://arxiv.org/abs/1411.7113)].

**Scale-free across-track fraction [DERIVED]:**
- On any image row, the left edge, the right edge and the own car's straight-ahead ray (`u = cx`, after removing yaw) are all at the same `Z`.
- So `f_ahead(Z) = (cx' - uL)/(uR - uL)`, where `cx'` is the column of the car's centreline ray. This needs no `h`, `f` or pitch.
- The car's own position is `n_car = n_ahead(Z) - Z·tan(ψ)`, where `ψ` is the heading relative to the track.
- `ψ` comes from the vanishing point of the two edges: `ψ ≈ atan((u_vp - cx)/f)`. This needs `f`, but only weakly at small `Z`.
- Use near rows (Z ≈ 6–15 m, just above the nose and front wing) to keep the `Z·tan ψ` term small.
- **Error budget:** the track spans ~400–700 px on near rows and edge clicks are good to ±2 px → ±0.5% of W ≈ ±7 cm. A ψ error of ±0.5° at Z = 10 m → ±9 cm. Roll and banking: correct with the horizon or edge tilt. **Expected ±0.2–0.4 m** (UNVERIFIED; validate per §8).
- `Z` for the yaw correction comes from the row: `Z = f·h/(y - y_h)`, with `y_h` taken per frame from the edges' vanishing point.

### 3.2 Detecting the edges (light classical CV)

1. **ROI** = the road trapezoid below the horizon. Mask the car body, halo and graphics. VROOM found masking the bottom of the frame essential for their reconstruction [SRC].
2. **White line:** threshold in HLS (high L, low S). **Kerbs:** red/white or other colour patterns via HSV. **Grass/gravel:** green or brown hue.
3. Canny + probabilistic Hough (`cv2.HoughLinesP`), or better, a per-row search. For each row, find the transition nearest the previous frame's edge column (a tracking prior). Fit a 2nd-order polynomial over rows with RANSAC (Aly 2008 approach).
4. **Semi-manual mode (recommended):** the user clicks the left and right track edge on 1 row every ~0.2–0.5 s. Auto-tracking in between uses a ±15 px per-row search with KLT on the line pixels. Accept or reject per frame.

The racing-specific deep model RaceGAN (IAC Dallara AV-21 data; "blurriness, color inversion, absence of lane markings") exists but is GAN-based and heavier [SRC: [arXiv 2502.14068](https://arxiv.org/abs/2502.14068), code github.com/ghosh64/RaceGAN]. Optional. Classical CV plus clicks is enough for semi-manual use.

### 3.3 Related work (racing line or trajectory from onboard video)

- **VROOM** (UC Berkeley, 2025): 3D track and trajectory reconstruction from F1 TV onboards (2023 Monaco, 720p50) with MonST3R.
  - Local turns were "very close to ground truth", but the full lap did not close.
  - It needed an **H200 GPU**, so it does not fit a laptop.
  - Lessons: mask the car, keep ≥ 12 fps, split chunks on straights.
  - [SRC: arXiv 2508.17172, github.com/yajatyadav/vroom]
- **Yaw rate and velocity from F1 onboards** (Alfa Romeo project): monocular visual odometry recovers yaw rate but **not velocity**, because of monocular scale. Fine-tuned networks recover both [SRC: [joenajm.github.io](https://joenajm.github.io/projects/formulaone)]. This confirms that metric scale must come from known widths or track width.
- **Forensic matchmoving of racetrack video:** 3D scan plus matchmoving recovers path, heading and speed [SRC: [NAFE journal](https://journal.nafe.org/ojs/index.php/nafe/article/download/116/856); SAE 2018-01-0532 videogrammetry with a moving camera]. Your SVG track plays the role of the scan.
- **IAC perception:** boundaries mostly come from LiDAR. Camera segmentation is secondary [SRC: [Berkeley EECS-2023-187](https://www2.eecs.berkeley.edu/Pubs/TechRpts/2023/EECS-2023-187.html)].
- **Track-limit datasets** for a light segmenter, if ever wanted: [Roboflow F1 track limits](https://universe.roboflow.com/formula1-track-limits-detector/f1-track-limits), [F1TrackSegmentation](https://universe.roboflow.com/cys-space/f1tracksegmentation-iheeq).

---

## 4. Other cars in the frame

**Width (2026):** "no part of the car may lie more than 950 mm from Y = 0", except tyres, rims and wheel-attached parts [SRC: FIA C2.3.1]. So the bodywork is ≤ 1.900 m. The front wing endplates are near that limit. Treat the overall width across the tyres as about 1.9 m (UNVERIFIED; measure it once from a straight-on rear or front frame at a known distance, e.g. on the grid). The rear wing profiles volume extends to |Y| = 575 mm, i.e. ~1.15 m span (Section C App. RV-RW-PROFILES §30.1). This is a second, sharper-edged size cue for a car seen from behind.

**Distance [DERIVED]:** `Z = f·W/w_px` and `σZ/Z = σw/w`. For f ≈ 800 px (UNVERIFIED focal length at 1280 px width), a 1.9 m car is:

| Distance | Width in image | Error at ±1 px |
|---|---|---|
| 20 m | 76 px | ±0.26 m |
| 50 m | 30 px | ±1.7 m |
| 100 m | 15 px | ±6.7 m |

- Use the rear-tyre outer edges (high contrast) or the rear wing.
- When the car is yawed relative to the camera (in corners), use the axle-line or wing width projected with the estimated relative yaw, or fall back to the ground-contact row.
- **Ground-contact row:** `Z = f·h/(y_c - y_h)` and `σZ ≈ Z²/(f·h)·σy`, i.e. ~1.1 m/px at 30 m. It is pitch-sensitive (14 px per degree), so it is only good at short range or with a per-frame horizon.
- **Fusion:** average the width estimate with the contact-row estimate, inverse-variance weighted.

**Across-track position of the other car:** apply the scale-free fraction from §3.1 at the row of its tyre contact points: `f_other = (u_tyre_centre - uL)/(uR - uL)`. Inside/outside and side-by-side come out directly.
- "Forced off" = its outer tyre's `u` lies beyond the white line's `u` on that row. This is a direct observation with no metric step. A 2026 F1 tyre is wider than the white line (UNVERIFIED), so "all four wheels over" is visible as the full tyre beyond the line.

**Detection and tracking (laptop):**
- **Manual keyframes plus a tracker** are enough: the user draws a box every 0.5–1 s.
  - OpenCV `TrackerCSRT` (CSR-DCF, Lukežič et al. CVPR 2017) for the box, which is accurate and runs at roughly 20–30 fps on a CPU at 720p (UNVERIFIED).
  - KLT `cv2.calcOpticalFlowPyrLK` on corner points of the tyres and wing, which is very fast.
  - Re-seed the tracker at each keyframe.
- **Optional auto-detect:** Ultralytics YOLO11n takes **56.1 ms per 640-px image on CPU (ONNX)**, i.e. ~18 fps, and ~20.7 ms with OpenVINO on an i9-10920X [SRC: [Ultralytics YOLO11 docs](https://docs.ultralytics.com/models/yolo11/), [OpenVINO notebook](https://docs.openvino.ai/2024/notebooks/yolov11-object-detection-with-output.html)].
  - The COCO "car" class may not fire well on F1 cars (UNVERIFIED). Fine-tune on ~200 clicked boxes, or use an F1 YOLO project as a starting point ([github topic f1-team](https://github.com/topics/f1-team), [f1-racing-cars-tracking](https://github.com/andrea-gasparini/f1-racing-cars-tracking/blob/master/README.md)).
  - Identify cars by livery colour plus car number, or by the user's click.

---

## 5. Along-track position `s(t)`

1. **Landmark crossings (video-only, ±1 frame = ±1.7 m at 300 km/h):**
   - Put these landmarks on your SVG: S/F and sector lines, DRS detection and activation lines, the 300/200/100 boards, kerb starts and ends, painted run-off logos.
   - Mark the frame where each landmark passes a fixed image row. Pick the row just below the nose tip, where `Z` is known from the calibration, and correct `s` by that `Z`.
   - Semi-auto: template-match (`cv2.matchTemplate`) a crop of the same landmark from a reference lap. UNVERIFIED that boards are distinctive enough each weekend.
2. **Speed between landmarks:**
   - Integrate the car's speed trace. This is timing data, used only for `ds/dt`, never for x/y position.
   - Or use a pure-video source: **OCR the onboard graphic's speed digits** (digit templates, 50 Hz). UNVERIFIED that F1 TV onboards show speed on every feed. Check your feed.
   - Re-anchor `s` at every landmark. With ~1% speed error over ~300 m between landmarks, drift is ≤ 3 m.
3. **Reference-lap frame matching:** match each frame to the same car's clean qualifying-lap onboard (whose `s` is known from step 1) with a sequence-based place-recognition approach (SeqSLAM-style matching of down-sampled, contrast-normalised frames along a sequence, Milford & Wyeth ICRA 2012). This gives `s` at ±2–5 m (UNVERIFIED) with no clicks once the reference exists. It is cheap on a CPU at 64×32 px per frame.
4. **Visual odometry** (VO / VROOM-style): not recommended. Monocular VO has no scale (confirmed by the joenajm project), and VROOM-scale methods need large GPUs.

**Gap between two cars:** `Δs` comes from §4 distance (Z, corrected for curvature using the SVG centreline between the two `s` values). A cross-check is `Δs ≈ v·Δt`, with `Δt` from the timing-line crossing frames of both onboards.

---

## 6. Using several feeds at the same moment

- All F1 TV feeds of a session share one timeline [CODE], so after §1.3 every frame of every feed maps to UTC.
- **Attacker and defender pair:** the attacker's T-cam sees the defender from behind (width-based Z, plus contact-row across-track fraction). The defender's **rear camera (pos 6)** or mirror view sees the attacker. That gives two independent estimates of `Δs` and both `n` values.
- **Third view:** any other onboard (a car behind both) sees both cars on the same rows, which gives their relative across-track position directly via the scale-free fraction.
- **Fusion:** treat each car's `(s(t), n(t))` as a state. Use a constant-acceleration Kalman filter with an RTS smoother (`filterpy`, or ~40 lines of numpy). Feed it all observations with their σ (§8 table). Smoothness removes per-frame noise and fills occlusions. Big residuals flag wrong clicks.
- **Broadcast trackside and helicopter shots:** the road surface is a plane locally.
  1. Click ≥ 4 track features that exist on your SVG (kerb ends, white-line corners, run-off line junctions) on a keyframe.
  2. Compute `cv2.findHomography` from image to the SVG (x, y), then to `(s, n)`.
  3. Propagate the homography between keyframes with KLT on background features plus RANSAC.
  4. Click the tyre contact points of each car and map them through the homography.

  This is the most accurate source for side-by-side and track-limit moments: ±0.2–0.5 m (UNVERIFIED), as long as the clicked features are spread over the region. The automated analogue for broadcast field registration is TVCalib / PnLCalib [SRC: [TVCalib arXiv 2207.11709](https://arxiv.org/abs/2207.11709), code github.com/mm4spa/tvcalib; [PnLCalib arXiv 2404.08401](https://arxiv.org/html/2404.08401)]. Manual clicks are enough here.
- **Helicopter:** many features are visible but they are far away, so the homography is better conditioned. Lens zoom changes continuously, so re-key every 1–2 s.

---

## 7. Existing incident recreations: stated methods

- **Crashalong** (unofficial 3D incident reconstructions, e.g. Verstappen–Hamilton): the method is not published [SRC: [RacingNews365](https://racingnews365.com/video-incredible-3d-animation-of-verstappen-hamilton-crash), [Motors Inside](https://www.motorsinside.com/en/wp-json/wp/v2/posts/9030)].
- **Canal+ Grosjean Bahrain 2020** simulation: the method is not stated [SRC: [GPBlog](https://www.gpblog.com/en/news/3d-animation-shows-how-grosjean-survived-his-crash.html)].
- **Film VFX** (F1 movie: ILM/Framestore): previs → plate → final, grounded in real incident references. This is matchmoving, not data extraction [SRC: [ILM](https://www.ilm.com/building-belief-at-200mph-ilms-invisible-work-on-f1-the-movie/), [Framestore](https://framestore.com/work/f1)].
- **Forensic accident reconstruction:** matchmoving racetrack video against a 3D scan to recover path, heading, speed and acceleration. This is the closest documented match to this project [SRC: NAFE paper above].
- Chain Bear, Formula Addict and F1 Tech Talk: I found no stated video-extraction method. They appear to animate by eye (UNVERIFIED).

**Conclusion:** no public creator documents a quantitative pipeline. The matchmove-against-track-model approach (sections 3, 4 and 6) is the documented professional method.

---

## 8. Recommended pipeline

Libraries: Python 3, OpenCV 4.x (contrib for CSRT), numpy/scipy, ffmpeg, optional onnxruntime/OpenVINO with YOLO11n, filterpy. Annotation: a small OpenCV click-tool (one key per point type). All of it runs on a laptop CPU.

| # | Step | Tool | Accuracy (1σ, UNVERIFIED until validated) | Compute | Manual min / incident |
|---|---|---|---|---|---|
| 1 | Record live onboards of the chosen cars plus the world feed (OBS, WGC, 50 fps, with audio) | OBS | — | real time | 2 (setup) |
| 2 | Sync each file to UTC: audio harmonics ↔ RPM (port of `broadcast_sync._match`), then refine with one timing-line frame | numpy FFT | ±0.1 s, then ±20 ms | < 10 s / file | 1 |
| 3 | Trim to the incident window (±10 s) and undistort (per-season intrinsics) | ffmpeg, cv2.undistort | — | seconds | 1 |
| 4 | Along-track `s`: landmark crossing frames + speed integration (or speed OCR) + reference-lap matching | cv2.matchTemplate | ±1–3 m | seconds | 3 |
| 5 | Own `n`, ψ: click L/R edges every 0.25 s, auto-track between, apply the scale-free fraction with yaw correction | cv2, RANSAC poly | ±0.2–0.4 m, ±0.5° | seconds | 4 |
| 6 | Other cars: box keyframes every 0.5–1 s, CSRT/KLT between; Z from width (+ contact row); `n` from contact-row fraction | cv2 TrackerCSRT | Δs ±0.3 m @ 20 m, ±1.7 m @ 50 m; n ±0.2–0.4 m | ~1–2× real time | 4 |
| 7 | Broadcast or heli frames: 4–6 feature clicks per keyframe → homography → tyre contacts → `(s, n)` | cv2.findHomography | ±0.2–0.5 m | seconds | 3–5 |
| 8 | Fuse all observations per car: Kalman + RTS smoother on `(s, n)`; inspect residuals | numpy/filterpy | improves noisy terms ~√N | seconds | 2 |
| 9 | Export `(t, s, n, ψ)` per car to the existing SVG/Blender animation pipeline | own code | — | — | 1 |

**Total:** about **20–25 manual minutes per incident** (UNVERIFIED), for a ±10 s, 2–3 car incident. Compute is negligible except optional YOLO. The 1-hour target is met when you record live (step 1). A replay adds an unknown delay (§1.1).

**Validation, done once:** on a qualifying lap, run steps 4–5 for one car. Compare `s` against the timing sector boundaries, and `n` against the known geometry of a kerb you can see the car ride over. The kerb's position in your SVG is the ground truth. Adjust the σ values in the table.

### What to calibrate, and how often

**Once per season (per camera position):**
- Intrinsics of the T-cam (pos 4) and rear (pos 6) feeds: `f`, `cx`, `cy`, distortion `k1`, `k2`. Fit straight-line constraints (barriers, white lines on straights) with plumb-line calibration, or use a frame with known features on the SVG. Assume they are shared across cars (UNVERIFIED: check 2–3 teams).
- Camera height `h` (≈ 1.0–1.1 m for pos 4; refine with a known-width straight at a known pitch) and the car centreline column `cx'` (the image column of Y = 0, from the halo pillar or nose tip).
- The car's real outer width across the tyres and the rear wing span in pixels at a known distance (validates 1.9 m / 1.15 m).
- The OBS capture chain: confirm 50 fps with no duplicated frames (frame-diff check) and the absence of a black screen under the chosen browser settings.
- Speed-graphic digit templates for OCR, if used.

**Once per track:**
- Landmark list on the SVG: S/F, sector and DRS lines, boards, kerb starts and ends, run-off features usable for homographies.
- The track width function `W(s)` from your SVG. White-line-to-white-line width is what the edge clicks measure, so make sure the SVG uses the same definition.
- A reference clean lap onboard per car or team (for frame matching), with its `s(t)` from landmarks.
- Banking and camber notes for corners where flat-road roll correction matters.

**Per clip:**
- The UTC offset of each file (audio sync + 1 frame refine).
- Edge clicks and car boxes on keyframes; homography feature clicks for broadcast shots.
- The horizon and pitch per frame. This is automatic from the edges' vanishing point; check it at heavy braking.
- A residual review after fusion.

---

## Sources (primary first)

- FIA 2026 F1 Regulations Section C Technical, Issue 17, 2026-04-28 (Art. C2.2, C2.3.1, C8.16, C12.4.1, App. C3 Drawing 2, RV-CAMERA-2, RV-RW-PROFILES): https://api.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_c_technical_-_iss_17_-_2026-04-28.pdf
- F1ReplayTiming source (cloned 2026-11-26), `backend/services/broadcast_sync.py` and `f1tv_video.py`: https://github.com/adn8naiagent/F1ReplayTiming
- MultiViewer changelog: https://multiviewer.app/changelog
- VROOM, arXiv 2508.17172: https://arxiv.org/html/2508.17172v1
- RoRaTrack / RaceGAN, arXiv 2502.14068: https://arxiv.org/abs/2502.14068
- Aly 2008, lane markers with IPM + RANSAC, arXiv 1411.7113: https://arxiv.org/abs/1411.7113
- Stein, Mano, Shashua 2003, monocular range bounds (IEEE IV, DOI 10.1109/IVS.2003.1212895): https://ieeexplore.ieee.org/document/1212895
- TVCalib (WACV 2023): https://arxiv.org/abs/2207.11709; PnLCalib: https://arxiv.org/html/2404.08401
- Ultralytics YOLO11 benchmarks: https://docs.ultralytics.com/models/yolo11/
- AWS F1 TV Premium blog: https://aws.amazon.com/blogs/media/f1-sets-new-standard-in-sports-streaming-with-f1-tv-premium-using-aws
- F1 TV Premium launch: https://www.formula1.com/en/latest/article/f1-tv-launches-new-f1-tv-premium-subscription-tier.46ULoJHnve3zgO0pmiKzrF
- Chromium hardware secure decryption commit: https://chromium.googlesource.com/chromium/src/+/259f34c7aa9acecccb1c982ac9ccf9f48ecea27a
- Mozilla Bugzilla 1866638 (Widevine black capture): https://bugzilla.mozilla.org/show_bug.cgi?id=1866638
- OBS forum threads, as cited in §1.2 (anecdotal)
- Alfa Romeo onboard yaw-rate project: https://joenajm.github.io/projects/formulaone
- NAFE forensic matchmoving: https://journal.nafe.org/ojs/index.php/nafe/article/download/116/856
- Berkeley IAC perception report: https://www2.eecs.berkeley.edu/Pubs/TechRpts/2023/EECS-2023-187.html
- Not verified from a primary source: CSRT and KLT CPU fps, onboard FOV/lens, whether F1 TV can be captured, replay delay, speed-graphic presence, the SeqSLAM citation (from memory: Milford & Wyeth, ICRA 2012).
