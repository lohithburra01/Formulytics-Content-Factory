@echo off
chcp 65001 >nul
rem Hungary: HAMILTON 2020 · RECORD 73.447 (2020|Hungarian Grand Prix|Qualifying) vs NORRIS 2026 · POLE 77.207 (2026|Hungarian Grand Prix|Qualifying). Real F1IH traces, own lines. Built by tools/build_dual.py.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\hungarian_grand_prix_outline.json" --a-csv "%H%2020_44_q.csv" --a-raceline "%H%line_2020_44_rl.json" --a-lap 73.447 --a-label "HAMILTON 2020 · RECORD" --a-tag 2020 --b-csv "%H%2026_1_q.csv" --b-raceline "%H%line_2026_1_rl.json" --b-lap 77.207 --b-label "NORRIS 2026 · POLE" --b-tag 2026 --title "2020 vs 2026" --track-name "Hungary" --zoom 28 --out "%H%hungary_2020_vs_2026.mp4" %*
