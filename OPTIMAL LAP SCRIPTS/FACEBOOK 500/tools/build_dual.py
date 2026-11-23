"""One-command build of a 'legend Q lap vs real 2026 Q pole' dual video (Facebook 500 series).
Every step is cached in OUTDIR (delete nothing; re-run resumes). Steps:
  1. find each driver's lap in F1IH laps (closest to the official time), fetch car_data -> <tag>_q.csv
  2. S/F shift: shipped raceline re-started where the sim speed trace best correlates with the real traces
  3. centreline base + init knots (LAP COMPARISON/austin/_centre_base.py)
  4. per-car era2017 model fit (fit_car.py) -> per-car apex-touch optimiser line (sao_paulo _opt_line_2018.py), in parallel
  5. check_lines.py, write CRLF .bat, render with cache/era2017/dual_lap_video_v3.py
python build_dual.py --outdir 02_silverstone --track british_grand_prix --name Silverstone --rho 1.18
   --a "2020|British Grand Prix|Qualifying,44,84.303,HAMILTON 2020 · RECORD,2020,746"
   --b "2026|British Grand Prix|Qualifying,12,88.111,ANTONELLI 2026 · POLE,2026,768"  [--sigma 12] [--zoom 28]"""
import argparse, contextlib, io, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests
TOOLS = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(TOOLS))
PY = sys.executable; T = os.path.join(ROOT, "F1_Pipeline_Assets", "tracks")
B = "https://backend.f1insightshub.com/fastf1/"
def run(cmd, log=None):
    print(">", " ".join(os.path.basename(c) if os.path.isabs(c) else c for c in cmd[:3]), "...", flush=True)
    with open(log, "w") if log else contextlib.nullcontext() as f:
        r = subprocess.run(cmd, stdout=f or None, stderr=subprocess.STDOUT if f else None, text=True)
    if r.returncode: sys.exit(f"FAILED: {cmd} (see {log})")
ap = argparse.ArgumentParser()
ap.add_argument("--outdir", required=True); ap.add_argument("--track", required=True); ap.add_argument("--name", required=True)
ap.add_argument("--rho", type=float, required=True); ap.add_argument("--a", required=True); ap.add_argument("--b", required=True)
ap.add_argument("--sigma", type=float, default=12.0); ap.add_argument("--zoom", type=float, default=28.0)
ap.add_argument("--no-render", action="store_true")
a = ap.parse_args()
os.makedirs(a.outdir, exist_ok=True); os.chdir(a.outdir)
outline = os.path.join(T, a.track + "_outline.json"); shipped = os.path.join(T, a.track + "_raceline.json")
cars = []
for spec in (a.a, a.b):
    sk, drv, t, label, tag, mass = spec.split(","); cars.append(dict(sk=sk, drv=int(drv), t=float(t), label=label, tag=tag, mass=float(mass), pre=f"{tag}_{drv}"))
# 1. traces
for c in cars:
    if not os.path.exists(c["pre"] + "_q.csv"):
        laps = requests.get(B + "laps", params=dict(session_key=c["sk"], driver_number=c["drv"]), timeout=90).json()
        lp = min((l for l in laps if l.get("lap_duration")), key=lambda l: abs(l["lap_duration"] - c["t"]))
        if abs(lp["lap_duration"] - c["t"]) > 0.01: sys.exit(f"no lap matching {c['t']} for {c['sk']} #{c['drv']} (closest {lp['lap_duration']})")
        run([PY, os.path.join(TOOLS, "fetch_trace.py"), c["sk"], str(c["drv"]), str(int(lp["lap_number"])), str(c["t"]), c["pre"]])
# 2. S/F shift
if not os.path.exists("line26_sf_rl.json"):
    sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "cache", "era2017")); import sim_2017_car as C
    R = np.array(json.load(open(shipped))["raceline"]); car = dict(json.load(open(os.path.join(ROOT, "cache", "era2017", "sepang_2017_report.json")))["car_untrimmed"], mass=760, rho=a.rho)
    with contextlib.redirect_stdout(io.StringIO()): r = C.simulate(R[:, :2], car, [], smooth=True)
    g = np.linspace(0, 1, 2000, endpoint=False); sv = np.interp(g, np.linspace(0, 1, len(r["v"]), endpoint=False), r["v"])
    score = np.zeros(2000)
    for c in cars:
        q = np.genfromtxt(c["pre"] + "_q.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")
        rv = np.interp(g, q["distance"] / q["distance"][-1], q["speed"])
        score += [np.corrcoef(np.roll(sv, -k), rv)[0, 1] for k in range(2000)]
    k = int(score.argmax()); frac = k / 2000
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R[:, :2], axis=0), axis=1))]; j = int(np.argmin(abs(s - frac * s[-1])))
    print(f"S/F shift {frac:.4f} lap (idx {j}/{len(R)}), mean corr {score[k]/len(cars):.3f}")
    json.dump({"raceline": np.roll(R, -j, 0).tolist(), "note": f"shipped line re-started at real S/F (shift {frac:.4f})"}, open("line26_sf_rl.json", "w"))
# 3. base
if not os.path.exists("cbase.json"):
    R = np.array(json.load(open("line26_sf_rl.json"))["raceline"])[:, :2]; L = np.linalg.norm(np.diff(R, axis=0), axis=1).sum()
    run([PY, os.path.join(ROOT, "LAP COMPARISON", "austin", "_centre_base.py"), outline, "line26_sf_rl.json", "cbase.json", "cknots.npy",
         "--sigma-m", str(a.sigma), "--n", str(int(L / 1.5)), "--every", "12"], "base.log")
    print(open("base.log").read().strip().splitlines()[-1])
# 4. cars + lines
def car_line(c):
    cj = f"car_{c['pre']}.json"
    if not os.path.exists(cj):
        run([PY, os.path.join(TOOLS, "fit_car.py"), c["pre"], "line26_sf_rl.json", str(c["mass"]), str(a.rho), str(c["t"]), cj], f"fit_{c['pre']}.log")
    if not os.path.exists(f"line_{c['pre']}_rl.json"):
        run([PY, os.path.join(ROOT, "LAP COMPARISON", "sao_paulo_2018_vs_2026", "_opt_line_2018.py"), "--base", "cbase.json", "--outline", outline,
             "--car", cj, "--init-knots", "cknots.npy", "--apex-knots", "cknots.npy", "--apex-w", "1.5", "--margin", "0.3",
             "--steps", "1,0.5,0.25", "--max-sweeps", "12", "--workers", "6", "--out", f"line_{c['pre']}"], f"opt_{c['pre']}.log")
    fit = [l for l in open(f"fit_{c['pre']}.log") if l.startswith(("it3", "speed"))]
    opt = [l for l in open(f"opt_{c['pre']}.log") if "apex gaps" in l or "done" in l]
    return c["pre"] + ": " + " | ".join(x.strip() for x in fit + opt)
with ThreadPoolExecutor(2) as ex: print("\n".join(ex.map(car_line, cars)))
A, Bc = cars
run([PY, os.path.join(TOOLS, "check_lines.py"), outline, f"line_{A['pre']}_rl.json", f"line_{Bc['pre']}_rl.json", "check_lines.png", A["label"], Bc["label"]], "check.log")
print(open("check.log").read())
# 5. bat + render
slug = f"{a.name.lower().replace(' ', '_')}_{A['tag']}_vs_{Bc['tag']}"
bat = [ "@echo off", "chcp 65001 >nul",
  f"rem {a.name}: {A['label']} {A['t']} ({A['sk']}) vs {Bc['label']} {Bc['t']} ({Bc['sk']}). Real F1IH traces, own lines. Built by tools/build_dual.py.",
  r'set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"', 'set "H=%~dp0"', 'set "ROOT=%~dp0..\\..\\"', 'set "T=%ROOT%F1_Pipeline_Assets\\tracks"',
  f'"%PYTHON%" "%ROOT%cache\\era2017\\dual_lap_video_v3.py" --outline "%T%\\{a.track}_outline.json" --a-csv "%H%{A["pre"]}_q.csv" --a-raceline "%H%line_{A["pre"]}_rl.json" '
  f'--a-lap {A["t"]} --a-label "{A["label"]}" --a-tag {A["tag"]} --b-csv "%H%{Bc["pre"]}_q.csv" --b-raceline "%H%line_{Bc["pre"]}_rl.json" --b-lap {Bc["t"]} '
  f'--b-label "{Bc["label"]}" --b-tag {Bc["tag"]} --title "{A["tag"]} vs {Bc["tag"]}" --track-name "{a.name}" --zoom {a.zoom:g} --out "%H%{slug}.mp4" %*']
open(f"make_{slug}.bat", "w", encoding="utf-8", newline="\r\n").write("\n".join(bat) + "\n")
if not a.no_render:
    run(["cmd", "/c", os.path.abspath(f"make_{slug}.bat")], "render.log")
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{slug}.mp4"], capture_output=True, text=True).stdout.strip()
    for t in (3, float(dur) * 0.5, float(dur) - 1):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.1f}", "-i", f"{slug}.mp4", "-frames:v", "1", "-vf", "scale=540:-1", f"f_{int(t)}.png"])
    print(f"RENDERED {os.path.abspath(slug)}.mp4  {dur} s")
