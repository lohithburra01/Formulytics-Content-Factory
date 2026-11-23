@echo off
chcp 65001 >nul
rem Monaco: NORRIS 2025 · RECORD 69.954 (2025|Monaco Grand Prix|Qualifying) vs ANTONELLI 2026 · POLE 72.051 (2026|Monaco Grand Prix|Qualifying). Real F1IH traces, own lines. Built by tools/build_dual.py.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\monaco_grand_prix_outline.json" --a-csv "%H%2025_4_q.csv" --a-raceline "%H%line_2025_4_rl.json" --a-lap 69.954 --a-label "NORRIS 2025 · RECORD" --a-tag 2025 --b-csv "%H%2026_12_q.csv" --b-raceline "%H%line_2026_12_rl.json" --b-lap 72.051 --b-label "ANTONELLI 2026 · POLE" --b-tag 2026 --title "2025 vs 2026" --track-name "Monaco" --zoom 28 --out "%H%monaco_2025_vs_2026.mp4" %*
