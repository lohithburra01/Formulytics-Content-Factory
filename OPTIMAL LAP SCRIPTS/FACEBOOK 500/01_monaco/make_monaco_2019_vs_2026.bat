@echo off
chcp 65001 >nul
rem Monaco: HAMILTON 2019 Q 1:10.166 (all-time Monaco record, F1IH lap 27) vs ANTONELLI 2026 Q POLE 1:12.051 (F1IH lap 27).
rem Real speed traces; each car on its own apex-touch optimiser line (era2017 model fitted to its trace). Zoom 28.
set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "H=%~dp0"
set "ROOT=%~dp0..\..\"
set "T=%ROOT%F1_Pipeline_Assets\tracks"
"%PYTHON%" "%ROOT%cache\era2017\dual_lap_video_v3.py" --outline "%T%\monaco_grand_prix_outline.json" --a-csv "%H%ham2019_q.csv" --a-raceline "%H%line_ham2019_rl.json" --a-lap 70.166 --a-label "HAMILTON 2019 · RECORD" --a-tag 2019 --b-csv "%H%ant2026_q.csv" --b-raceline "%H%line_ant2026_rl.json" --b-lap 72.051 --b-label "ANTONELLI 2026 · POLE" --b-tag 2026 --title "2019 vs 2026" --track-name "Monaco" --zoom 28 --out "%H%monaco_2019_vs_2026.mp4" %*
