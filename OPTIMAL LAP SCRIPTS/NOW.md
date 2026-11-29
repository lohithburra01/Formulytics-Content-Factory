# >>> QATAR 2026 Q TOP-5 LAP COMPARISON (2026-11-29) - RENDERED, awaiting user review <<<
- LAP COMPARISON/make_qatar_2026_q_top5.bat -> qatar_grand_prix_2026_q_top5.mp4 (RUS 1:21.695, ANT, NOR, PIA, VER; 2529 fr, zoom 32, rings inward).
  Script optimal_x_quali_topn.py (--lines map, --shared-line). Lines: RUS/ANT/NOR/VER_manual in lines/qatar_grand_prix/per_driver, PIA = shipped line.
  Recipe F1_Pipeline_Assets/tracks/qatar_grand_prix_lapcomp.json (new). Shared-rail version: make_qatar_2026_q_top5_shared_line.bat. NOT committed.

# >>> MOTOGP vs F1 LUSAIL "SECTION CHASE" (2026-11-27) - DONE, awaiting user feedback <<<
- STATUS 2026-11-27 end: video motogp_vs_f1_qatar_2026.mp4 rendered on optimiser bike line bike_v2_rl.json (user's pick). Nothing open
  unless user asks for changes. Do NOT seed/use the F1 line for the bike; do not invent new search methods without asking.
- GIT: all work committed in team repo (16 topic commits) and synced to personal repo main = 274093ac (last synced team commit cbf10747).
  Uncommitted on purpose: videos, caches, render frames, Panigale/Red Bull PNGs, cache/motogp/_opt_line_bike_v3g.py (never ran).
- DONE: motogp_vs_f1_qatar_2026.mp4 (2459 fr, 82 s). CAR_PNG=Screenshot_2026-11-27_163606-removebg-preview.png, BIKE_PNG=2025-12-17_Panigale-V4-MM93-MY26-Model-Menu-780x430.png (repo root). Check strip cache/motogp/final_strip.png. Awaiting user review.
- 2026-11-27 LATE: user rejected the real-curvature bike line (sat in the centre 83% of the lap). Final video RE-RENDERED on the
  earlier optimiser bike line cache/motogp/bike_v2_rl.json (user's choice, "similar to F1"): _export_real_bike.py bike_v2_rl.json (now takes
  the line as argv) -> tracks/qatar_motogp_raceline.json. Backups: cache/motogp/backup_* (real2 line/csv/video). Frames: final_strip_v2line.png.
  Side work (unused): bike_model.py + _fit_bike_model.py (uniform params from onboard, roll-rate limit), _opt_line_bike_v3.py, _mincurv_init.py;
  from the centreline the coordinate optimiser stalls near the centre with this bike model (bike_v3/v3norr/v4). User: NEVER seed/use the F1 line for the bike.
- RENDER: set CAR_PNG=... & set BIKE_PNG=... & make_motogp_vs_f1_qatar.bat -> motogp_vs_f1_qatar_2026.mp4
  (set FRAMES=150,225 for stills only -> cache/motogp/chase_fNNNNN.png). Verified end to end with placeholders.
- Spec (user-approved): follow ONLY the F1 car (Qatar optimal, label 1:20.362); bike re-spawns level before each F1 braking
  zone (sections 0,880,1450,1950,2300,2700,3450,3950,4600 m; fade-in 0.4 s); NO captions/gap; v3 look; PNG photos above
  the HUD columns (PHOTO_CY 915, 220x110). Labels "MOTOGP · BEZZECCHI" / "F1 2026 · OPTIMAL" (UTF-8 batch + chcp 65001).
- BIKE = REAL: BEZ 2026 Q pole 1:50.028 official free onboard (pulselive JSON -> DASH, cache/motogp/dl_onboard/). HUD speed+lean
  read by glyph templates (_hud_extract/_hud_read/_hud_clean -> bike_pole_trace.csv). In the video the bike MOVES ON HIS REAL
  speed/time (_export_real_bike.py -> exports/motogp_bez_2026_lusail_real.csv) along a line fitted to his REAL curvature
  g*tan(lean)/v^2 (_real_curvature.py, lean at face value D=0; _opt_line_bike_real.py from centreline, every 8, smooth 0.0005
  -> bike_real2_rl.json -> tracks/qatar_motogp_raceline.json; 5377 m vs official 5380). Lines PNG cache/motogp/lines_f1_vs_bike_v3.png:
  2.8 m mean / 10.6 m max from the F1 line (user insisted lines must differ - v1 optimiser line was ~identical, rejected).
  T1/T6/T16 can't reach the real 23-48 m apex radii inside the SVG road (stop at 52-58 m).
- Physics model (validation only now): cache/motogp/bike_sim.py QSS g-g-v; on the real line, uniform grip, P/m pinned 970 W/kg:
  110.85 s, corr 0.979. Older optimiser-line artefacts (bike_opt_v1, *_FINAL.json, AY_MAP fits) kept, not used.

# >>> QATAR / LUSAIL 2026 (2026-11-27, pre-FP1) <<<
- make_qatar_2026_lap.bat -> qatar_grand_prix_2026_optimal_lap.mp4 (zoom 28, label 80.362 (user: sim 79.935 too fast vs 2025 record 79.387; x1.0123 Mexico real ratio; backup cache/qatar/optimal_lap_label79935_backup.mp4), no elevation panel). Review: cache/qatar/line_v1.png, speed_v1.png.
- SVG Lusail_International_Circuit_2023.svg: user said road path is named "maintrack" but the saved file has no such id -> road = black stroke-10 path2406
  (parse copy cache/qatar/lusail_parse.svg, 2.4 seg/turn MARGINAL). Chrome headless render cache/qatar/svg_render.png shows flag + arrow: S/F on bottom straight, CLOCKWISE (no mirror).
  S/F rolled to flag: cache/qatar/_place_sf.py. Registry key "qatar" added.
- Ref 2025 Q pole PIA 79.387 via F1IH (OpenF1 live-locked; cache/qatar/_fetch_ref_f1ih.py <year> <session>). 2026 FP1 had no laps yet at build time.
- Line = apex-touch optimiser on centreline base (gaps <=0.38 m, 0 off-track). Knobs refit on line: cda 0.627 cl 4.85 rho 1.2238 + SUPERCLIP_MEASURED + MU_LONG 2.1 + GRIP_MAP (12 corners within 1 km/h of 2025 x transfer).
  Sim 79.935 = +0.55 s vs 2025 pole (just under the +0.8% band floor 80.02). Next: compare with real 2026 Q.

# >>> FACEBOOK 500 SERIES (2026-11-23) <<<
- Plan + table + per-video log: FACEBOOK 500/PLAN.md, FACEBOOK 500/table/TABLE.md. $500 payout: >=6 videos >=1 min w/ 50k views by ~11-30.
- 9 videos BUILT + committed (legend Q lap vs REAL 2026 Q pole, own lines): Monaco(NOR25), Silverstone, Spa, Hungary, Austria, Monza, Canada, Zandvoort, Catalunya.
- One command per new video: FACEBOOK 500/tools/build_dual.py (see docstring). Next: user posts; extra candidates in PLAN.md.

# >>> LAS VEGAS 2026 + 3D SPHERE (2026-11-19/20) <<<
- 2026-11-21: optimal-lap label changed to 1:32.684 (label only; backup cache/vegas/optimal_lap_label91125_backup.mp4). Real Q: ANT 1:33.893, VER 1:34.151.
- 2026-11-21 LAP COMPARISON ANT vs VER Q rendered WITH Sphere + per-driver lines: LAP COMPARISON/las_vegas_grand_prix_2026_q_ANT_vs_VER.mp4 (2824 fr, zoom 40; old = _v1.mp4).
  Fixed hifi_delta_v2.py (_drivers self-recursion + F1IH car_data call on OpenF1 sessions, both from the 11-07 F1IH fallback edit).
  New recipe F1_Pipeline_Assets/tracks/las_vegas_grand_prix_lapcomp.json (exact v2 optimiser cmd + env). optimal_x_quali.py: --export-camera / --landmark-frames (camera = P1 car).
  Steps: --export-camera cache/vegas/lapcomp_cam.json -> blender landmark_render.py --out cache/vegas/lapcomp_sphere_frames -> --landmark-frames. NOT committed.
- RENDERED v2 2026-11-20: las_vegas_grand_prix_2026_optimal_lap.mp4 (2733 fr, 91.1 s, zoom 28, label 1:31.125 = sim, NO elevation panel). make_vegas_2026_lap.bat.
  Line v2 = apex-touch optimiser (cache/bahrain/_opt_line_2026.py --apex-w 1.5 --margin 0.3) on smoothed centreline base (austin/_centre_base.py sigma 14),
  apex gaps 1.3-2 m -> 0.5-0.8 m, Rmin 18.5, GRIP_MAP refit (_fit_grip_map_v2.py). v1 files backed up cache/vegas/*_v1_backup. User approved.
- SVG 2023_Las_Vegas_street_circuit.svg draws the loop TWICE -> parse copy cache/vegas/vegas_parse.svg (loop 1). 6201 m, 15 m wide, R>=9, ANTICLOCKWISE (mirrored sim).
  S/F + direction from 2024 Q position SHAPE fit (cache/vegas/_sf_procrustes.py, rms 33 m) - seconds, not 4 full sims.
- Ref = DRY 2024 Q RUS 1:32.312 (2025 Q wet). Autofit degenerate (CL->3.0 floor, no hs corners) -> overridden cda 0.641 cl 4.2 + GRIP_MAP. Sim 92.379 ~ transfer predicts ~95.1: likely fast.
  2026 FP1/FP2 WET (FP2 best RUS 1:47.272) -> no dry check. Q real result not yet compared.
- 3D Sphere: landmark_camera.py (perspective cam, z=0 == w2s, tracking <0.05 px), blender/landmark_render.py (Blender 4.5, --style face|eyeball, face tex blender/make_face_texture.py),
  landmark_overlay.py, raceline_video --export-camera/--landmark-frames. Sphere centre (-492.9,422.4) from SVG infield. Face = top-down physical (forehead to disc centre), aims 120 m above car.
  Tests: tests/test_landmark_*.py 18 pass. Spec/plan docs/superpowers/{specs,plans}/2026-11-20-vegas-sphere-3d*. NOT committed.
- OPEN (user said leave as is): at zoom 28 only a sliver of the 157 m ball shows; HUD overlaps it. Options: zoom-out in Sphere section / smaller Sphere. Next: 2 more Vegas landmarks.

# >>> SAO PAULO 2026 Q LAP COMPARISON NOR vs RUS (2026-11-07/08) <<<
- make_lap_comparison.bat (optimal_x_quali.py): BRAZIL / 2026 / Q / TOP2 / zoom 24. Q3: NOR 1:27.470 (lap 23) vs RUS 1:27.674 (lap 21). NOT RENDERED yet.
- PENDING USER CHOICE: no sao_paulo_grand_prix_lapcomp.json -> both cars share the shipped line. Option: build the recipe (per-car
  optimiser lines, like Austin) first, or render as-is.
- Fixes made (uncommitted): hifi_delta_v2.py = F1IH fallback for sessions/drivers/laps when OpenF1 401-locks (live-session
  lockout); quali_segments() splits Q1/Q2/Q3 by lap-start gaps (>4 min; trailing <=10 drivers = Q3, <=16 = Q2), ranking +
  lap pick = best lap of last segment reached (fixes Q2 lap 1:26.745 being picked for RUS); ISO8601 date parse (some samples
  lack fractional secs; also optimal_x_quali.py:68); optimal_lines.slug strips accents ('São Paulo' -> sao_paulo).
  F1IH fallback has NO race control -> deleted laps not excluded (warns). Backup: %TEMP%/hifi_delta_v2.py.bak.

# >>> SAO PAULO 2018 vs 2026 DUAL (2026-11-05) <<<
- RENDERED + COMMITTED 2026-11-07: sao_paulo_2018_vs_2026.mp4 (2184 frames, 72.8 s, final gap 3.49 s). Nothing pending; user has 'other ideas' next.
- User pick: HAMILTON 2018 POLE 1:07.281 (fastest lap ever at Interlagos) vs 2026 optimal 1:10.772 (gap 3.49 s).
- Folder LAP COMPARISON/sao_paulo_2018_vs_2026/, make_sao_paulo_2018_vs_2026.bat (CRLF!) -> sao_paulo_2018_vs_2026.mp4, zoom 20.
- HAM trace = F1IH car_data "2018|Brazilian Grand Prix|Qualifying" drv 44 lap 16 (raw 67.281 exactly). Car era2017 model mass 734,
  rho 1.1353, cda 1.645 cl 5.00 (corr 0.981 vs real). Own line h18 (centreline base s12 + apex-w 1.5, mirrored frame -> h18_real_rl.json):
  Rmin 20.4, 0 off-track, gap to 2026 line mean 0.83 / max 4.76 m (check_lines.png). 2026 CSV stretched 0.05% to 70.772.

# >>> SAO PAULO / INTERLAGOS 2026 (2026-11-05, pre-FP1, Mexico method) <<<
- RENDERED 2026-11-05: sao_paulo_grand_prix_2026_optimal_lap.mp4 (70.77 s, zoom 20, tagline "ON A DRY TRACK"). Next: viral era dual - options HAM 2018 1:07.281 (all-time fastest), VER 2023 1:10.727 (storm pole, OpenF1 9304 lap 17), VER 2019 1:07.508, HAM 2016 1:10.736 (no telemetry).
- Batch make_sao_paulo_2026_lap.bat (env LABEL overrides video label; default 70.772 = sim). User APPROVED line+speed 2026-11-05, zoom 20 (frame cache/brazil/frame_z20.png), label = sim 70.772. Mexico real 2026 Q = 76.514 (HAM) vs our sim 76.758 (+0.24 s). Review pics:
  cache/brazil/line_v2.png + speed_v2.png (+ preview_6s.mp4 / frame_preview.png).
- SVG = user's Autodromo_Jose_Carlos_Pace...svg (GOOD 4.5 seg/turn), copy cache/brazil/interlagos.svg, 4309 m, 13 m, R>=9.
- ANTICLOCKWISE: sim on F1_Pipeline_Assets/tracks/sao_paulo_grand_prix_mirror_outline.json, un-mirror via cache/_singapore_prep.py
  (probe cache/brazil/dir_*: mirrored corr 0.97-0.98 vs as-drawn 0.61). Registry key "brazil" (mirror outline).
- 2025 Q pole NOR 69.511 (ref CSV reference_2025_brazil_q.csv). Predict band 70.36-73.69. Autofit cda 0.643 cl 4.458 rho 1.1353,
  SUPERCLIP_MEASURED=1, MU_LONG 2.1 (decel 1.01x), GRIP_MAP fitted (cache/brazil/grip_map_fit.json, 0.90-1.27). Sim 70.772, corr 0.988.
- Line frozen: cache/brazil/line_v2_rl.json (mirrored frame). 1 pt 8 cm over outer edge (kerb). Elevation z-only span 42.4 m.

# >>> MEXICO 2018 vs 2026 DUAL (2026-10-30) <<<
- Viral pick: RICCIARDO 2018 POLE 1:14.759 (all-time fastest lap at Mexico, his last F1 pole) vs 2026 OPTIMAL LAP at user label 1:17.265.
- Folder LAP COMPARISON/mexico_2018_vs_2026/ ; run make_mexico_2018_vs_2026.bat -> mexico_2018_vs_2026_record.mp4 (label "RICCIARDO 2018 · LAP RECORD"; first render mexico_2018_vs_2026.mp4 kept) (zoom 28, dual_lap_video_v3).
- RIC trace = F1IH backend car_data (2018|Mexican Grand Prix|Qualifying, driver 3, lap 14 = 74.759 exactly; F1 archive 401).
  Car = era2017 model, mass 734, rho 0.9824, cda 1.763 cl 3.963 (corr 0.972 vs real). Own line k18_rl.json (apex-w 1.5, gaps <=0.27 m,
  mean 0.24 m / max 2.0 m off 2026 line). 2026 CSV uniformly scaled 76.758 -> 77.265 (_scale_2026.py); shipped files untouched.

# >>> MEXICO CITY 2026 (2026-10-30, pre-FP1) <<<
- Video: mexico_city_grand_prix_2026_optimal_lap.mp4 (make_mexico_2026_lap.bat), zoom 28, elevation z-only. Label 1:17.265 (user), sim 76.758.
- Track: cache/mexico/Autódromo_Hermanos_Rodríguez_2015.svg (parse copy mexico_2015_parse.svg), 4304 m, 13 m wide, R>=9. Line user-approved.
- Car: cda 0.75 cl 4.6 rho 0.9824 + env ICE_DERATE 0.035, SUPERCLIP_MEASURED=1, MU_LONG 2.1, GRIP_MAP (cache/mexico/grip_map_fit.json).
- Review pics: cache/mexico/line_v2.svg, speed_v3.png, frame_preview.png. Tools: cache/mexico/_superclip_study.py, _brake_compare.py, _fit_grip_map.py, _review_plots.py.
- Next (optional): FP1 tonight 18:30 UTC -> verify only (clip on main straight, lap gap); user hypothesis 1.5-2 s slower than 2025.

# >>> AUSTIN LAP COMPARISON (2026-10-25) <<<
- Recipe F1_Pipeline_Assets/tracks/united_states_grand_prix_lapcomp.json (+ _lapcomp_outline/_mirror_outline/_raceline.json); work in LAP COMPARISON/austin/.
- User: old Austin lines had 2 'sharp forced pushes' to the apex (3.69 km, 4.20 km). ROOT CAUSE: optimiser offsets the line along the BASE
  line's normals; the base was tight (R~8 m) at those hairpins, so apex offsets pinched into needles (rounding the drawn kerb cusp alone
  made it WORSE, R 4.8 m). FIX: base = smoothed road centreline (_centre_base.py sigma 16, Rmin 13.8, seeded knots) + cusps rounded R10
  (_round_cusps.py). New ref line Rmin 15.1 m everywhere, spikes 0.03 (old 0.084), apex gaps <=0.23 m. Plot LAP COMPARISON/austin/check_ref2.png.
- Next: user approves plot -> make_lap_comparison.bat, United States Grand Prix / 2026 / Q / TOP2 (per-driver lines ~10 min each, then cached).
- 2026-10-25 DONE: LAP COMPARISON/united_states_grand_prix_2026_q_ANT_vs_VER.mp4 (TOP2 = official order ANT 1:34.035, VER 1:34.214; final +0.179 s;
  F1IH backend data, zoom 40). Per-driver lines cached (lines/united_states_grand_prix/per_driver ANT_fd40e3bd9f, VER_94e5a0e627): Rmin 15.0 m, same as ref.

# >>> PORTIMAO GT3 (2026-10-14) <<<
- 2026-10-15: ALL GT3 files moved to GT3/ (scripts+data GT3/portimao, assets/, videos/; bats in GT3/). Committed on
  f1hotlap_lohith_v2: 4438ebd renderer, 89d9b43 v1+car, 77bb580 real trace, bb0c427 v2 reshape, d9cf3b3 quali+elev. Pushed (GT3 only) to Optimal-Lap main b6116390.
- QUALI (2026-10-15, user Option A, ship this): GT3/portimao/videos/portimao_gt3_2026_optimal_lap_quali.mp4 (GT3/make_portimao_gt3_lap_quali.bat),
  zoom 28 (user rule). v2 car/line/track + tyre grip x1.112 (mu_lat 1.86) -> sim 1:39.850 < GT Open 2025 pole 1:39.966.
  + 3D elevation flyover version: GT3/portimao/videos/portimao_gt3_2026_optimal_lap_quali_elev.mp4 (same bat; z = 2021 FastF1 by lap fraction,
  GT3/portimao/assets/portimao_gt3real_elevation.json via GT3/portimao/_build_elevation.py). HUD 1:39.817.
  LATEST (user): zoom 25 + flyover 1.7x -> GT3/portimao/videos/portimao_gt3_2026_optimal_lap_quali_elev_z25.mp4 (new raceline_video.py
  flag --elev-scale, default 1.0 = other tracks unchanged).
- v2 = CURRENT: GT3/portimao/videos/portimao_gt3_2026_optimal_lap_v2.mp4 (GT3/make_portimao_gt3_lap_v2.bat). User rejected v1 (pattern-search +
  apex hack line, cl fitted to a GT Open lap time). v2 is built ONLY from the real AMG GT3 Evo onboard trace
  (GT3/portimao/real_amg_gt3_trackday.json, OCR'd): car = measured envelope (gt3_car_measured.json: 319 kW, CdA 1.09,
  mu_lat 1.67, cl 0.39, braking mu 1.42 + trail release, traction 0.85 g; _fit_envelope.py + _fit_power_runs.py), hills from
  2021 FastF1 z (sim_gt3_car.py slope term, GT3 file only), track SVG reshaped so the TUM engine line drives the real curvature
  g_lat*g/v^2 (reshape_track.py it 4). Sim 1:43.61 vs real ~1:43.0, speed RMSE 6.3 km/h (was 16.2), 0 off-track.
  Residuals: T1 -15 km/h, T5 hairpin +10. Anchored (shape-preserving) reshape plateaued at ~10 km/h (reshape_anchored.py).
  v1 files untouched. Next: same real-trace method for F1 lines (user: "even for f1"); Fri 16 Oct GTWC data.
- Rwanda 2030-V8 lap PARKED by user: only an oblique official render exists; top-right complex ambiguous
  (F1_Pipeline_Assets/tracks/rwanda_trace/). Spec: cache/rwanda_portimao_spec_2026-10-14.md.

# >>> LAP COMPARISON (2026-10-09) <<<
- New folder LAP COMPARISON/: user's LAPCOMP.IPYNB (delta engine + bake timing; NEVER tweak them) -> lap_compare_optimal.py
  = notebook delta engine/timing verbatim, drawn on the optimal-lap road (raceline_video helpers), each car on ITS OWN line.
- Singapore 2026 SQ VER 1:31.156 vs RUS 1:31.276: singapore_2026_sq_VER_vs_RUS.mp4 (zoom 28). VER = shipped v4b line;
  RUS = same optimiser re-run, setup cda .542 cl 4.19 margin 0.34 from k3w knots (singapore_sq/rus_d_real.json):
  lateral gap mean 0.10 m (1.0% of 10 m width), max 1.14 m, length -0.01%. Variants a/b/c in singapore_sq/ (b = 5 m off at one corner, rejected).

- 2026-10-10 CONSOLIDATED SCRIPT: LAP COMPARISON/optimal_x_quali.py (no dropdowns/DB json). SETTINGS block or CLI:
  --track (any FastF1 name) --year --session --drivers TOP2|"VER,RUS"|"VER 2026 SQ,HAM 2019 Q"; zoom 30 default.
  Duel HUD: centre gap counter (+s big, metres small) with P1 name left / P2 right, names slide-swap on lead change
  (0.5 m hysteresis); all text white; heatmap trails, P2 hue +10 deg. Old leaderboard gone. Faster lap = ref/P1.
  Output singapore_grand_prix_2026_sq_VER_vs_RUS.mp4 (old singapore_2026_sq_VER_vs_RUS.mp4 kept). Awaiting user's visual feedback.
  2026-10-10 v2 (user-approved look): zoom 40 default, white dot borders (team-colour ring rejected), HUD = dim GAP label,
  hero +0.023 s, thin dim red/green "+N METERS" (sign vs faster-lap car), dim P1/P2 over driver codes at +-250 px.
  make_lap_comparison.bat / plain run prompts Track/Year/Session/Drivers(TOP2)/Zoom(40). Video ..._VER_vs_RUS_v2.mp4.
  Offered, not done: dark fade behind HUD (road shows through), name-tag overlap when cars level.
  DATA-DRIVEN P2 LINE (2026-10-10, mockup only, NOT wired into the video yet): LAP COMPARISON/driver_lines.py.
  User: optimiser-variant lines look "fakely nudged". New P2 line = P1 line + per-corner lateral bumps (entry/apex/exit,
  +-2 m, inside P1's own wall margin) fitted so apex curvature gives the SAME lateral g at P2's real min speed and the
  turning centroid moves by the measured apex timing (measured from each driver's own braking point). Identical elsewhere.
  Singapore VER/RUS: 9/12 corners changed, gap mean 0.27 m max 3.25 m. mockups/lines_VER_vs_RUS.png. Awaiting approval.
  -> REJECTED by user ("much more fake", "not honest"). Replaced by LAP COMPARISON/character_lines.py: measure car character
  from real lap (RUS vs VER: top x0.995, corner min x1.010 = U-car), CdA/CL scaled (0.5674/4.4543), SAME optimiser + apex
  touch, 4 workers at BelowNormal priority (user: machine crashed, don't push it). Result: lines 0.00 m mean, 0.25 m max
  = physically identical. mockups/character_lines_VER_vs_RUS.png. Asked user how to proceed.
  USER METHOD (current): every driver gets his OWN optimiser line, params changed very slightly (character_lines.py
  per_driver_lines: CdA +-1.5%, CL +-2%, margin +-0.03; sign from data, cornering car = +CL/+CdA). Singapore: VER vs
  RUS gap mean 0.07 m, max 1.14 m, all apexes touched. mockups/per_driver_lines_VER_vs_RUS.png. WIRED into optimal_x_quali.py
  (2026-10-10). HOW TO RUN: double-click LAP COMPARISON/make_lap_comparison.bat -> prompts Track/Year/Session/Drivers/Zoom.
  Needs F1_Pipeline_Assets/tracks/<slug>_lapcomp.json (only Singapore has one) - write it when shipping each optimal lap.
  2026-10-20 DELTA ENGINE = exact F1InsightsHub port (from the DELTA RECREATION repo): LAP COMPARISON/hifi_delta_v2.py
  + f1ih_port.py, fed from FastF1 car data, reproduces their CSV exports exactly. One engine, no --delta-engine switch.
  Callers: lap_compare_optimal.calculate_hifi_delta (adapter: delta on ref dist by lap fraction; traces carry 'f1ih' =
  H.get_trace(session, drv, lap)), optimal_x_quali, delta_graph (plots the engine's 800-pt series), both notebooks.
  SIN Q VER/LEC: identical to delta_1.csv (final +0.054, -0.167..+0.188 s). delta_engine_v2.py / hifi_delta_v2_prev.py = old, unused.
  2026-10-20 VERIFIED: make_lap_comparison.bat video gap = new engine (frames -0.080/-0.106 s vs old -0.64/-0.74); vs delta_1.csv mean 0.5 ms,
  max 10 ms. Engine = COPIES of DELTA RECREATION files (f1ih_port identical; hifi_delta_v2 only import path differs) - re-copy if those change.
  Check plot: LAP COMPARISON/singapore_grand_prix_2026_q_VER_vs_LEC_delta_vs_csv.png (user said not needed).
  2026-10-25 F1 ARCHIVE 401: livetiming.formula1.com/static returns 401 since 2026-10-15 (FastF1 issue #978; fix = FastF1 3.9.0
  + F1 TV Access login, NOT set up). Cache f1_cache/2026/..United_States../2026-10-24_Qualifying is EMPTY (failed load).
  Engine now has get_trace_f1ih(year, gp, session_name, driver, lap_number=None) in hifi_delta_v2.py = F1IH backend car_data +
  OpenF1 laps, no FastF1. Same trace dict as get_trace -> calculate_delta. SIN Q VER/LEC = delta_1.csv exactly; US GP Q NOR vs VER
  Backend gives 500 for 'Race'. Deleted laps (track limits) are skipped via OpenF1 race_control (OpenF1 /laps doesn't flag them).
  2026-10-25 SWITCHED: optimal_x_quali.py data section (load_session/clean_trace/top_n) + lap_compare_optimal main now use
  the F1IH backend (car_data has 'distance') + OpenF1; no FastF1. delta_graph/driver_lines/character_lines follow via load_traces.
  Session codes Q/SQ/R/S/FP1-3 map to OpenF1 names; track = country/city/GP name. Singapore Q vs old FastF1 traces: same lap
  times, dist end, gates within 0.6 m, speed by lap fraction mean 0.05 km/h, delta +0.054, same character signs (cached lines reused);
  ~345 samples per lap instead of ~680 (car data only, FastF1 merged car+pos). US GP Q TOP2 = ANT 94.035 vs LEC 94.198
  (LEC's Q2 lap), final +0.163 s. Preview video + delta_graph run OK. Notebooks + _template_baker.py still use FastF1 (untouched).

# >>> CURRENT STATE (2026-10-09, engine2) <<<
- PAPER SEARCH (2026-10-09): only 2026 car-model papers found: Saxena (BITS Pilani, SSRN 7045379, code zenodo 10.5281/
  zenodo.22261052, github i4mGr0ot/F1-Aero-ERS-Joint-Optimization) - 4 tracks, grip re-fitted PER TRACK to hit pole
  (calibrated_hifi_2026.json mu_eff 1.76-2.30); un-fitted traces RMS 27-60 km/h. Waterloo arXiv 2608.27707 = solver
  benchmark using TUM 2019 car scaled to 400/350 kW. SAE 2026-01-0268 (Oxford Brookes, GT-Suite, paywalled) not read.
  TUM laptime-simulation cloned cache/ext/tum_laptimesim (F1_Shanghai.ini = 2019 car).
- RSS 2026 CAR (user: "just use it"): Race Sim Studio 'Formula Hybrid X 2026' Assetto Corsa data from github VOID4age
  (cache/ext/void4age, RSS copyright files; user accepted). cache/rss2026/rss_car.py reads every value from the files;
  sim_rss2026.py = sim_2026_lap.py (untouched) with car patched in memory, run on the 9 shipped racelines.
  RESULT (score_rss.py, rss_vs_real.png): median |lap err| 3.71 s (ALL too fast, Monza -9.6, Silverstone -8.2),
  RMSE 28.4 km/h vs old engine 1.31 s / 21.5. Top speeds +15..40 km/h over real. RSS data dated Nov 2024 = pre-season guess.
- USER REJECTED ENGINE2 (and engine2-on-raceline): "do not use them at all", shapes unnatural. Do not use; keep files.
  Open issue: pattern hybrid under-shoots peak speeds (mean -5.9 km/h, 71% of peaks) - see memory feedback-no-engine2.
- ENGINE2 (in progress): cache/engine2/ = new regulation-faithful QSS engine (engine2.py). FIA PU regs verified from the
  FIA PDF (Issue 6): ERS-K 350 kW (5.4.6), propulsion P=1800-5v / override 7100-20v (5.4.7), 4 MJ SoC (5.4.8), 8.5-9 MJ
  harvest/lap (5.4.9), 3000 MJ/h fuel. 2026 Q energy by event: 9 MJ/250 kW superclip pre-Suzuka, 7 MJ/350 kW from Miami.
  Track = IDENTIFIED from the real 2025 Q lap (corner/trail-brake mask -> effective curvature, no SVG). 2025 car fit:
  fit25.json (RMSE 4-10 km/h). Energy policy = optimal-control cruise speed (singular arc) + per-straight raise
  (optimise_vcap2; line-crossing straight split). Data prefers deploy profile iii (250 kW): in-sample RMSE 14.9 vs 18.0/18.6.
  In-sample (PROFILE=iii POLICY=vcap2 TAG=_fade): median |lap err| 0.55 s, RMSE 14.4 km/h (fit26_all_vcap2_iii_fade.json).
  BLIND LOO DONE (fit26_loo_vcap2_iii_fade.json, loo_seq.log): median |lap err| 0.67 s, trace RMSE 14.8 km/h (12 tracks).
  Old shipped engine 1.31 s / 21.5; pattern hybrid 0.44 s / 11.6 -> engine2 beats old, NOT the hybrid. 50/50 ensemble 0.53/11.4.
  Engine2 car on our SVG racelines (variant_a.py, per-fold params): +3.92 s / 28.2 -> fitted car is tied to identified tracks.
  Proof page: https://claude.ai/artifact/LSKkNHbGAwBPV1w6bFktxQ (cache/engine2/engine2_proof.html, build_page.py).
  Baselines to beat (same harness): old physics 1.31 s / 21.5 km/h; pattern hybrid 0.44 s / 11.8 km/h.
  Research: github.com/Mahdi-Kadiri/f1-2026-lap-energy-simulator (MIT, cloned cache/ext/kadiri) = best public 2026 model;
  its own validation 18-25 km/h RMSE. Sim-racing AC mods are closed/unvalidated.

# >>> CURRENT STATE (2026-09-30) - read this block first <<<
- PATTERN STUDY (2026-10-09): cache/hypo/README.md. 12 real 2025/2026 Q pairs -> universal patterns (energy
  clipping shape on straights, corner ratios, braking). HYBRID predictor (2025 pole x median growth +3.5%, ratio-field
  shape) beats our physics laps: LOO lap |err| 0.44 vs 1.31 s, trace RMSE 11.8 vs 21.4 km/h. Singapore prediction
  1:32.27 (p10-p90 1:30.85-1:33.01); FP1 trace within +-0.4 s of it. Next: use the hybrid as the weekend predictor
  (Austin, Mexico, Interlagos, Vegas, Lusail, Abu Dhabi all have 2025 Q data); retime videos to it.
- SINGAPORE v4 (2026-10-08, CURRENT): official-geometry track (map-matched path, FIA 4927 m, 10 m wide), street
  grip 0.723 (mechanical, measured on a 2025 car vs RUS real; env SG_MECH), apex line + T8-T9 wide entry (both cars) -> 2026 lap 1:33.01, gate 9/9, zoom 28.
  Dual video singapore_2025_vs_2026.mp4: RUS REAL telemetry on the official clock (sectors exact) on his 2025-car line.
  Batches: make_singapore_2026_lap.bat, make_singapore_2025_vs_2026.bat. Record: cache/singapore_2026.md (v1..v4).
  CCW track: sim on x-mirror (cache/_singapore_prep.py). v3 (SVG) backup: cache/singapore/v3_backup.
  OPEN: 2026 car loses 76% of its deficit under braking (real 11-27%) -> engine-wide braking/superclip task.
- The Baku 2026 work (09-24/25) was done by a GPT agent and is REJECTED by the user. Never use it.
  Its engine edits are quarantined in _quarantine_gpt_baku_2026-09-25/ (copies; never delete anything).
- Engine restored to committed HEAD + banking physics; proven bit-identical on Zandvoort.
  The Madring section below was a Codex-started run finished via cache/_madring_* scripts only.
- THIS WEEK: "Bahrain GP" is held at SEPANG (OpenF1: country Bahrain, circuit "Kuala Lumpur", FP1 2026-10-02).
  Sepang shipped pre-FP1 via the NO-REFERENCE method: see cache/sepang_2026_noref.md + make_sepang_2026_lap.bat.
  Video malaysian_grand_prix_2026_optimal_lap.mp4, lap 1:31.772 (T1 late-apex FITTED edit), zoom 18 (user: 0.6x of 30), no elevation (user OK).
  Sepang T1: late apex pulled onto the kerb (cache/_sepang_t1_apex.py, sim --raceline-in), 1:31.772.
  User tested "earlier inside" vs 2017 onboard; physics says +0.28..0.50 s slower -> KEEP current line.
- BAHRAIN (Sakhir) SHIPPED 2026-10-01: bahrain_grand_prix_2026_optimal_lap.mp4, lap 1:32.186 (+2.34 s vs
  2025 pole), zoom 18 + 3D elevation flyover (2025 Q z, span 16.4 m). make_bahrain_2026_lap.bat reproduces it.
  SVG = ..._Grand_Prix_Layout_with_DRS.svg; registry inset 1.2 (T10 drawn as a sharp V). Gate 8/9: GAIN
  median 30.5 > fixed 28 cap, justified by sim/real ratio 1.44 inside shipped 1.26-1.52. Full record:
  cache/bahrain_2026.md. New tools: cache/_corner_compare.py (SVG/geometry per-corner test),
  cache/_outline_local_smooth.py (one-corner road rebuild; tested, not used for Bahrain).
- SEPANG 2017 vs 2026 DUAL VIDEO (2026-10-01): sepang_2017_vs_2026.mp4 (make_sepang_2017_vs_2026.bat).
  2017 car recreated on the same engine (cache/era2017/: sim_2017_car.py imports sim_2026_lap, edits nothing).
  No 2017 telemetry exists (F1 archive starts 2018); car fitted to REAL 2018 Q telemetry on 6 tracks
  (_calibrate_2017_v2.py -> car_2017_fit_v2.json; fit plot fit_v2.png; corr 0.95-0.98, top+lap exact).
  Sepang untrimmed 1:29.23 (=2018 car), CL -5.6% -> 1:30.076 (HAM 2017 pole). Physics picks the SAME T1
  line for the 2017 car; onboard-style early-inside variants +0.2..0.4 s slower. 2026 files untouched.
- 2017 MIN-TIME LINE (2026-10-01, resumed after crash): cache/era2017/_opt_line_2017.py (+ --init-knots resume
  flag) -> opt2017_rl.json, log opt2017_resume.log, plot lines_2017_vs_2026.png. 2017 car 90.076 -> 87.933 s.
  BUT the 2026 car on the same line: 91.772 -> 89.421 s (-2.35 s), so the gain is NOT 2017-specific; it is the
  min-curvature-vs-min-time gap (or the optimiser exploiting the engine). All knobs were calibrated on min-curvature
  lines, so the line is NOT shipped and the dual video is unchanged. Decide at Sepang FP1 / via full backtest.
- 2017 LINE ON THE REAL ROAD (DONE 2026-10-01): sepang_2017_vs_2026_realroad.mp4 (make_sepang_2017_vs_2026_realroad.bat).
  User: T1 wrong - HAM 2017 pole attacks the INSIDE straight off the main straight (user approved the magenta T1 line).
  Road: SVG outline was 2-5 m off the real tarmac; rebuilt from Esri z19 satellite (cache/era2017/_sat_*.py,
  sepang_sat_outline.json, review crops sat/clean_*.png, true scale 1.0074). Root cause of wrong T1: the one-knot
  pattern-search optimiser was TRAPPED on the wide line; inside attack is 0.16 s faster with the SAME 2018-fitted car.
  _corner_basins.py tests inside/outside/current starts at all 15 corners: only T1 changed materially (T4 -0.019, T9 -0.007).
  2017: untrimmed 1:28.850, cl -8.0% -> 1:30.076 (sepang_2017_sat_*). g-g exponent option gg_p added to sim_2017_car
  (default 2 = unchanged, verified bit-identical) - not used.
  2026 on real road: builder line 1:32.001 (shipped old-road lap 1:31.772 untouched); inside T1 for 2026 = +0.10 s, rejected.
  NOTE: launching two ProcessPool optimisers at once in the background hangs them (workers die) - run sequentially.
- SEPANG 2017 vs 2026 v2 (CURRENT, 2026-10-01): sepang_2017_vs_2026_v2.mp4 (make_sepang_2017_vs_2026_v2.bat).
  User REJECTED the satellite road ("track looks very bad", edges bad) -> back to the SVG outline. Satellite work kept but unused.
  2026 = shipped 1:31.772 unchanged. 2017 = car UNCHANGED (cl 4.037) on min-time line, T1 inside, anti-zigzag
  (--smooth-w 0.006) -> 1:27.727; user chose "keep car" over re-trimming (would need cl -17%).
  Caveat told to user: car was calibrated on builder lines, so a min-time line is ~2.2 s faster than the real pole.
  Video style (user): --no-graph --white-text (all text white; DEPLOY/BRAKING/SUPERCLIP own colours, DRS green).
- SEPANG 2017 vs 2026 v3 (LATEST, 2026-10-01): sepang_2017_vs_2026_v3.mp4 (make_sepang_2017_vs_2026_v3.bat,
  renderer cache/era2017/dual_lap_video_v3.py). User spec: fixed zoom 19 following the 2026 car (no dynamic zoom - smooth
  motion = retention), speed-heatmap trail/dot (2017 dulled), trailing car on top at 70% opacity, minimap under the cars,
  lap times not stopwatch, 2017 = HAM 1:30.076 (min-time line, cl -18.1%).
- BAHRAIN v2 "WHAT COULD HAVE BEEN" (2026-10-02, satire: the Bahrain GP moved to Sepang): bahrain_2026_what_could_have_been.mp4
  (+ _clean.mp4 without jets; make_bahrain_2026_what_could_have_been.bat). MIN-TIME line for the 2026 car
  (cache/bahrain/_opt_line_2026.py, 0.17 s/eval, corridor road-0.5 m), knobs RE-FITTED on that line by the unchanged autofit
  (cache/bahrain/_autofit_rl_in.py adds --raceline-in): cda 0.777 cl 4.200 -> 1:31.278 (v1 1:32.186), gate 8/9 (GAIN cap as v1),
  worst corner 10 km/h (v1 15), corr 0.976, on-track OK. Title via new raceline_video --title flag (default unchanged).
  Jets: cache/bahrain/_jet_flyover.py post-process (3-ship vic, contrails, ground shadow), t0 85.5 s, 2.8 s crossing.
  v1 files untouched; v1 autofit outputs backed up in cache/bahrain/v1_backup (cache/autofit_bahrain* now = v2).
  v2b (CURRENT, user: "not touching inside apexes, too wide"; jets as hook from 13 s, bottom-right -> top-left):
  optimiser --apex-w penalty (each corner's min gap to inside bound, cache/bahrain/_apex_gaps.py), margin 0.3 ->
  all apexes <=0.37 m from bound; pure min-time was TRAPPED wide (apex line is 1.2 s faster on same knobs). Knob fixed
  point cda 0.787 cl 3.639 -> 1:32.197, gate 8/9 (GAIN 28.6), corr 0.974, T14/T15 +17/+14 km/h over target (low-speed
  tier not fitted). CL 3.64 is low vs fleet: the old min-curvature line's missed apexes were being absorbed by higher CL.
  v2a videos/line backed up in cache/bahrain/v2/v2a_backup.
  FINAL (2026-10-02): bahrain_grand_prix_2026_the_lap_that_never_was.mp4. User: title must stay "THE OPTIMAL LAP"
  (+ BAHRAIN GRAND PRIX) - satire only as 3rd line --tagline "THE LAP THAT NEVER WAS"; jets must NOT be a re-encode
  (x264 post-pass looked worse/choppy) -> raceline_video.py --jets "t0,dur,x0,y0,x1,y1" draws jet_overlay.py in-loop
  with 6-sample motion blur. Old what_could_have_been*.mp4 kept (superseded).
  AIRCRAFT (latest): user wants it SUBTLE - only 2 flights: B-2 at 13 s (BR->TL, 3.2 s) and SR-71 (user's fav) at 58 s
  opposite direction (2.6 s), both with contrails, ~1.9x old fighter size. raceline_video.py --flights "b2:...;sr71:..."
  (jet_overlay.py: sprites, directional motion blur, merged-silhouette outline). Fence (fence_overlay.py, --fence) was
  built but user cancelled it - flag off, unused. Previous render backed up in cache/bahrain/v2/v2c_backup.
- NEXT: Sepang FP1 (Fri 2026-10-02) verification: fetch --country Bahrain --circuit "Kuala Lumpur".
  Deferred: line optimiser is min-curvature not min-time at hairpin combos (Sepang T1) - engine-wide fix
  needs the full backtest.

# NOW.md — operating manual for the pre-FP1 2026 optimal-lap pipeline
(last update 2026-08-20: Zandvoort shipped pre-FP1 + banking capability. Read fully before touching anything.)

## Active session update — 2026-09-11: Madring
- **FP1 elevation preview VERIFIED COMPLETE:** `madring_2026_FP1_ELEVATION_PREVIEW.mp4`,
  exit0; 1080x1920,30fps,2823frames; sampled frames and final frame decoded and inspected.
  Preferred interactive deliverable: `madring_fp1_elevation_3d_overview.html` (browser-verified).
  Actual Russell FP1 replay94.077s; **not the final simulated optimal lap**. Next calibration
  evidence: baseline speed corr0.9483, with local deficits around44%,61%,79% of lap; do not
  raise CL globally to hide them. Full current evidence in the report linked below.
- **LATEST: user now authorizes Madring practice data and wants the 3D ELEVATION flyover,
  not the banking panel.** This supersedes the original pre-session-only scope for this track.
- FP1 obtained from Formula 1's official archive via FastF1 (`backend="f1timing"`, caching
  disabled with `Cache.set_disabled()`): Russell lap 20, 94.077 s; reference CSV
  `F1_Pipeline_Assets/exports/reference_2026_madring_fp1.csv`. OpenF1 still gave live-lockout 401;
  FP2 had no published archive path at the latest check. Do not repeat the old blanket claim
  that FastF1 is unusable: this current FP1 archive extraction succeeded.
- Read `cache/madring_fp1_elevation_2026-09-11.md` for current data/provenance, aligned S/F,
  artifacts and next steps. FP1 XY registers well (9.18 m RMS); origin is station2590/2665.
- Measured relative elevation: raw span24.6 m, smoothed23.98 m. Absolute datum is unverified;
  label height ABOVE LOW POINT, not ASL. Interactive overview is
  `madring_fp1_elevation_3d_overview.html`; video `madring_2026_FP1_ELEVATION_PREVIEW.mp4`
  is an actual-FP1 reference preview, not a calibrated optimal lap. Check its render log
  and the current report's final verification before treating the video as completed.
- **Madring is now active. Monza is set aside.** Older Monza state below is retained as history.
- **User constraint: never delete anything.** Preserve all existing files and unrelated work.
- Read `cache/madring_bringup_2026-09-11.md` for full SVG provenance, verification, and next steps.
- User SVG `Madring_(2026).svg` passes density screening (379 segments / 22 turns). Provisional
  outline `F1_Pipeline_Assets/tracks/madring_grand_prix_outline_provisional.json` built at 5414 m
  using the current F1 guide; measured perimeter 5408.9 m. Simple, non-crossing edges and valid
  corridor verified with Shapely; provisional 12 m base width narrows locally to 9.69 m.
- Verified default-knob, UNBANKED geometry probe completed exit 0: 97.537 s, v 70–312 km/h,
  sanity passed; all 2665 raceline points on track. This is **not a calibrated prediction**.
  Outputs/log: `cache/madring_geometry_verified*`; previews `_verify_madring_provisional.png`
  and `_ontrack_madring_provisional.png`. Original interrupted probe files also retained.
- Next: verify final layout/direction/real S/F, resolve widths, map La Monumental banking,
  set altitude/rho, and implement/validate a no-2025-reference calibration method. Existing
  predictor/autofit/gate depend on a 2025 lap; the proposed Madring fallback is not built.
- **Madring banking is 24% slope (~13.5 degrees), not 24 degrees.** The Zandvoort-only banking
  statement below is historical. Existing model angles are EFFECTIVE, so physical angle
  must not silently be treated as calibrated. Current probe has no banking or elevation.
- **No-ref simulation trap:** explicitly pass a confirmed nonexistent Madring reference path;
  omission defaults to Canada telemetry. Current S/F remains an unverified straight proxy.
- No pipeline code or shared calibration files changed during this SVG bring-up.

## What this project produces
One vertical video per race weekend: `<track>_2026_optimal_lap.mp4` — a physics-simulated
"perfect" 2026 lap animated on the track map with speed/mode HUD (@formulytics). The whole
point of the current system: the video is produced BEFORE the weekend starts, with **zero
dependency on that track's 2026 sessions**. FP1/Q data is used afterwards only to VERIFY.

## The core idea (the "math engine") — all committed and working
Per-track car knobs (CDA = straight-line drag, CL = corner downforce, RHO = air density)
are PREDICTED from data that exists pre-weekend:
1. the track's own **2025 quali lap** (OpenF1) → where the real car braked, cornered, topped out;
2. an **empirical 2025→2026 transfer** fitted from tracks where we hold BOTH years' real laps:
   corner-speed ratio r(v25) (monotone; 7-pair fit 2026-09-04: 0.967 at 80 km/h → 0.926 at
   200+), top-speed delta (mean +2.4 km/h), lap-delta band (mean +2.99% sd 1.29);
3. a closed-loop **autofit** that runs the sim until it hits the predicted targets, with a hard
   rail: lap must be > 2025 pole + 0.8 s (a 2026 car can NEVER beat 2025 — non-negotiable).
Proof = **leave-one-out backtest**: fit the transfer without a track, predict it blind, score
vs its real 2026 lap. v2 scores: rail 4/4, trace corr 4/4 (0.94–0.985), FP1-ref tracks 0 fails.
Full evidence + per-corner tables: `cache/backtest_report.md`. Design rationale:
`docs/2026-07-15-prefp1-universal-calibration-design.md` (+ same-date plan file).

## File map (everything lives in "OPTIMAL LAP SCRIPTS/")
- `cache/_track_registry.py` — THE single source of truth: TRACKS dict (per track: outline
  path, csv25/csv26 refs, kind26 Q|FP1, altitude_m, length_m) + shared numerics
  (rho_isa, load_ref, corner_minima, pair_minima, align_pair, pava_nonincreasing).
  Unit tests: `tests/test_transfer.py` (6 tests).
- `cache/_transfer_2026.py [--exclude SLUG]` → `cache/transfer_2026.json`. Q pairs anchor the
  fit; FP1 pairs are validation-only (non-push). Guard: major-corner (prom ≥15) pairing
  rate < 0.8 aborts = layout change / bad ref.
- `cache/_predict_track.py --track SLUG` → `cache/predicted_<slug>.json` (corner targets via
  r(v), vtop target, lap band, rho, knob seeds). Sanity: ref distance vs official ±2%/5%,
  2024 fallback.
- `cache/_autofit_2026.py --track SLUG` → `cache/autofit_<slug>.json` + fitted sim csv/raceline
  in cache/. ≤6 sims. Window-min corner scoring (±1.5% lap fraction), trimmed-median objective,
  CL may only DECREASE from a rail-violating state, reports the BEST rail-passing state.
  Sim sanity-failure = boundary → halves the step back. rc 0 = completed, 2 = nothing ran.
- `cache/_gate_2026.py <csv> <t25_pole_s> --targets cache/predicted_<slug>.json` — 9 checks:
  predicted lap band + top ±6 + corner median ±6, plus the cross-track signature rails
  (gain/drop medians+peaks, superclip shape, T > t25+0.8). Without --targets = legacy bands.
- `cache/_backtest_2026.py [--tracks a,b,c]` — the LOO proof; ALSO the regression suite: rerun
  it after ANY physics/line/transfer change and append to `cache/backtest_report.md`.
- `sim_2026_lap.py --outline X --raceline-out Y --csv-out Z --reference-csv <2025ref> --inset 0
  --cda A --cl B --rho C` — the 2026 physics. Defaults = last hardcoded constants, so old
  batches still work. The 2026 CAR physics (deploy taper 200/270/300 km/h, corner-aero braking,
  trail-brake, MU_LONG 1.35 / MU_DRIVE 1.00, win_s 0.45, superclip 0.96) is FROZEN — per-track
  changes go through the three CLI knobs ONLY, never code edits.
  Line smoothing is curvature-ADAPTIVE (preserves apexes R<80 m, smooths R>250 m fully;
  env LINE_WOBBLE_ADAPTIVE=0 reverts to the old uniform gaussian, LINE_WOBBLE_SIG still works).
- `fetch_openf1_lap.py --year Y --country C [--circuit X] --session "Qualifying" --out csv` —
  THE data fetcher (OpenF1 covers 2023+; works for history AND fresh sessions once they END;
  live session = 401). `--circuit` disambiguates multi-GP countries (US: Miami/Austin/Las Vegas).
  ⚠️ FastF1 (`fetch_fastest_lap.py`) livetiming is BROKEN since ~2026-07-10 — don't burn time on it.
- `svg_to_outline.py --svg F --out J --track-length L --road-width W --min-corner-radius 9.0`
  + verify with `cache/_verify_outline.py <outline.json>` (pinch check + PNG).
- `cache/_svg_density.py <svg> --track-length M --turns N` (or `--table`) — SCREEN a
  candidate SVG before building on it. Verdict runs on **Bezier segments per TURN**, not
  per km: seg/km penalises straight-heavy circuits (Monza is 74% straight, so a faithful
  Monza scores badly on it) while corners are the actual failure mode. Anchors from this
  repo's own outcomes: Catalunya-2021 12.7, Spa 5.6, Canada 5.2, Zandvoort 4.4, Hungary
  3.7 = every clean ship; Catalunya-2023 2.6 needed two global car-constant fixes;
  Silverstone 1.9 was the weakest ship (corr 0.945). GOOD >=3.5, MARGINAL >=2.4.
  It RANKS, it does not decide — confirm a marginal candidate with the geometry probe
  in recipe step 1.
- `cache/_fetch_when_open.py [--minutes N --every S]` — waits out OpenF1's live-session
  lockout, then pulls the queued refs and prints lap time + integrated distance for each.
- `raceline_video.py --outline .. --raceline .. --telemetry-csv .. --track-name ".." --zoom N
  --out X.mp4` — render. HONEST sim lap time on the HUD; `--display-laptime` exists but is
  a last resort the user must ask for.
- `make_spa_2026_lap.bat` — the reference per-track pipeline (stages 0-5); copy+adapt per track.
- Diagnostics: `cache/_overlay_speed.py sim.csv real.csv <sim_lap> <real_lap> <label>` (shape
  overlay; title/filename hardcoded "catalunya" — cosmetic bug), `cache/_rate_vs_speed.py
  "csv::label" ...` (a(v) binned by speed — the curve to match, not just medians).

## Per-weekend recipe (returning track, ~1h mostly compute)
1. Get the DENSEST circuit SVG you can (Inkscape/Wikimedia style, thousands of path points —
   Spa's 21 KB/4136-pt SVG scored far better than hand-drawn 2 KB ones; SVG quality is the #1
   accuracy lever). Drop in repo root, then SCREEN it: `python cache/_svg_density.py <svg>
   --track-length M --turns N` — want **>=3.5 Bezier segments/TURN**, and a stroked
   `fill:none` centreline rather than a filled road ribbon. Byte size is a poor proxy both
   ways (Canada's 2.7 KB SVG is 16.7 seg/km; Monza's 10.2 KB one is 4.7).
   GEOMETRY PROBE for a marginal candidate, no network needed: build the outline, list the
   curvature-peak radii in track order, and run `sim_2026_lap.py` with DEFAULT knobs
   (`--reference-csv` is optional) — a chicane circuit must show PAIRED tight radii, and the
   default-knob lap / min speed / tightest line radius rank two candidates decisively.
   Do all of this BEFORE predict/autofit, not after.
2. Add the registry entry (outline path under F1_Pipeline_Assets/tracks/, csv25 name, csv26=None,
   altitude_m, official length_m). Fetch the 2025 Q ref via fetch_openf1_lap.py; verify the
   printed lap time vs the known 2025 pole and distance ≈ official ±2%.
3. svg_to_outline (+_verify_outline, eyeball the PNG) → predict → autofit → gate → video
   (mirror make_spa_2026_lap.bat; road-width ~13-15, min-corner-radius 9.0, zoom ~21-23).
4. SHIP CHECKS (all three, every time — non-negotiable, this is what "verified" means):
   gate 9/9; `_overlay_speed.py` vs the 2025 ref (corr ≥ 0.95, eyeball dips corner-by-corner:
   2026 must be SLOWER mid-corner, can be HIGHER on straights); `_rate_vs_speed.py` vs 2-3 real
   2026 Q csvs (gain must peak mid-speed and collapse >300; drop must grow with speed).
   Record results + watch items in cache/backtest_report.md. Extract 2-3 video frames (ffmpeg)
   and look at them (car on track, HUD sane).
5. AFTER the weekend: fetch the track's real 2026 Q, add as csv26/kind26="Q" in the registry
   → the transfer gets one more pair and the whole system improves for the remaining calendar.

## Invariants (the ⛔ lessons — violating these is THE recurring historical failure)
- **2026 is ALWAYS slower than the 2025 pole** (+0.8 s hard rail, expect +1..+3 s). A faster
  lap means the LINE or a fit broke — never ship it, never "fix" it with more grip.
- **Match the whole a(v) curve and the medians, not just peaks.** MGU-K deploy is a regs power
  cap (350 kW@200 → 0@300), not conservatism to be beaten.
- **CL cannot fix geometry.** Per-corner errors of ±30-40 in BOTH directions at fixed CL = SVG
  fidelity problem (get a denser SVG), not a physics knob problem.
- Check every ref CSV's provenance: fetch date vs session date (a "q" file fetched before quali
  IS FP1 — this poisoned Catalunya once), integrated distance vs official length, lap vs known pole.
- Monaco is isolated (`sim_monaco_2026_lap.py`) — none of this applies there.
- **A one-directional corner-speed deficit is NOT automatically a CL problem.** Check the
  per-corner spread first: if a FEW ADJACENT corners carry the whole median error while the
  rest are fine, it is localized geometry/physics, and raising CL just inflates the healthy
  corners to hide it. At Zandvoort 5 of 8 corners were within ±7.4 while three adjacent early
  ones were −20/−29/−50. Also remember the backward brake pass PROPAGATES a wrong apex
  upstream: fixing Hugenholtz alone moved Gerlach +16 km/h with no change of its own.

## Banking (added 2026-08-20, Zandvoort only)
Zandvoort is the only meaningfully banked track on the calendar. Banking is **TRACK geometry**,
so it lives on the outline (optional per-station `banking_deg`), NOT in the frozen car physics.
- `cache/_apply_banking.py --track X [--fit|--clear]` — writes the channel from the registry's
  `banking=[...]` spec (raised-cosine bumps). `--fit` solves the effective angle from the
  corner's predicted apex target and prints the registry block to paste back.
- Lateral limit: `v² = g(μcosθ+sinθ) / [|κ|(cosθ−μsinθ) − μρCl/2m]`, which at θ=0 reduces
  EXACTLY to the flat form ⇒ **tracks with no channel are bit-identical** (proven by
  exact-equality tests). `tests/test_banking.py`, 27 tests.
- ⛔ **The angles are EFFECTIVE, not surveyed.** MU_LAT 1.95 is aero-inclusive and its friction
  angle arctan(1/μ) is only ~27°, so the surveyed ~19° saturates the closed form (corner stops
  binding, 6.85× gain). Fitted: Hugenholtz **8.62°**, Luyendyk **0.45°**.
- ⛔ **Banked corners become FITTED, not predicted** — they stop being independent validation
  stations. Always report the unbanked-only corner median as the honest check (Zandvoort:
  unbanked-6 −5.1 vs all-8 −5.5, so the gate is not being carried by the fitted corners).
- ⛔ The channel is indexed by **S/F-referenced ARC fraction and built AFTER the S/F roll**
  (`banking_channel_for_arc`). Building it pre-roll off station-index fractions slides the bump
  a whole sf_idx upstream (~96 m) onto the straight, where it silently does nothing.

## Elevation capability (added 2026-07-16, Spa first)
Real altitude comes from the OpenF1 `location` z-channel (true m ASL x10; Spa verified:
365.5-467.6 m, span 102.0 vs documented ~102, closure +0.4 m). Three artifacts per track:
- `cache/_fetch_elevation.py --track X` → `F1_Pipeline_Assets/tracks/<x>_elevation.json`
  (dist_frac/elev_m grid + raceline stations lifted to [x,y,z] — Blender-ready 3D model).
  Validation gates + landmark PNG (`cache/elevation_<x>.png`). Needs the raceline json to
  exist first. Domain = distance from S/F in driving direction (same as sim csv).
- `cache/_build_3d_viewer.py --track X --name "..."` → `<x>_elevation_3d.html`: interactive
  3D ribbon (altitude color ramp, drop curtain, animated optimal-lap car, follow-cam,
  vertical-exaggeration slider). Fully self-contained: three.js r160 vendored in `vendor/`
  and embedded as data-URL modules — works offline, double-click to open. Includes an
  interval fallback for RAF-throttled webviews. New tracks: add the slug to SIM_CSV in
  the builder.
- `raceline_video.py --elevation-json <json>`: **in-video 3D elevation flyover** in the
  bottom third (the silhouette panel was replaced 2026-07-17 on user direction): software-
  projected 3D track, sequential-orange altitude ramp, SOLID walls both sides, no background.
  Camera (final, 2026-07-17): orbit azimuth **locked to the car's own bearing** around the
  track center — rotates WITH the car, at the car's angular speed, car always on the near
  side (no watching the empty far side); constant distance = constant scale (no zoom wander),
  15° skyline angle, EL3D_EXAG 2.6 so highs/lows are the star. HUD compacted (mode 1050 /
  speed 1112 / lap 1240 / wm 1288); 3D band centered in rows 1310-1670 = above the platform-UI
  cut zone (whole-lap frame scan clean except a 9px graze at t=0). 3D car and 2D dot share the
  same telemetry sample per frame. All knobs are `EL3D_*` constants at the top of the file
  (YAW_OFFSET adds a fixed azimuth bias; FOCAL/CY_FRAC size+place the object; ELEV_ANGLE/EXAG
  shape the skyline). Wired into make_spa_2026_lap.bat stage 5.
- ⛔ `--banking-json` **REPLACES** the 3D elevation band with the Zandvoort banking
  cross-section panel. Elevation is the default look; pass banking ONLY on a genuinely
  banked track. Monza and every other flat circuit: `--elevation-json` only.
- **2D main-view zoom**: `raceline_video.py --zoom N` scales the road ribbon (higher = wider
  road, car-followed). Spa ships at **30** (walked up 22→26→30 on user request for a wider
  road). It does NOT affect the 3D band (separate EL3D_FOCAL).

## State right now / next actions
- **IN PROGRESS: Monza (Italian GP, weekend of 2026-09-04)** — bring-up started 2026-09-04.
  Registry entry `monza` added (italian_grand_prix_*, 5793 m verified, altitude 162 m
  PLACEHOLDER to re-pin from the z-channel, `circuit="Monza"`). `make_monza_2026_lap.bat`
  written (stages 0-6, **elevation flyover, no banking** — user's explicit call).
  **SVG settled: `Monza_track_map.svg`** (10229 B, 27 cubic segments, stroked centreline,
  2.5 seg/turn = MARGINAL/Catalunya-2023 level). A first candidate at 2.2 seg/turn was
  rejected on the geometry probe. Outline built + `_verify_outline` clean: perimeter 5792.1 m
  vs 5793 official, width med 14.0 / min 11.31, no pinch. Default-knob geometry probe:
  lap 78.30 s, v [87, 326], tightest line radius 21.4 m, radii show the chicane pairs
  (23/23, 17/20, 10/15). Still waiting on: (a) OpenF1 — see lockout below; (b) POLE25 in the
  batch is deliberately EMPTY until the 2025 ref is fetched (the run aborts rather than guess
  the gate rail).
- ⛔ **Monza's autofit ABORTS on the stock seed — use a low-downforce seed.** With the
  predicted seed (cda0 0.75 / cl0 4.6) iteration 0 sanity-fails
  (`DROP rate median 65.4 outside [28,60]`) and `_autofit_2026.py` gives up before exploring
  anything (`ABORT: initial knobs already unphysical`). The fix is a per-track SEED, not a
  physics edit and NOT a widened band: copy `predicted_monza.json`, lower `cda0`/`cl0`, and
  pass it via `--targets`.
- **The band was NOT too narrow — that guess was wrong, and the audit is how we know.**
  New tool `cache/_drop_rate_audit.py "csv::label" ...` reproduces assert_sanity's exact
  statistic (30 fps resample, 0.5 s window, median |rate| over braking samples) on ANY csv,
  so a sim value can be judged against REAL traces instead of argued about. Measured
  2026-09-04: REAL Monza 2025 Q **41.8** — mid-pack in a real spread of 29.3-43.3 (Zandvoort
  32.9, China 29.3, Miami 35.0, Hungary 37.2, Spa 41.7, Canada 43.3). Only Monza's drop_p90
  (135.8) leads the calendar, i.e. the most violent PEAK braking but an ordinary median.
  Shipped sims run ~+8-9 over their own real trace (Zandvoort sim 42.0 vs real 32.9, Spa
  49.8 vs 41.7), so a healthy Monza sim should land near **50**, not 66. Braking is
  aero-assisted and the force scales with v²·CL, and Monza carries the calendar's highest
  entry speeds, so a generic wing over-brakes THERE specifically — the same seed that also
  capped the sim at 332 km/h against a real 348.
- ⛔ **OpenF1 401s EVERYTHING while any F1 session is live** — historical endpoints included
  ("Live F1 session in progress... restricted to authenticated users until the session ends").
  On a race Friday the whole fetch layer is down, not just the live session. `cache/
  _fetch_when_open.py [--minutes N --every S]` polls and then pulls 2025 Monza Q + 2026
  Zandvoort Q, printing lap time + integrated distance vs official for provenance.
- **General fix (helps every multi-GP country):** `cache/_fetch_elevation.py` took
  `sessions[0]` with no circuit filter — for Italy that is IMOLA, not Monza. It now honours
  the registry's `circuit` key / a `--circuit` flag and aborts on an ambiguous set.
- **Watch item for Monza's 3D band:** Monza is nearly flat (a few m of span vs Spa's 102).
  EL3D_EXAG 2.6 was tuned on Spa; expect to raise it for Monza or the flyover reads as a
  pancake. Decide after `_fetch_elevation.py` prints the real span.
- **Still pending from the Zandvoort weekend:** add its 2026 Q as csv26/kind26="Q" and refit
  the transfer (6 -> 7 pairs) BEFORE Monza's predict/autofit. The fetch is queued in
  `_fetch_when_open.py`; the registry edit + `_transfer_2026.py` rerun are not done yet.
- **SHIPPED: Zandvoort** `dutch_grand_prix_2026_optimal_lap.mp4` — **1:11.31** (2025 pole
  1:08.662 +2.64 s = +3.95%), top 331, cda 0.563 / cl 4.968 / rho 1.2185, **gate 9/9**,
  overlay corr 0.967 vs 2025, a(v) in family. First track to use BANKING (see below).
  Full evidence + residuals + FP1 watch items: `cache/backtest_report.md` §Zandvoort.
- **Fri 2026-08-21, after FP1 ENDS: VERIFICATION ONLY — do not recalibrate.**
  `python fetch_openf1_lap.py --year 2026 --country Netherlands --session "Practice 1" --out F1_Pipeline_Assets/exports/reference_2026_zandvoort_fp1.csv`
  then `_overlay_speed.py` sim vs it. Expect FP1 ≈ sim +2..3.5 s, corr ≥ 0.95. The three watch
  items are in the report; **Tarzan (frac 0.077, sim −20.7 vs target) is the #1 question** —
  it decides whether the SVG or the 2025-derived target is wrong.
- **Transfer now has 7 Q pairs** (Zandvoort 2026 Q added 2026-09-04): canada, catalunya,
  miami, china, spa, hungary, zandvoort; austria + silverstone stay FP1 validation-only.
  lap_delta +2.83%→**+2.99%** sd 1.33→**1.29**; vtop delta mean **+2.4 km/h**; r(v25) high-speed
  end **0.904→0.926** (2026 corner speeds are closer to 2025 than the 6-pair fit thought —
  matters most on fast circuits). All pairing rates ≥0.86, no abort.
- ✅ **THE 6-PAIR CORRECTION IS PROVEN.** Zandvoort was the first ship fitted with it, and its
  real 2026 quali (fetched 2026-09-04, lap_duration **71.163 s**, 4248 m integrated vs 4259
  official −0.3%) lands **+0.15 s from our pre-FP1 sim of 71.31 s — a 0.2% error, the best
  pre-FP1 result to date.** Prior ships under the optimistic 4-pair fit both came in FAST:
  Spa 1:41.91 vs real 1:44.361 (−2.46 s), Hungary 1:16.36 vs real 1:17.207 (−0.85 s). The
  "watch that the autofit doesn't land on the fast edge" concern is now evidence-backed as
  ADDRESSED, not merely suspected. Zandvoort's own pair: vtop 326→315 (−10.5), lap +3.97%.
- **Hungary shipped 2026-07-23** (`hungarian_grand_prix_2026_optimal_lap.mp4`, cda 0.614 /
  cl 4.789 / rho 1.1959, lap 76.355) but was never written up here. Its Spa-FP1 verification
  step (2026-07-17) was also never run — that window has passed; the 2026 Q refs now serve
  the same purpose.
- **Next: after Zandvoort quali (Sat 2026-08-22)** add its 2026 Q as csv26/kind26="Q" →
  7 pairs. Then the next calendar track needs only an SVG + registry entry.
- **Unbuilt tier-2 case:** brand-new circuits (Madring, Sept) have no 2025 lap — spec'd as
  physics-inversion-only fallback, not implemented. Decide when it gets close.

## Residual known limitations (measured, documented — don't re-litigate silently)
- canada backtest lap-band +0.9 s conservative (sim slower than real Q); catalunya vtop −12
  (its real 2026 top is a +13 outlier no LOO fit can see); per-corner worst ±30-40 on
  coarse-SVG sweepers. Accuracy envelope to quote: lap ±~1 s, top ±10, corners ±10-15.
- `tests/test_physics_sim.py::test_forward_pass_clips_when_battery_empty` — pre-existing
  failure, unrelated (since Catalunya bring-up). Everything else: 57 passed.
- Sim ≈ 40 s/run; autofit ≤6 sims; full backtest ~15 min → ALWAYS run_in_background, filter
  output with `grep --line-buffered -E "backtest|autofit|Traceback|Error"` (plain grep buffers
  and eats crashes), and never edit sim_2026_lap.py while sims are running.
- Big artifacts (mp4, >200 KB PNGs) are NOT committed by this pipeline's convention; the
  user's older mp4s being tracked predates it. User's unrelated uncommitted files (blends,
  formulyticsScript.py etc.) — leave untouched.

## Session protocol reminder (user's global rule)
One task per session; bulk output stays in files; update THIS file + auto-memory
(`prefp1-transfer-calibration` has the method's history; `fp1-calibration-playbook` has the
frozen car physics) before the user /clears.
