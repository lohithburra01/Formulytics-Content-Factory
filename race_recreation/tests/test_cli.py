import csv, json, math
import numpy as np

import extract_positions
from tests.test_clicks import scene


def test_cli_writes_csv(tmp_path):
    a = np.linspace(0, 2 * math.pi, 2000, endpoint=False)
    tr = tmp_path / "c.csv"
    np.savetxt(tr, np.c_[500 * np.cos(a), 500 * np.sin(a)], delimiter=",", header="x,y", comments="")
    d = scene(); d["width"], d["height"] = 1920, 1080
    cj = tmp_path / "NOR_clicks.json"; cj.write_text(json.dumps(d))
    out = tmp_path / "p.csv"
    extract_positions.main([str(cj), "--track", str(tr), "--f", "1100", "--height", "0.95",
                            "--pitch-deg", "3", "--out", str(out)])
    rows = list(csv.DictReader(open(out)))
    assert {r["driver"] for r in rows} == {"NOR", "PIA"}
    assert len(rows) == 2 * 41
