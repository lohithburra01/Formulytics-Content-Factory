"""Render camera-tracked 3D landmarks (the Las Vegas Sphere) as RGBA frames for raceline_video.py --landmark-frames.

  blender -b --factory-startup -P blender/landmark_render.py -- --cams cam.json --landmarks landmarks.json
          --out DIR [--hc 400] [--frames a:b] [--marker X,Y] [--res-pct 100]

The camera is a perspective camera at height hc above the video camera (= car) position, looking straight down,
calibrated so the z=0 plane maps pixel-identically to raceline_video.w2s (landmark_camera.pinhole_project).
Writes DIR/frame_%05d.png (transparent background) for every frame where the landmark is on screen, plus
DIR/manifest.json {"frames", "hc", "fps", "total_frames"}.
Spec: docs/superpowers/specs/2026-11-20-vegas-sphere-3d-design.md
"""
import argparse
import json
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import landmark_camera as LC  # noqa: E402

EYE_AIM_Z = 120.0        # the eye aims at a point this high above the car: from the top-down camera it reads as watching the car
LED_PITCH_M = 1.6        # LED dot spacing on the shell (stylised, readable at ~13 px/m)


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--cams", required=True); ap.add_argument("--landmarks", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--hc", type=float, default=400.0)
    ap.add_argument("--frames", default=None, help="a:b frame range (default: the visible frames)")
    ap.add_argument("--marker", default=None, help="X,Y: render only a ground cross (tracking test); pass as --marker=X,Y (negative X)")
    ap.add_argument("--res-pct", type=int, default=100)
    ap.add_argument("--style", choices=("face", "eyeball"), default="face", help="face = yellow emoji face (default), eyeball = LED eyeball")
    return ap.parse_args(argv)


def setup_scene(W, H, res_pct):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            sc.render.engine = eng; break
        except TypeError:
            continue
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, res_pct
    sc.render.film_transparent = True
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "Standard"
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (0, 0, 0)
    return sc


def make_camera(sc, cams, hc):
    intr = LC.blender_intrinsics(cams["cam_scale"], cams["width"], cams["height"], cams["cam_y_frac"], hc)
    cd = bpy.data.cameras.new("cam")
    cd.type, cd.sensor_fit, cd.sensor_width, cd.lens = "PERSP", intr["sensor_fit"], intr["sensor_w_mm"], intr["lens_mm"]
    cd.shift_x, cd.shift_y = intr["shift_x"], intr["shift_y"]
    cd.clip_start, cd.clip_end = 1.0, hc + 50.0
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    cam.rotation_euler = (0.0, 0.0, 0.0)          # looks down -Z, image up = +Y (north-up like the video)
    return cam


def emissive(name, rgb, strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (*rgb, 1); em.inputs[1].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0])
    return m


def make_marker(sc, x, y):
    m = emissive("marker", (1, 1, 1))
    for sx, sy in ((3.0, 0.4), (0.4, 3.0)):
        me = bpy.data.meshes.new("bar"); bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new("bar", me); ob.scale = (sx, sy, 0.02); ob.location = (x, y, 0.01)
        ob.data.materials.append(m); sc.collection.objects.link(ob)


def sphere_material(pivot):
    """LED eyeball: sclera / iris / pupil around the pivot's +X axis, LED dot grid, rim falloff, glossy shell."""
    m = bpy.data.materials.new("sphere_eye"); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1)
    bsdf.inputs["Roughness"].default_value = 0.28
    L.new(bsdf.outputs[0], out.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); tc.object = pivot
    nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; L.new(tc.outputs["Object"], nrm.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(nrm.outputs[0], sep.inputs[0])
    cos_t = sep.outputs["X"]                                           # cos(angle from the eye axis)
    # iris texture: radial streaks from noise on the (y, z) direction around the axis
    noise = N.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 9.0
    noise.inputs["Detail"].default_value = 6.0; L.new(nrm.outputs[0], noise.inputs["Vector"])
    iris = N.new("ShaderNodeValToRGB"); L.new(noise.outputs["Fac"], iris.inputs[0])
    iris.color_ramp.elements[0].color = (0.02, 0.18, 0.55, 1); iris.color_ramp.elements[1].color = (0.35, 0.75, 1.0, 1)
    # veins on the sclera
    vn = N.new("ShaderNodeTexNoise"); vn.inputs["Scale"].default_value = 4.0; vn.inputs["Detail"].default_value = 12.0
    L.new(nrm.outputs[0], vn.inputs["Vector"])
    vd = N.new("ShaderNodeMath"); vd.operation = "SUBTRACT"; vd.inputs[1].default_value = 0.5
    L.new(vn.outputs["Fac"], vd.inputs[0])
    va = N.new("ShaderNodeMath"); va.operation = "ABSOLUTE"; L.new(vd.outputs[0], va.inputs[0])
    vr = N.new("ShaderNodeValToRGB"); L.new(va.outputs[0], vr.inputs[0])     # thin veins at the noise mid-level
    vr.color_ramp.elements[0].position = 0.006; vr.color_ramp.elements[0].color = (0.70, 0.07, 0.05, 1)
    vr.color_ramp.elements[1].position = 0.018; vr.color_ramp.elements[1].color = (0.96, 0.94, 0.92, 1)
    # zones by angle: sclera (veins) -> dark limbal ring -> iris -> pupil
    zone = N.new("ShaderNodeValToRGB"); zone.color_ramp.interpolation = "CONSTANT"; L.new(cos_t, zone.inputs[0])
    els = zone.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0, 0, 0, 1)                 # sclera mask = black (0)
    els[1].position, els[1].color = 0.915, (0.33, 0.33, 0.33, 1)      # limbal ring
    for pos, val in ((0.93, 0.66), (0.985, 1.0)):                     # iris / pupil
        e = els.new(pos); e.color = (val, val, val, 1)
    z = N.new("ShaderNodeSeparateColor"); L.new(zone.outputs["Color"], z.inputs[0])
    zv = z.outputs[0]

    def mix(fac_node_out, a, b):
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"
        L.new(fac_node_out, mx.inputs["Factor"]); L.new(a, mx.inputs[6]); L.new(b, mx.inputs[7]); return mx.outputs[2]

    def step(lo):
        g = N.new("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = lo
        L.new(zv, g.inputs[0]); return g.outputs[0]
    ring = N.new("ShaderNodeRGB"); ring.outputs[0].default_value = (0.01, 0.02, 0.05, 1)
    pupil = N.new("ShaderNodeRGB"); pupil.outputs[0].default_value = (0.0, 0.0, 0.0, 1)
    c = mix(step(0.2), vr.outputs["Color"], ring.outputs[0])
    c = mix(step(0.5), c, iris.outputs["Color"])
    c = mix(step(0.9), c, pupil.outputs[0])
    # LED dot grid on the shell (object-space voronoi, pitch in metres)
    sph_tc = N.new("ShaderNodeTexCoord")
    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 1.0 / LED_PITCH_M
    L.new(sph_tc.outputs["Object"], vor.inputs["Vector"])
    dot = N.new("ShaderNodeMapRange"); dot.inputs["From Min"].default_value = 0.42; dot.inputs["From Max"].default_value = 0.18
    dot.inputs["To Min"].default_value = 0.25; dot.inputs["To Max"].default_value = 1.0; dot.clamp = True
    L.new(vor.outputs["Distance"], dot.inputs["Value"])
    # rim falloff so the ball reads as round from above
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    rim = N.new("ShaderNodeMath"); rim.operation = "SUBTRACT"; rim.inputs[0].default_value = 1.0
    L.new(lw.outputs["Facing"], rim.inputs[1])
    rimp = N.new("ShaderNodeMath"); rimp.operation = "POWER"; rimp.inputs[1].default_value = 0.6
    L.new(rim.outputs[0], rimp.inputs[0])
    k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(dot.outputs[0], k.inputs[0]); L.new(rimp.outputs[0], k.inputs[1])
    em = N.new("ShaderNodeVectorMath"); em.operation = "SCALE"; L.new(c, em.inputs[0]); L.new(k.outputs[0], em.inputs["Scale"])
    L.new(em.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 2.2
    return m


def face_material(pivot, tex_path):
    """Yellow emoji face (blender/make_face_texture.py) wrapped lat-long around the pivot's +X axis, LED dots, rim falloff."""
    m = bpy.data.materials.new("sphere_face"); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    bsdf = N.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.02, 0.02, 0.025, 1)
    bsdf.inputs["Roughness"].default_value = 0.28
    L.new(bsdf.outputs[0], out.inputs[0])
    tc = N.new("ShaderNodeTexCoord"); tc.object = pivot
    nrm = N.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"; L.new(tc.outputs["Object"], nrm.inputs[0])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(nrm.outputs[0], sep.inputs[0])

    def op(name, a, b=None, val=None):
        n = N.new("ShaderNodeMath"); n.operation = name
        L.new(a, n.inputs[0])
        if b is not None: L.new(b, n.inputs[1])
        if val is not None: n.inputs[1].default_value = val
        return n.outputs[0]
    lon = op("ARCTAN2", sep.outputs["Y"], sep.outputs["X"])             # around the face axis, 0 = face centre
    lat = op("ARCSINE", sep.outputs["Z"])
    u = op("ADD", op("DIVIDE", lon, val=2 * math.pi), val=0.5)
    v = op("ADD", op("DIVIDE", lat, val=math.pi), val=0.5)
    uv = N.new("ShaderNodeCombineXYZ"); L.new(u, uv.inputs[0]); L.new(v, uv.inputs[1])
    img = N.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(tex_path); img.interpolation = "Cubic"
    img.extension = "EXTEND"; L.new(uv.outputs[0], img.inputs["Vector"])
    sph_tc = N.new("ShaderNodeTexCoord")
    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 1.0 / LED_PITCH_M
    L.new(sph_tc.outputs["Object"], vor.inputs["Vector"])
    dot = N.new("ShaderNodeMapRange"); dot.inputs["From Min"].default_value = 0.42; dot.inputs["From Max"].default_value = 0.18
    dot.inputs["To Min"].default_value = 0.72; dot.inputs["To Max"].default_value = 1.0; dot.clamp = True   # subtle LEDs
    L.new(vor.outputs["Distance"], dot.inputs["Value"])
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    rim = N.new("ShaderNodeMath"); rim.operation = "SUBTRACT"; rim.inputs[0].default_value = 1.0
    L.new(lw.outputs["Facing"], rim.inputs[1])
    k = op("MULTIPLY", dot.outputs[0], op("POWER", rim.outputs[0], val=0.5))
    em = N.new("ShaderNodeVectorMath"); em.operation = "SCALE"; L.new(img.outputs["Color"], em.inputs[0])
    L.new(k, em.inputs["Scale"])
    L.new(em.outputs[0], bsdf.inputs["Emission Color"]); bsdf.inputs["Emission Strength"].default_value = 1.7
    bsdf.inputs["Roughness"].default_value = 0.6; bsdf.inputs["Specular IOR Level"].default_value = 0.15   # LED screen, no hotspot
    return m


def make_sphere(sc, spec, style="face"):
    r = spec["diameter_m"] / 2.0
    zc = spec["height_m"] - r
    me = bpy.data.meshes.new("sphere"); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=128, v_segments=64, radius=r)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, zc))
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("sphere", me); ob.location = (spec["x"], spec["y"], 0.0); sc.collection.objects.link(ob)
    pivot = bpy.data.objects.new("eye_pivot", None); pivot.location = (spec["x"], spec["y"], zc)
    sc.collection.objects.link(pivot)
    tex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sphere_face.png")
    ob.data.materials.append(face_material(pivot, tex) if style == "face" else sphere_material(pivot))
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sun.data.energy = 3.0
    sun.rotation_euler = (math.radians(35), 0.0, math.radians(-40)); sc.collection.objects.link(sun)
    return ob, pivot


def main():
    a = parse()
    cams = json.load(open(a.cams)); lm = json.load(open(a.landmarks))["sphere"]
    if "_mirror_outline" in cams.get("outline", ""):
        raise SystemExit("camera export is from the mirrored sim frame; re-export with the real outline")
    assert a.hc > lm["height_m"], "camera height must exceed the landmark"
    sc = setup_scene(cams["width"], cams["height"], a.res_pct)
    cam = make_camera(sc, cams, a.hc)
    pivot = None
    if a.marker:
        mx, my = (float(v) for v in a.marker.split(","))
        make_marker(sc, mx, my)
    else:
        _, pivot = make_sphere(sc, lm, a.style)
    if a.frames:
        f0, f1 = (int(v) for v in a.frames.split(":")); frames = list(range(f0, min(f1, cams["total_frames"])))
    else:
        r = lm["diameter_m"] / 2.0
        frames = LC.visible_frames(cams, (lm["x"], lm["y"]), r, lm["height_m"], a.hc)
    a.out = os.path.abspath(a.out)                 # Blender resolves relative render paths differently
    os.makedirs(a.out, exist_ok=True)
    yaw = 0.0
    print(f"[landmark] {len(frames)} frames to render", flush=True)
    for i, f in enumerate(frames):
        cx, cy = cams["frames"][f]
        cam.location = (cx, cy, a.hc)
        if pivot is not None:
            yaw = LC.eye_yaw((lm["x"], lm["y"]), (cx, cy), yaw)
            el = math.atan2(EYE_AIM_Z - (lm["height_m"] - lm["diameter_m"] / 2.0), math.hypot(cx - lm["x"], cy - lm["y"]))
            ax = Vector((math.cos(el) * math.cos(yaw), math.cos(el) * math.sin(yaw), math.sin(el)))  # face axis
            up = Vector((0.0, 0.0, 1.0))            # face upright for the street (top = sky): seen from above, forehead -> disc centre
            zz = up - up.dot(ax) * ax
            zz = zz.normalized() if zz.length > 1e-6 else Vector((0.0, 0.0, 1.0))
            m = Matrix((ax, zz.cross(ax), zz)).transposed().to_4x4(); m.translation = pivot.location
            pivot.matrix_world = m
        sc.render.filepath = os.path.join(a.out, f"frame_{f:05d}.png")
        bpy.ops.render.render(write_still=True)
        if i % 25 == 0:
            print(f"[landmark] {i + 1}/{len(frames)} (frame {f})", flush=True)
    json.dump(dict(frames=frames, hc=a.hc, fps=cams["fps"], total_frames=cams["total_frames"]),
              open(os.path.join(a.out, "manifest.json"), "w"))
    print(f"[landmark] done -> {a.out}", flush=True)


main()
