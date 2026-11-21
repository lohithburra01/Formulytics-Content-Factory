cd "/d/f1_hot_lap/OPTIMAL LAP SCRIPTS"
for v in orig rev mir mirrev; do
  python sim_2026_lap.py --outline cache/vegas/outline_$v.json --raceline-out cache/vegas/dir_$v.json --csv-out cache/vegas/dir_$v.csv --reference-csv F1_Pipeline_Assets/exports/reference_2024_vegas_q.csv --rho 1.152 > cache/vegas/dir_$v.log 2>&1 &
done
wait; tail -n 3 cache/vegas/dir_*.log
