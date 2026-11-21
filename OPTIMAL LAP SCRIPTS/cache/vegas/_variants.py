import json, numpy as np, sys
d = "cache/vegas/"
o = json.load(open(d + "outline_raw.json"))
out, inn = np.array(o["outer"]), np.array(o["inner"])
m = np.array([-1.0, 1.0])
V = {"orig": (out, inn), "rev": (inn[::-1], out[::-1]),
     "mir": (inn * m, out * m), "mirrev": ((out * m)[::-1], (inn * m)[::-1])}
for k, (a, b) in V.items():
    json.dump(dict(o, outer=a.tolist(), inner=b.tolist()), open(d + f"outline_{k}.json", "w"))
print(list(o.keys()), len(out))
