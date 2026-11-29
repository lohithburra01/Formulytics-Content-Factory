@echo off
rem Qatar 2026 Q - RUS, ANT, NOR, PIA, VER, each on his own optimiser line (cached; PIA = the shipped optimal-lap line).
rem Centred interval tower, white text, team-colour dot rings. EXTRA=--mockup 600,1500 for stills.
cd /d "%~dp0"
"C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe" optimal_x_quali_topn.py --track Qatar --year 2026 --session Q --drivers RUS,ANT,NOR,PIA,VER --zoom 32 --lines "RUS=lines/qatar_grand_prix/per_driver/RUS_97b95586e4_rl.json,ANT=lines/qatar_grand_prix/per_driver/ANT_a89a9d81f5_rl.json,NOR=lines/qatar_grand_prix/per_driver/NOR_530a823cd9_rl.json,PIA=OPTIMAL,VER=lines/qatar_grand_prix/per_driver/VER_manual_rl.json" --out qatar_grand_prix_2026_q_top5.mp4 %EXTRA%
if errorlevel 1 (echo FAILED & pause & exit /b 1)
explorer /select,"%~dp0qatar_grand_prix_2026_q_top5.mp4"
