@echo off
chcp 65001 >nul
rem Zandvoort: VERSTAPPEN 2021 · POLE 68.885 (2021|Dutch Grand Prix|Qualifying) vs NORRIS 2026 · POLE 71.163 (2026|Dutch Grand Prix|Qualifying). Real F1IH traces, own lines. Built by tools/build_dual.py.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\dutch_grand_prix_outline.json" --a-csv "%H%2021_33_q.csv" --a-raceline "%H%line_2021_33_rl.json" --a-lap 68.885 --a-label "VERSTAPPEN 2021 · POLE" --a-tag 2021 --b-csv "%H%2026_1_q.csv" --b-raceline "%H%line_2026_1_rl.json" --b-lap 71.163 --b-label "NORRIS 2026 · POLE" --b-tag 2026 --title "2021 vs 2026" --track-name "Zandvoort" --zoom 28 --out "%H%zandvoort_2021_vs_2026.mp4" %*
