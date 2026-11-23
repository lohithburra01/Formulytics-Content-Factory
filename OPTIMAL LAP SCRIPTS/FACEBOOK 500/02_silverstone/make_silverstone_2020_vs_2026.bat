@echo off
chcp 65001 >nul
rem Silverstone: HAMILTON 2020 · RECORD 84.303 (2020|British Grand Prix|Qualifying) vs ANTONELLI 2026 · POLE 88.111 (2026|British Grand Prix|Qualifying). Real F1IH traces, own lines. Built by tools/build_dual.py.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\british_grand_prix_outline.json" --a-csv "%H%2020_44_q.csv" --a-raceline "%H%line_2020_44_rl.json" --a-lap 84.303 --a-label "HAMILTON 2020 · RECORD" --a-tag 2020 --b-csv "%H%2026_12_q.csv" --b-raceline "%H%line_2026_12_rl.json" --b-lap 88.111 --b-label "ANTONELLI 2026 · POLE" --b-tag 2026 --title "2020 vs 2026" --track-name "Silverstone" --zoom 28 --out "%H%silverstone_2020_vs_2026.mp4" %*
