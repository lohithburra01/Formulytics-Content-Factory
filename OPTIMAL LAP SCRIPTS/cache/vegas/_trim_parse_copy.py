"""Vegas SVG parse copy: the user's path is OPEN and its tail overshoots the start by ~122 units
(~380 m traced twice on the pit straight). Trim the tail at the point nearest the start; geometry unchanged."""
import sys, numpy as np; sys.path.insert(0, ".")
import svg_to_outline as S
src, dst = "cache/vegas/vegas.svg", "cache/vegas/vegas_parse.svg"
txt = open(src, encoding="utf-8").read()
p = np.array(S.commands_to_polyline(S.parse_svg_path_d(S._select_track_path_d(txt, src))))
tail = np.arange(len(p) // 2, len(p))
k = tail[np.argmin(np.linalg.norm(p[tail] - p[0], axis=1))]
print("trim at", k, "of", len(p), "residual gap", np.linalg.norm(p[k] - p[0]))
p = p[:k]
d = "M " + " L ".join(f"{x:.4f},{y:.4f}" for x, y in p) + " Z"
open(dst, "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg"><path style="fill:none;stroke:#000" d="{d}"/></svg>')
