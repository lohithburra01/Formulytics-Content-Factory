#!/bin/bash
# Builds the remaining series in order; commits after each video. Log: FACEBOOK 500/series.log
cd "/d/f1_hot_lap/OPTIMAL LAP SCRIPTS/FACEBOOK 500"
PY=/c/Users/91910/AppData/Local/Programs/Python/Python310/python.exe
b() { # outdir track name rho A B
  echo "=== $1 $(date +%H:%M)"
  if $PY tools/build_dual.py --outdir "$1" --track "$2" --name "$3" --rho "$4" --a "$5" --b "$6" 2>&1 | grep -av calibrate; then
    git add "$1" ":!$1/f_*.png" 2>&1 | grep -av CRLF
    git commit -q -m "Facebook 500: $1 dual ($5 vs $6)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" </dev/null && git log --oneline -1
  fi
}
b 02_silverstone british_grand_prix Silverstone 1.18 "2020|British Grand Prix|Qualifying,44,84.303,HAMILTON 2020 · RECORD,2020,746" "2026|British Grand Prix|Qualifying,12,88.111,ANTONELLI 2026 · POLE,2026,768"
b 03_spa belgian_grand_prix Spa 1.15 "2025|Belgian Grand Prix|Qualifying,4,100.562,NORRIS 2025 · RECORD,2025,800" "2026|Belgian Grand Prix|Qualifying,12,104.361,ANTONELLI 2026 · POLE,2026,768"
b 04_hungary hungarian_grand_prix Hungary 1.17 "2020|Hungarian Grand Prix|Qualifying,44,73.447,HAMILTON 2020 · RECORD,2020,746" "2026|Hungarian Grand Prix|Qualifying,4,77.207,NORRIS 2026 · POLE,2026,768"
b 05_austria austrian_grand_prix Austria 1.12 "2019|Austrian Grand Prix|Qualifying,16,63.003,LECLERC 2019 · POLE,2019,743" "2026|Austrian Grand Prix|Qualifying,63,66.113,RUSSELL 2026 · POLE,2026,768"
b 06_monza italian_grand_prix Monza 1.17 "2018|Italian Grand Prix|Qualifying,7,79.119,RAIKKONEN 2018 · POLE,2018,734" "2026|Italian Grand Prix|Qualifying,10,81.786,GASLY 2026 · POLE,2026,768"
b 07_canada canadian_grand_prix Canada 1.18 "2019|Canadian Grand Prix|Qualifying,5,70.240,VETTEL 2019 · RECORD,2019,743" "2026|Canadian Grand Prix|Qualifying,63,72.578,RUSSELL 2026 · POLE,2026,768"
b 08_zandvoort dutch_grand_prix Zandvoort 1.19 "2021|Dutch Grand Prix|Qualifying,33,68.885,VERSTAPPEN 2021 · POLE,2021,752" "2026|Dutch Grand Prix|Qualifying,4,71.163,NORRIS 2026 · POLE,2026,768"
b 09_catalunya catalunya_grand_prix Catalunya 1.17 "2024|Spanish Grand Prix|Qualifying,4,71.383,NORRIS 2024 · RECORD,2024,798" "2026|Barcelona Grand Prix|Qualifying,63,74.679,RUSSELL 2026 · POLE,2026,768"
echo "=== ALL DONE $(date +%H:%M)"
