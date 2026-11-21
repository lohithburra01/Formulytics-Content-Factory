# Las Vegas 3D Sphere Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Composite a camera-tracked, Blender-rendered 3D Sphere (its LED eyeball following the car) into the Las Vegas optimal-lap video.

**Architecture:** `raceline_video.py` exports its per-frame camera to JSON. A headless Blender script rebuilds that camera as a down-looking
perspective camera whose z=0 plane is pixel-identical to `w2s`, builds the Sphere, and renders RGBA PNGs only for the frames where it is on screen.
`raceline_video.py` alpha-composites those PNGs in-loop (one encode).

**Tech Stack:** Python 3.10 (numpy, OpenCV, pytest), Blender 4.5 (`C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`, `-b -P`, Eevee).

**Spec:** `docs/superpowers/specs/2026-11-20-vegas-sphere-3d-design.md`

## Global Constraints
- The video camera stays exactly as it is now: north-up, translation-only, `cam = car position`, constant `cam_scale`, `w2s` unchanged.
- Ground-plane tracking error ≤ 1 px (Blender vs `w2s`).
- Sphere at real size: diameter 157 m, height 112 m (ball centre at z = 112 − 78.5 = 33.5 m, so it is truncated by the ground).
- Camera height `Hc` defaults to 400 m and is a CLI knob. It must exceed 112 m (assert).
- Layering: above the road, racing line and trail. Below the car dot, HUD, minimap and elevation panel.
- One encode. With no `--landmark-frames`, the output is byte-identical to today's renderer.
- Never use API x/y for placement. The Sphere's position comes from the user's SVG outline (real orientation, the frame `raceline_video` receives).
- Never delete user files. Never commit unless the user asks.

## Review Focus
- Frames where the Sphere is partly off-screen (entering or leaving) must be rendered and composited. They must not pop in or out → test in Task 1 (`visible_frames` includes partial overlap).
- The fps or frame count differs between the export and the final render → the composite asserts the camera JSON's `fps`/`total_frames` match the render (Task 4 test).
- A missing PNG for a frame inside the visible window must be an error, not a silent gap (Task 4 test).
- The mirrored outline must not be used: the export JSON records which outline path was used, and Blender rejects `*_mirror_outline.json` (Task 1 test).
- The car passes very close to the Sphere's centre in plan (it never should; this guards against wrong placement) → the eye-direction function handles a zero-length vector (Task 1 test).

---

### Task 1: Camera model + export (pure Python)

**Files:**
- Create: `landmark_camera.py`
- Modify: `raceline_video.py` (add `--export-camera PATH`. In `render_video`, when set, compute `pos` for every frame, write the JSON, and return before drawing anything)
- Test: `tests/test_landmark_camera.py`

**Interfaces:**
- Produces:
  - `export_cameras(path, frames: list[tuple[float,float]], cam_scale: float, width: int, height: int, cam_y_frac: float, fps: int, outline_path: str) -> None`
    JSON: `{"fps","total_frames","width","height","cam_scale","cam_y_frac","outline","frames":[[cam_x,cam_y],...]}` (car = cam).
  - `pinhole_project(p_world: (x,y,z), cam_xy, cam_scale, width, height, cam_y_frac, hc) -> (sx: float, sy: float)`:
    camera at (cam_x, cam_y, hc) looking down, f_px = cam_scale*hc, principal point (width/2, height*cam_y_frac),
    sx = cx + f_px*(x−cam_x)/(hc−z), sy = cy − f_px*(y−cam_y)/(hc−z).
  - `blender_intrinsics(cam_scale, width, height, cam_y_frac, hc, sensor_w_mm=36.0) -> dict(lens_mm, shift_x, shift_y, sensor_fit="HORIZONTAL")`
    (lens_mm = cam_scale*hc*sensor_w_mm/width. Shift is in units of max(width, height). The sign is pinned by Task 3's Blender check.)
  - `visible_frames(cams_json: dict, centre_xy, radius_m, top_z, hc, margin_px=8) -> list[int]` (frames whose projected disc at z = top_z (largest magnification) intersects the frame).
  - `eye_yaw(centre_xy, car_xy) -> float` radians. Returns the previous value (default 0.0) when |car − centre| < 1e-6.

- [ ] **Step 1: Write failing tests**
```python
def test_ground_projection_equals_w2s():          # z=0 matches w2s to 1e-9 for 50 random points/cams
def test_elevated_point_has_parallax():            # z=100, hc=400: offset from screen centre scaled by 400/300
def test_visible_frames_partial_overlap():         # disc centre 30 px outside the left edge, radius 60 px -> visible
def test_visible_frames_far_away_not_visible():
def test_export_rejects_mirror_outline():          # outline path containing "_mirror_outline" -> ValueError
def test_eye_yaw_zero_vector_keeps_previous():
```
- [ ] **Step 2: Run** `python -m pytest tests/test_landmark_camera.py -v` → FAIL (module missing)
- [ ] **Step 3: Implement** `landmark_camera.py` per the Interfaces, and wire `--export-camera` into `raceline_video.py` (reuse the loop's `pos_at_arc`, `arc_scale` and `cam_scale` exactly, with no recomputation).
- [ ] **Step 4: Run** the tests → PASS. Then run the export on Vegas:
  `python raceline_video.py --outline F1_Pipeline_Assets/tracks/las_vegas_grand_prix_outline.json --raceline <vegas real-orientation raceline> --telemetry-csv <vegas csv> --zoom 28 --export-camera cache/vegas/cam.json`
  Expected: JSON written, `total_frames` = ceil(lap*fps), and no mp4 produced.

### Task 2: Sphere placement from the SVG geometry (user checkpoint)

**Files:**
- Create: `cache/vegas/_place_sphere.py` → writes `cache/vegas/landmarks.json` `{"sphere":{"x","y","diameter_m":157,"height_m":112}}` and `cache/vegas/sphere_place.png`
- Interfaces: Consumes the outline + raceline JSON (real orientation). Produces `landmarks.json` (read by Task 3).

- [ ] **Step 1:** In the plan view, identify the Sphere-section loop on the outline (the slow complex at lap distance ~1,900–2,250 m on the Vegas line), and place the centre so that the 78.5 m-radius disc fits inside the infield with ≥ 5 m clearance to every road edge. Assert the clearance in the script.
- [ ] **Step 2:** Plot the outline, the line and the Sphere disc, with lap-distance ticks → `sphere_place.png`.
- [ ] **Step 3: STOP. Show the user `sphere_place.png` and get placement approval** before Task 5. (Tasks 3–4 may proceed in parallel.)

### Task 3: Blender scene + render script

**Files:**
- Create: `blender/landmark_render.py` (runs inside Blender: `blender -b -P blender/landmark_render.py -- --cams cam.json --landmarks landmarks.json --out DIR [--hc 400] [--marker X,Y] [--frames a:b]`)
- Test: `tests/test_landmark_blender.py` (runs Blender as a subprocess; skipped when blender.exe is missing)

**Interfaces:**
- Consumes: the Task 1 JSON, `landmarks.json`, and `blender_intrinsics` / `visible_frames` / `eye_yaw` (import `landmark_camera` via `sys.path`).
- Produces: `DIR/frame_%05d.png` (RGBA, width×height, transparent background) for each visible frame, plus `DIR/manifest.json` `{"frames":[...], "hc", "fps", "total_frames"}`.

- [ ] **Step 1: Write failing tests**
```python
def test_marker_lands_on_w2s_pixel():   # --marker at a ground point 12 m E / 7 m N of the cam; render 1 frame;
                                        # centroid of opaque pixels within 1.0 px of w2s (both shift signs pinned here)
def test_manifest_matches_visible_frames():
def test_background_fully_transparent():  # a frame with the marker only: alpha==0 outside a 20-px box
```
- [ ] **Step 2: Run** `python -m pytest tests/test_landmark_blender.py -v` → FAIL
- [ ] **Step 3: Implement.** Factory-empty scene. Film transparent, Eevee, 1080×1920, colour management "Standard".
  Camera: rotation (0,0,0) (looks down −Z with image-up = +Y), location (cam_x, cam_y, hc), intrinsics from `blender_intrinsics`, keyed per frame.
  Sphere: a UV sphere (r = 78.5, at z = 33.5), smooth shaded, with an "eye" pivot whose Z-rotation = `eye_yaw` keyed per frame, plus a fixed downward tilt of about 15°.
  Material: an emission eyeball (sclera, iris ring, pupil, faint veins) in pivot-local coordinates, multiplied by an LED dot grid (about 1,000 dots around), with mild Bloom (or the 4.x compositor Glare) for glow. Plus a key sun light so the curvature reads.
  `--marker`: a small emissive cross at z = 0.01. Hide the sphere.
- [ ] **Step 4: Run** the tests → PASS.

### Task 4: In-loop compositing

**Files:**
- Create: `landmark_overlay.py`
- Modify: `raceline_video.py` (add `--landmark-frames DIR`. Composite after the trail and before the dot, in the loop at `# Dot`)
- Test: `tests/test_landmark_overlay.py`

**Interfaces:**
- Consumes: `DIR/manifest.json` and the PNGs from Task 3.
- Produces: `load(dir, fps, total_frames) -> Overlay` (asserts fps and total_frames match), and `Overlay.apply(frame_bgr, f) -> None` (in-place premultiplied alpha blend. No-op outside the manifest frames. `FileNotFoundError` if a manifest frame's PNG is missing).

- [ ] **Step 1: Write failing tests**
```python
def test_blend_half_alpha():            # 50% white over black -> 127/128
def test_noop_outside_manifest():
def test_missing_png_raises():
def test_fps_mismatch_raises():
def test_no_flag_output_unchanged():    # render --max-seconds 1 with/without the code path (no flag) -> identical frame bytes
```
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.

### Task 5: Vegas end-to-end preview (user checkpoint)

**Files:**
- Create: `make_vegas_sphere_preview.bat` (export → Blender render → preview mp4 of only the Sphere window ± 1 s, plus one still PNG at closest approach)

- [ ] **Step 1:** Run the export, then Blender for the visible frames, then `raceline_video.py ... --landmark-frames cache/vegas/sphere_frames --max-seconds <window end>`, trimmed to the window.
- [ ] **Step 2: Verify:** run the Task 3 marker test on 3 frames inside the window (≤1 px). Look at the still: the ball is beside the road, the eye faces the car, the car dot and HUD are on top.
- [ ] **Step 3: STOP. Show the user the still and the preview.** The "view" discussion (scale, zoom, framing) happens here. The full-lap render waits for it.
