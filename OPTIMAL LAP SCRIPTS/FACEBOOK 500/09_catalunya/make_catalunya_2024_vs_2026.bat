@echo off
chcp 65001 >nul
rem Catalunya: NORRIS 2024 · RECORD 71.383 (2024|Spanish Grand Prix|Qualifying) vs RUSSELL 2026 · POLE 74.679 (2026|Barcelona Grand Prix|Qualifying). Real F1IH traces, own lines. Built by tools/build_dual.py.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\catalunya_grand_prix_outline.json" --a-csv "%H%2024_4_q.csv" --a-raceline "%H%line_2024_4_rl.json" --a-lap 71.383 --a-label "NORRIS 2024 · RECORD" --a-tag 2024 --b-csv "%H%2026_63_q.csv" --b-raceline "%H%line_2026_63_rl.json" --b-lap 74.679 --b-label "RUSSELL 2026 · POLE" --b-tag 2026 --title "2024 vs 2026" --track-name "Catalunya" --zoom 28 --out "%H%catalunya_2024_vs_2026.mp4" %*
