#!/bin/sh
# model selection on the g-g shape QE: line optimised WITH that shape, then all other params refit; compare rms vs real trace
cd "$(dirname "$0")"; R=../..
for QE in "$@"; do
  cp bike_long_fit_f1line.json bike_long_fit.json; cp bike_lat_fit_f1line.json bike_lat_fit.json
  python -I -c "import json;d=json.load(open('bike_long_fit.json'));d['QE']=$QE;json.dump(d,open('bike_long_fit.json','w'),indent=1)"
  python -I _opt_line_bike.py --base $R/cache/qatar/cbase.json --init-knots $R/cache/qatar/cbase_knots.npy --outline $R/F1_Pipeline_Assets/tracks/qatar_grand_prix_outline.json --cda 0 --cl 0 --rho 0 --margin 0.5 --apex-w 1.5 --out qe$QE > opt_qe$QE.log 2>&1
  QE_FIX=$QE python -I _bike_fit_lap.py qe${QE}_rl.json qe$QE > fit_qe$QE.log 2>&1
  cp bike_long_fit.json bike_long_fit_qe$QE.json; cp bike_lat_fit.json bike_lat_fit_qe$QE.json
  echo "QE $QE: $(head -1 fit_qe$QE.log)"
done
