# SPEC — car positions extracted from video (race_recreation)

Goal: recreate real incidents/overtakes in animation with each car's TRUE position along and
across the track (inside/outside, side-by-side, forced off), extracted from F1 TV video.
Laptop only, semi-manual, ~1 h after the session. API X/Y is never used (z elevation only).
Sources: RESEARCH.md, VIDEO_EXTRACTION_RESEARCH.md.

## Inputs
- F1 TV Premium: driver onboards (1280x720 @ 50 fps), broadcast + helicopter shots.
- User's SVG track -> centreline + width (existing pipeline), landmark list with s (m).
- Speed trace (CarData speed only, never X/Y) for between-landmark fill.

## Pipeline
1. Capture: record the chosen onboards live (OBS window capture, Chrome hw-accel OFF,
   hw-secure decryption OFF — verify with the 5-min test in VIDEO_EXTRACTION_RESEARCH.md).
2. Sync: clip start in session time (manifest UTC / timing-line frame pin, ~20 ms).
3. Annotate (annotator.html), keyframes every ~0.5 s:
   - own car: L/R track edge on near + far rows -> fraction across road + heading.  [built]
   - other car in view: rear-wheel contacts + edges on that row -> fraction
     (calibration-free) + distance ahead.                                           [built]
   - landmark crossings -> s anchors.                                               [built]
   - broadcast/heli frame: 4-6 track features -> homography -> tyre contacts -> (s, fraction). [core built, UI TODO]
4. Fuse per car: monotone s, no-overshoot fraction, 20 Hz.                          [built]
   TODO: speed-trace fill between landmarks; combine several sources per car
   (own onboard + follower's onboard + broadcast) weighted by expected error.
5. Export to Blender/animation: driver, t, s, fraction, x, y on the SVG.            [x,y built, CSV/CLI TODO]

## Calibration
- Per season: onboard lens focal length (one straight of known width + known distance).
- Per track: SVG width, landmark s list.
- Per clip: nothing for fractions; camera height/pitch from one straight frame
  (calibrate_from_straight) if distances are needed.

## Expected accuracy (estimates, NOT yet validated)
- Fraction across track from edges: ~0.2-0.5 m. Gap from wheel contacts/width: ±0.3 m @ 20 m,
  ±1.7 m @ 50 m. Along-track from landmarks: ±1-3 m. Broadcast homography: ±0.2-0.5 m.

## Tests
- tests/ (16 passing): synthetic camera scenes, end-to-end synthetic overtake, homography,
  track projection. NEXT: validation on one real overtake clip the user records.

## Next build steps
1. CLI: clicks JSON + SVG track -> CSV for Blender.
2. Broadcast mode in the annotator (feature clicks + tyre clicks).
3. Speed-trace fill + multi-source fusion.
4. Real-clip validation: one overtake, compare against broadcast frames.
