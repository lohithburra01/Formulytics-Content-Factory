@echo off
chcp 65001 >nul
rem Canada: VETTEL 2019 · RECORD 70.24 (2019|Canadian Grand Prix|Qualifying) vs RUSSELL 2026 · POLE 72.578 (2026|Canadian Grand Prix|Qualifying). Real F1IH traces, own lines. Built by tools/build_dual.py.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\canadian_grand_prix_outline.json" --a-csv "%H%2019_5_q.csv" --a-raceline "%H%line_2019_5_rl.json" --a-lap 70.24 --a-label "VETTEL 2019 · RECORD" --a-tag 2019 --b-csv "%H%2026_63_q.csv" --b-raceline "%H%line_2026_63_rl.json" --b-lap 72.578 --b-label "RUSSELL 2026 · POLE" --b-tag 2026 --title "2019 vs 2026" --track-name "Canada" --zoom 28 --out "%H%canada_2019_vs_2026.mp4" %*
