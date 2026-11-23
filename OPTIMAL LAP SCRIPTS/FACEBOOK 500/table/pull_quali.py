"""Fastest qualifying lap (min of Q1/Q2/Q3, any driver) per race, 2018-2026, from Jolpica (Ergast mirror).
Writes quali_best.json {year: {circuitId: [secs, driver code, race name]}}."""
import json, os, time, requests
def secs(s):
    if not s: return None
    m, r = s.split(":") if ":" in s else ("0", s); return 60 * int(m) + float(r)
out = json.load(open("quali_best.json")) if os.path.exists("quali_best.json") else {}
for y in range(2018, 2027):
    if str(y) in out: continue
    res, off = [], 0
    while True:
        j = requests.get(f"https://api.jolpi.ca/ergast/f1/{y}/qualifying.json", params=dict(limit=100, offset=off), timeout=60).json()["MRData"]
        res += j["RaceTable"]["Races"]; off += 100; tot = int(j["total"]); time.sleep(0.4)
        if off >= tot: break
    best = {}
    for r in res:
        cid = r["Circuit"]["circuitId"]
        for q in r["QualifyingResults"]:
            for k in ("Q1", "Q2", "Q3"):
                t = secs(q.get(k))
                if t and (cid not in best or t < best[cid][0]): best[cid] = [t, q["Driver"]["code"], r["raceName"]]
    out[str(y)] = best; print(y, len(best), "circuits")
json.dump(out, open("quali_best.json", "w"), indent=0)
