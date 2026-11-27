@echo off
setlocal enabledelayedexpansion

rem ============================================================================
rem Qatar GP (Lusail) 2026 optimal lap - PRE-FP1 (2026-11-27). Mexico method + apex-touch line.
rem Track = user's Lusail_International_Circuit_2023.svg, road = black stroke-10 path (parse copy
rem cache\qatar\lusail_parse.svg), 5419 m, 12 m wide, R>=9. CLOCKWISE = engine direction, no mirror.
rem S/F rolled to the SVG chequered flag (cache\qatar\_place_sf.py).
rem Line = apex-touch optimiser (cache\bahrain\_opt_line_2026.py --apex-w 1.5 --margin 0.3) on smoothed
rem centreline base -> cache\qatar\opt_rl.json. Knobs re-fitted on that line (cache\bahrain\_autofit_rl_in.py):
rem cda 0.627 cl 4.85 rho 1.2238, SUPERCLIP_MEASURED, MU_LONG 2.1, GRIP_MAP (cache\qatar\_fit_grip_map.py).
rem Ref 2025 Q pole PIA 1:19.387 (F1IH). Sim 79.935. Flat track -> no elevation panel.
rem ============================================================================

set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "ROOT=%~dp0"
set "OUTLINE=%ROOT%F1_Pipeline_Assets\tracks\qatar_grand_prix_outline.json"
set "RACELINE=%ROOT%F1_Pipeline_Assets\tracks\qatar_grand_prix_raceline.json"
set "CSV=%ROOT%F1_Pipeline_Assets\exports\qatar_2026_synthetic.csv"
set "REF=%ROOT%F1_Pipeline_Assets\exports\reference_2025_qatar_q.csv"
set "OUTMP4=%ROOT%qatar_grand_prix_2026_optimal_lap.mp4"
if "%LABEL%"=="" set "LABEL=80.362"

set SUPERCLIP_MEASURED=1
set MU_LONG=2.1
set "GRIP_MAP=746:846:1.0365;1066:1166:1.0983;1701:1801:1.0399;1857:1957:1.2205;2137:2237:0.9617;2535:2635:1.0104;2871:2971:0.9639;3085:3185:1.0760;3911:4011:0.9857;4134:4234:1.0119;4469:4569:0.9859;4876:4976:1.0102"

echo === Sim on the apex-touch line ===
"%PYTHON%" "%ROOT%sim_2026_lap.py" --outline "%OUTLINE%" --raceline-in "%ROOT%cache\qatar\opt_rl.json" --raceline-out "%RACELINE%" --csv-out "%CSV%" --reference-csv "%REF%" --rho 1.2238 --cda 0.627 --cl 4.850
if errorlevel 2 goto :err

echo === Render (zoom 28) ===
"%PYTHON%" "%ROOT%raceline_video.py" --outline "%OUTLINE%" --raceline "%RACELINE%" --telemetry-csv "%CSV%" --track-name "Qatar Grand Prix" --zoom 28 --display-laptime %LABEL% --out "%OUTMP4%" %EXTRA%
if errorlevel 1 goto :err

echo Done. -^> %OUTMP4%
exit /b 0

:err
echo FAILED with errorlevel %errorlevel%
exit /b 1
