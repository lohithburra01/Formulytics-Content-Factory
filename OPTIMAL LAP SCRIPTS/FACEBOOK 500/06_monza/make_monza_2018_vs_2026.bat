@echo off
chcp 65001 >nul
rem Monza: RAIKKONEN 2018 · POLE 79.119 (2018|Italian Grand Prix|Qualifying) vs GASLY 2026 · POLE 81.786 (2026|Italian Grand Prix|Qualifying). Real F1IH traces, own lines. Built by tools/build_dual.py.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\italian_grand_prix_outline.json" --a-csv "%H%2018_7_q.csv" --a-raceline "%H%line_2018_7_rl.json" --a-lap 79.119 --a-label "RAIKKONEN 2018 · POLE" --a-tag 2018 --b-csv "%H%2026_10_q.csv" --b-raceline "%H%line_2026_10_rl.json" --b-lap 81.786 --b-label "GASLY 2026 · POLE" --b-tag 2026 --title "2018 vs 2026" --track-name "Monza" --zoom 28 --out "%H%monza_2018_vs_2026.mp4" %*
