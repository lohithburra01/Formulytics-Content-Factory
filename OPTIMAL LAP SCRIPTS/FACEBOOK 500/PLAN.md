# FACEBOOK 500 — comparison series (started 2026-11-23, deadline ~2026-11-30)

Goal: Facebook creator payout ($500) = series of videos, each >= 1 min, need >= 6 with 50k+ qualified views.
Plan: make ~10, post all. Format = proven Sepang 2017-vs-2026 dual (~2M views): legend/record lap vs 2026 OPTIMAL LAP,
2 cars, each car on its OWN apex-touching optimiser line (memory: dual-2025-vs-2026-quick, era2017-car-recreation).
No new 2026 sims needed where the 2026 lap is already shipped. Old car = era2017 model fitted to the real F1IH trace.

## Candidate list (ranked by hook strength x effort). Times = real quali laps; VERIFY against F1IH trace before render.

| # | Track | Old lap | Hook | 2026 lap status |
|---|-------|---------|------|-----------------|
| 1 | Singapore | HAM 2018 Q 1:36.015 "lap of the gods" | most-quoted lap of the era vs 2026 | shipped (1:33.01 official geometry; check same layout!) |
| 2 | Monaco | HAM 2019 Q 1:10.166 all-time Monaco record | "fastest lap ever round Monaco vs 2026" | shipped (~1:11) |
| 3 | Silverstone | HAM 2020 Q 1:24.303 all-time record | home hero, 2026 ~3.7 s slower -> regs bashing | shipped 1:27.97 |
| 4 | Monza | RAI 2018 Q 1:19.119 (263.6 km/h, fastest lap in F1 history then) — or HAM 2020 1:18.887 | Kimi nostalgia, "fastest lap ever" | DRAFT only -> needs finishing (~half day) |
| 5 | Canada | VET 2019 Q 1:10.240 record | Vettel + 2019 penalty / board-swap controversy | shipped |
| 6 | Austria | LEC 2019 Q 1:03.003 pole | Leclerc pole, Verstappen took the win (controversial pass) | shipped; check runtime >= 60 s |
| 7 | Spa | HAM 2020 Q 1:41.252 record | "2026 car within a second of the record?" (sim 1:41.91) | shipped |
| 8 | Zandvoort | VER 2021 Q 1:08.885 home pole | orange army, VER peak | shipped; runtime ~70 s ok |
| 9 | Hungary | HAM 2020 Q 1:13.447 record | 2026 'can't follow / slower' angle | shipped |
| 10 | Bahrain | HAM 2020 Q 1:27.264 record | season-opener record vs 2026 | shipped |
| 11 | Catalunya | HAM 2020 Q 1:15.584 | 'the most-tested track' | shipped |

Skipped: Baku (GPT-quarantined), Sepang/Mexico/Sao Paulo/Austin/Singapore-2025 (already posted),
Abu Dhabi 2021 VER vs HAM (needs a new track bring-up; stretch only if time is left).

## Per-video recipe (~25-40 min each)
1. F1IH car_data trace for the old lap (season|GP name|Qualifying, driver, lap) -> confirm lap time.
2. era2017 car fit to trace (mass/rho/cda/cl) -> own line (centreline base + --apex-w 1.5), check 0 off-track.
3. dual_lap_video_v3, zoom 28, dual style (white text; DEPLOY/BRAKING/SUPERCLIP + DRS green), SVG track.

## SWITCHED 2026-11-23: B car = REAL 2026 Q pole lap (not our sim). Singapore dropped (layout changed 2023).
## Tools: tools/fetch_trace.py (F1IH car_data -> CSV), tools/fit_car.py (era2017 model to trace), tools/check_lines.py.
## Line optimiser: LAP COMPARISON/sao_paulo_2018_vs_2026/_opt_line_2018.py (--car JSON), base = LAP COMPARISON/austin/_centre_base.py.
## GOTCHA: shipped raceline may not start at real S/F -> find shift by speed-trace corr, roll line first (Monaco: 0.902 lap).
## GOTCHA: never sed -i a .bat in git bash (strips CRLF); run bats from PowerShell by full path.

### 01 Monaco DONE: 01_monaco/monaco_2019_vs_2026.mp4 (74.1 s, 2222 fr, zoom 28). HAM 2019 lap 27 1:10.166 vs ANT 2026 lap 27 1:12.051, gap 1.89 s.
Cars: HAM cda 1.730 cl 5.591 m743, ANT cda 1.745 cl 4.977 m768, rho 1.18 (trace corr 0.90/0.91). Lines Rmin 10 m, 0 off-track, apex gaps <=0.37 m, gap mean 0.20/max 1.20 m.
Next: 02 Silverstone HAM 2020 vs 2026 pole.

## 2026-11-23 SERIES BUILT (tools/build_dual.py; runners tools/run_series.sh + run_fix.sh). All lines 0 off-track. Videos are gitignored (on disk only).
| # | Folder / video | Old lap | 2026 pole | Gap | Length |
|---|---|---|---|---|---|
| 01 | 01_monaco_nor2025/monaco_2025_vs_2026.mp4 | NOR 2025 1:09.954 (record) | ANT 1:12.051 | +2.10 | 74 s |
| 02 | 02_silverstone/silverstone_2020_vs_2026.mp4 | HAM 2020 1:24.303 (record) | ANT 1:28.111 | +3.81 | 90 s |
| 03 | 03_spa/spa_2025_vs_2026.mp4 | NOR 2025 1:40.562 (record) | ANT 1:44.361 | +3.80 | 106 s |
| 04 | 04_hungary/hungary_2020_vs_2026.mp4 | HAM 2020 1:13.447 (record) | NOR 1:17.207 | +3.76 | 79 s |
| 05 | 05_austria/austria_2019_vs_2026.mp4 | LEC 2019 1:03.003 (pole) | RUS 1:06.113 | +3.11 | 68 s |
| 06 | 06_monza/monza_2018_vs_2026.mp4 | RAI 2018 1:19.119 (pole) | GAS 1:21.786 | +2.67 | 84 s |
| 07 | 07_canada/canada_2019_vs_2026.mp4 | VET 2019 1:10.240 (record) | RUS 1:12.578 | +2.34 | 75 s |
| 08 | 08_zandvoort/zandvoort_2021_vs_2026.mp4 | VER 2021 1:08.885 (pole) | NOR 1:11.163 | +2.28 | 73 s |
| 09 | 09_catalunya/catalunya_2024_vs_2026.mp4 | NOR 2024 1:11.383 (record) | RUS 1:14.679 | +3.30 | 77 s |
(01_monaco = older HAM 2019 version, kept, not for posting: label said RECORD wrongly.)
GOTCHA: 2026 NORRIS = car #1 (not 4). F1IH 2026 Catalunya = "Barcelona Grand Prix". Austria outline copied austrian_grand_prix.json -> _outline.json.
Next options: Suzuka VET 2019 / Albert Park (need track bring-up), Baku LEC 2023, Singapore RUS 2025, Austin BOT 2019.
