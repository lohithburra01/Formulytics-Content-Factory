@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

rem ============================================================================
rem MotoGP vs F1 at Lusail - "section chase" (2026-11-27). Camera follows ONLY the F1 car (2026 Qatar optimal
rem lap, label 1:20.362); the bike re-spawns level with it before each braking zone (fade-in 0.4 s), then falls
rem back / leaves frame. No captions, no gap. Renderer: cache\motogp\section_chase_video.py.
rem Bike = REAL: BEZZECCHI 2026 Q pole 1:50.028, speed/lean read from the official onboard HUD
rem (cache\motogp\_hud_*.py -> bike_pole_trace.csv). The bike MOVES ON HIS REAL SPEED/TIME (no sim speeds) along a line
rem fitted to his real curvature g*tan(lean)/v^2 (cache\motogp\_real_curvature.py, _opt_line_bike_real.py -> bike_real2_rl.json,
rem 5377 m vs official 5380) -> _export_real_bike.py. Physics check (bike_sim.py, uniform grip): 110.85 s, corr 0.979.
rem   set CAR_PNG=...  set BIKE_PNG=...   (photos above the HUD columns; placeholders if unset)
rem   set FRAMES=150,225  -> stills only (cache\motogp\chase_fNNNNN.png)
rem ============================================================================

set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "ROOT=%~dp0"
if "%CAR_PNG%"=="" set "CAR_PNG=%ROOT%cache\motogp\placeholder_car.png"
if "%BIKE_PNG%"=="" set "BIKE_PNG=%ROOT%cache\motogp\placeholder_bike.png"
set "OUTMP4=%ROOT%motogp_vs_f1_qatar_2026.mp4"
set "DBG="
if not "%FRAMES%"=="" (
  set "OUTMP4=%ROOT%cache\motogp\chase.mp4"
  set "DBG=--frames %FRAMES%"
)

"%PYTHON%" "%ROOT%cache\motogp\section_chase_video.py" --outline "%ROOT%F1_Pipeline_Assets\tracks\qatar_grand_prix_outline.json" ^
  --a-csv "%ROOT%F1_Pipeline_Assets\exports\motogp_bez_2026_lusail_real.csv" --a-raceline "%ROOT%F1_Pipeline_Assets\tracks\qatar_motogp_raceline.json" ^
  --a-lap 110.028 --a-label "MOTOGP · BEZZECCHI" --a-tag MotoGP --a-photo "%BIKE_PNG%" ^
  --b-csv "%ROOT%F1_Pipeline_Assets\exports\qatar_2026_synthetic.csv" --b-raceline "%ROOT%F1_Pipeline_Assets\tracks\qatar_grand_prix_raceline.json" ^
  --b-lap 80.362 --b-label "F1 2026 · OPTIMAL" --b-tag F1 --b-photo "%CAR_PNG%" ^
  --sections 0,880,1450,1950,2300,2700,3450,3950,4600 --zoom 28 --track-name "Qatar Grand Prix" --out "%OUTMP4%" %DBG%
if errorlevel 1 goto :err
echo Done. -^> %OUTMP4%
exit /b 0
:err
echo FAILED with errorlevel %errorlevel%
exit /b 1
