@echo off
setlocal enabledelayedexpansion

rem ============================================================================
rem Las Vegas GP 2026 optimal lap + 3D Sphere (2026-11-20).
rem Track = user's 2023_Las_Vegas_street_circuit.svg (drawn twice -> parse copy cache\vegas\vegas_parse.svg),
rem 6201 m, 15 m wide. Line v2 2026-11-20 = apex-touch optimiser on smoothed centreline base (cache\vegas\v2_final.json,
rem cda 0.641 cl 4.2 rho 1.1537, SUPERCLIP_MEASURED, MU_LONG 2.1,
rem GRIP_MAP refit on v2 line; FP1/FP2 2026 wet -> no dry check). Sim lap 91.125 (v1 92.379, backups cache\vegas\*_v1_backup).
rem 3D Sphere: raceline_video --export-camera -> Blender (blender\landmark_render.py) -> --landmark-frames.
rem Spec docs\superpowers\specs\2026-11-20-vegas-sphere-3d-design.md
rem   set PREVIEW=1  -> only the Sphere pass (MAX_SECONDS 35) to vegas_sphere_preview.mp4
rem ============================================================================

set "PYTHON=C:\Users\91910\AppData\Local\Programs\Python\Python310\python.exe"
set "BLENDER=C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"
set "ROOT=%~dp0"
set "OUTLINE=%ROOT%F1_Pipeline_Assets\tracks\las_vegas_grand_prix_outline.json"
set "RACELINE=%ROOT%F1_Pipeline_Assets\tracks\las_vegas_grand_prix_raceline.json"
set "CSV=%ROOT%F1_Pipeline_Assets\exports\las_vegas_2026_synthetic.csv"
rem elevation panel removed 2026-11-20 (user: Vegas is flat; it faded the Sphere)
set "CAMS=%ROOT%cache\vegas\cam.json"
set "LMS=%ROOT%cache\vegas\landmarks.json"
set "FRAMES=%ROOT%cache\vegas\sphere_frames"
set "OUTMP4=%ROOT%las_vegas_grand_prix_2026_optimal_lap.mp4"
set "CUT="
if "%PREVIEW%"=="1" (
  set "OUTMP4=%ROOT%cache\vegas\vegas_sphere_preview.mp4"
  set "CUT=--max-seconds 35"
)
if "%LABEL%"=="" set "LABEL=91.125"
set "VID=--outline "%OUTLINE%" --raceline "%RACELINE%" --telemetry-csv "%CSV%" --track-name "Las Vegas Grand Prix" --zoom 28"

echo === 1. Camera export (no video) ===
"%PYTHON%" "%ROOT%raceline_video.py" %VID% --export-camera "%CAMS%"
if errorlevel 1 goto :err

echo === 2. Blender: 3D Sphere frames ===
if exist "%FRAMES%\manifest.json" del "%FRAMES%\manifest.json"
"%BLENDER%" -b --factory-startup --python-exit-code 1 -P "%ROOT%blender\landmark_render.py" -- --cams "%CAMS%" --landmarks "%LMS%" --out "%FRAMES%"
if errorlevel 1 goto :err

echo === 3. Render with the Sphere composited ===
"%PYTHON%" "%ROOT%raceline_video.py" %VID% --display-laptime %LABEL% --landmark-frames "%FRAMES%" %CUT% --out "%OUTMP4%" %EXTRA%
if errorlevel 1 goto :err

echo Done. -^> %OUTMP4%
exit /b 0

:err
echo FAILED with errorlevel %errorlevel%
exit /b 1
