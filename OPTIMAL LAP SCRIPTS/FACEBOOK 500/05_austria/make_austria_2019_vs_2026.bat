@echo off
chcp 65001 >nul
rem Austria: LECLERC 2019 · POLE 63.003 (2019|Austrian Grand Prix|Qualifying) vs RUSSELL 2026 · POLE 66.113 (2026|Austrian Grand Prix|Qualifying). Real F1IH traces, own lines. Built by tools/build_dual.py.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\austrian_grand_prix_outline.json" --a-csv "%H%2019_16_q.csv" --a-raceline "%H%line_2019_16_rl.json" --a-lap 63.003 --a-label "LECLERC 2019 · POLE" --a-tag 2019 --b-csv "%H%2026_63_q.csv" --b-raceline "%H%line_2026_63_rl.json" --b-lap 66.113 --b-label "RUSSELL 2026 · POLE" --b-tag 2026 --title "2019 vs 2026" --track-name "Austria" --zoom 28 --out "%H%austria_2019_vs_2026.mp4" %*
