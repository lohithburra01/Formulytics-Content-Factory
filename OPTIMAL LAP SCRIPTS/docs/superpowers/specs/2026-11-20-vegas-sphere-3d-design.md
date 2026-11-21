# Las Vegas: 3D Sphere in the optimal-lap video (design, 2026-11-20)

## Intent
Make the Las Vegas optimal-lap video unmistakably Vegas. As the car drives through the Sphere section, a real
3D Sphere (the LED globe with its iconic eyeball) stands beside the track, its eye following the car.
It must be a rendered 3D object, tracked to the video camera, not a 2D drawing. If it works,
two more Vegas landmarks are added the same way later.

## Goals
- A true 3D object (geometry, lighting, texture), rendered from a camera matched frame-by-frame to the video's camera.
- Locked to the track: zero drift or slide relative to the road while the camera moves.
- Visible depth: a perspective camera gives parallax, so the side of the ball (and the eye) swings into view as the car passes.
- The eye turns to look at the car.
- Present only while the Sphere is on screen (one pass per lap).
- One encode, as with the jet flyovers. No re-encode, native quality.

## Non-goals (this round)
- The "view" (how much of the Sphere the viewer sees: zoom, scale, camera pull-back). The user deferred this to the next discussion.
- The other two landmarks.
- Changes to the lap sim, line or lap label.

## Anti-goals
- A flat sprite or a fake 3D look painted in 2D.
- The Sphere visibly sliding against the road (a tracking mismatch).
- Covering the car marker or the HUD.

## Approaches considered
1. **Blender (PICKED by the user).** The renderer exports the camera for each frame. A Blender script builds the Sphere,
   matches the camera, and renders an RGBA PNG sequence. raceline_video composites it in-loop. Best quality, and reusable for any later landmark (import a 3D model).
2. Pure numpy ray-trace in the render loop. Fast with no new tools, but it only handles spheres, so it is a dead end for the next landmarks.
3. moderngl/pyrender in-process. Handles general meshes, but needs new dependencies and is a weaker renderer than Blender.

## How it works
- **Video camera today:** north-up, translation-only, constant scale. `w2s`: sx = W/2 + (x-cam_x)*s, sy = H*CAMERA_Y_FRAC - (y-cam_y)*s.
- **Matching 3D camera:** a perspective camera at height Hc above (cam_x, cam_y), looking straight down, with its principal point
  shifted so the ground point (cam_x, cam_y) lands at (W/2, H*CAMERA_Y_FRAC), and focal length f_px = s*Hc. The z=0 plane
  then maps pixel-identical to `w2s`, and anything above ground gets true perspective. Hc is a parallax knob (default ~400 m, must exceed
  the Sphere's height).
- **Sphere:** real size (~157 m diameter, ~112 m tall, the ball truncated at the ground), on the mirrored-back (real-orientation) track frame.
  The material is an emissive LED eyeball texture (procedural iris, pupil and sclera, with a dot-matrix LED look) plus a subtle glow. The eye
  rotates each frame to face the car's world position.
- **Pipeline:**
  1. `raceline_video.py --export-camera cam.json` writes, for each frame, cam_x, cam_y, the car x/y, s, W, H and CAMERA_Y_FRAC (no video).
  2. `blender -b -P sphere_render.py -- cam.json landmarks.json out_dir/` renders only the frames where the Sphere's screen bounds
     intersect the frame (Eevee, RGBA PNG, 1080x1920).
  3. `raceline_video.py --landmark-frames out_dir/` alpha-composites the PNG for each frame index.
- **Layering:** above the road and racing line, below the car marker, HUD text, minimap and elevation panel.

## Placement (open item, to be verified by the user)
- The Sphere's position comes from the user's SVG track geometry: it sits inside the Sphere-section loop. I will place it from the
  outline and show the user a still frame plus a plan-view plot for confirmation before any full render. No API x/y is used.

## Left to the builder
- Texture resolution, LED dot density, glow strength, eye-turn smoothing and the light setup.
- A frame-index contract between the two passes (identical fps and frame count, asserted).
- Tracking verification: render a ground-level marker cross in Blender at a known world point and check that it lands on the `w2s` pixel (tolerance ≤1 px).
