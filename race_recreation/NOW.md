# NOW — race_recreation (started 2026-11-25)

Goal: recreate race incidents/overtakes with every car's track position at any time, built within ~1 h of session end, laptop only, every weekend. Low compute (no big DL/OpenCV).

HARD RULE: API Position.z X/Y (FastF1/OpenF1/archive) is NEVER trusted — only z for elevation. Not S/F, not distance.

State: research done -> RESEARCH.md (cited). Key points:
- FastF1/OpenF1 both read livetiming.formula1.com; no video, no lateral data.
- Oct 2026: F1 data APIs now need F1 TV Access auth (FastF1 v3.9.0); tokens ~4 days.
- Candidate longitudinal source: CarData speed integration (FastF1 Distance = Speed/3.6*dt, independent of X/Y) re-anchored at lap/sector/speed-trap timestamps; race gap-to-ahead as cross-check. Accuracy 2-10 m = ESTIMATE, untested.
- Red Hat Kafka article = EA F1 2021 game UDP, useless for real races.
- Formula Addict method UNVERIFIED. F1 TV ToS 9.2 forbids recording/scraping.
- Lateral: synthesised (side-by-side rule + 30 s manual side pick from replay).

Next step: validate speed-integration + timing-anchor accuracy on one known session (an overtake with broadcast evidence), then prototype overtake detector + 20 Hz position export onto the SVG line.

## 2026-11-25 correction from user — the real goal
Recreate HOW incidents happened (lines, side-by-side, car forced off track), like Formula Addict. Source = F1 TV onboard cams, manual/semi-manual.
Proposed method (not built yet): click-based onboard annotator.
- Own car lateral: click left+right track edge at an image row -> fraction across the road (calibration-free).
- Other car in view: click its two rear-wheel ground contacts; edges clicked at the SAME row -> its lateral fraction (calibration-free); distance ahead from apparent width (1.9 m car) or ground-plane, 1-time camera calibration from known track width.
- Along-track s: landmark crossings (boards, kerbs, DRS lines) + speed integration between.
- Keyframes ~every 0.5 s, spline-smooth, map onto SVG centreline+width, export to Blender.
- Option: transparent click overlay over the F1 TV player (no recording of footage).
Next: user supplies one overtake clip/timestamps; build annotator prototype + validate.

## 2026-11-26 reverse-engineering result (RESEARCH.md section 6)
- Every live dot-map tool found (MultiViewer, f1-dash, undercut-f1, F1ReplayTiming, ...) draws from Position.z on wss://livetiming.formula1.com/signalrcore; F1 TV token needed since 2025 Dutch GP.
- LIVE stream is snapped too: decoded 2024 British GP live recording, median 0.0 cm lateral spread (diagnostic only). 2026 live recording NOT tested.
- "Lateral" on mini-maps = rendering effect (12 m/px). Only richer feed: Sportradar/ALT Sports Data commercial betting gRPC (x/y/z cm + yaw), snapping unverified.
- => true lateral only from onboard video (annotator plan above). Waiting on user's link/screenshot of the project they saw.

## 2026-11-26 BUILD STATE (user decided: extract positions from video; no alternatives)
- SPEC.md = plan + status. VIDEO_EXTRACTION_RESEARCH.md = method research (FIA cam geometry, DRM capture, sync).
- Built + tested (16 pass, `python -m pytest -q tests` in this folder): vidpos/ camera, observe, track, fuse, clicks, homography; annotator.html (open in browser, load clip).
- Next: CLI -> CSV for Blender; broadcast mode in annotator; speed fill; user records one real overtake for validation.

## 2026-11-26 user rejected my own annotator/geometry (no undo, untried on real footage). Research-only mode.
PROVEN_METHODS_RESEARCH.md: no existing motorsport video->track-position tool found. Proven options from other fields:
1 Kinovea perspective grid / click homography (PLoS ONE 2019 validation); 2 Geo-trax/Stabilo aerial-to-satellite (0.24-0.65 m vs RTK, static drone);
3 fSpy + Blender (freeze frames); 4 Blender camera solve; 5 Kinovea camera-motion (panning).
Next: user picks which proven tool to try first on a real F1 TV clip.
