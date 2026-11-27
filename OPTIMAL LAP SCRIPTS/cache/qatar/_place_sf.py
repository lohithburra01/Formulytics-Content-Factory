"""Roll the Lusail outline so index 0 = the chequered S/F line in the user's SVG (render px (815,857) -> path coords via layer translate)."""
import json, re, sys, numpy as np
sys.path.insert(0, "."); import svg_to_outline as S
d = re.search(r'\sd="([^"]*)"', open("cache/qatar/lusail_parse.svg").read()).group(1)
raw = np.asarray(S.commands_to_polyline(S.parse_svg_path_d(d), S.BEZIER_SAMPLES_PER_SEG))
flag = np.array([815 + 405.60707, 857 + 126.99867])
i = int(np.argmin(np.linalg.norm(raw - flag, axis=1))); print("nearest raw pt", raw[i], "dist px", np.linalg.norm(raw[i]-flag))
p = S.y_flip(raw); p, sc = S.scale_to_length(p, 5419.0); c = p.mean(axis=0); fm = (S.y_flip(raw[i:i+1]) * sc - c)[0]
o = json.load(open("cache/qatar/outline_raw.json")); out, inn = np.array(o["outer"]), np.array(o["inner"]); mid = (out + inn) / 2
k = int(np.argmin(np.linalg.norm(mid - fm, axis=1))); print("outline idx of flag", k, "dist m", np.linalg.norm(mid[k]-fm))
o2 = dict(o, outer=np.roll(out, -k, 0).tolist(), inner=np.roll(inn, -k, 0).tolist())
json.dump(o2, open("F1_Pipeline_Assets/tracks/qatar_grand_prix_outline.json", "w"))
m2 = (np.array(o2["outer"]) + np.array(o2["inner"])) / 2
print("travel dir at S/F (m):", m2[3] - m2[0], " (SVG: flag->T1 is leftward = -x)")
