@echo off
rem Qatar 2026 Q - RUS, ANT, NOR, PIA, VER on ONE shared rail (the shipped optimal line). Timing tower, white text.
cd /d "%~dp0"
"C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe" optimal_x_quali_topn.py --track Qatar --year 2026 --session Q --drivers RUS,ANT,NOR,PIA,VER --zoom 28 --shared-line --out qatar_grand_prix_2026_q_top5_shared_line.mp4 %EXTRA%
if errorlevel 1 (echo FAILED & pause & exit /b 1)
