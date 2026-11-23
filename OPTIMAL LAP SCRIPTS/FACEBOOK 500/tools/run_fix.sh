#!/bin/bash
# Builds the remaining series in order; commits after each video. Log: FACEBOOK 500/series.log
cd "/d/f1_hot_lap/OPTIMAL LAP SCRIPTS/FACEBOOK 500"
PY=/c/Users/91910/AppData/Local/Programs/Python/Python310/python.exe
set -o pipefail
b() {
  echo "=== $1 $(date +%H:%M)"
  if $PY tools/build_dual.py --outdir "$1" --track "$2" --name "$3" --rho "$4" --a "$5" --b "$6" 2>&1 | grep -av calibrate; then
    git add "$1" ":!$1/f_*.png" 2>&1 | grep -av CRLF
    git commit -q -m "Facebook 500: $1 dual ($5 vs $6)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" </dev/null && git log --oneline -1
  else echo "BUILD FAILED $1 - not committed"; fi
}
# 2026: NORRIS is #1 (2025 champion)
b 04_hungary hungarian_grand_prix Hungary 1.17 "2020|Hungarian Grand Prix|Qualifying,44,73.447,HAMILTON 2020 · RECORD,2020,746" "2026|Hungarian Grand Prix|Qualifying,1,77.207,NORRIS 2026 · POLE,2026,768"
b 08_zandvoort dutch_grand_prix Zandvoort 1.19 "2021|Dutch Grand Prix|Qualifying,33,68.885,VERSTAPPEN 2021 · POLE,2021,752" "2026|Dutch Grand Prix|Qualifying,1,71.163,NORRIS 2026 · POLE,2026,768"
echo "=== ALL DONE $(date +%H:%M)"
