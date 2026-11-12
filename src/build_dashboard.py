"""Build the self-contained dashboard: dashboard/template.html + data -> dashboard/index.html.

Run from the repository root:   python src/build_dashboard.py
Then open dashboard/index.html in a browser (no server, no internet needed).
"""
import json
from pathlib import Path

import pandas as pd

import lookups as L

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "salaries_clean.csv")

roles = df[~df.is_duplicate].groupby("role_family").salary_in_usd.median().sort_values(ascending=False).index.tolist()
labels = {
    "exp": L.EXPERIENCE_ORDER, "role": roles, "remote": L.REMOTE_ORDER, "size": L.COMPANY_SIZE_ORDER,
    "region": sorted(df.company_region.unique()), "years": [str(y) for y in sorted(df.work_year.unique())],
    "country": sorted(df.company_country.unique()),
}
ix = lambda col, order: df[col].map({v: i for i, v in enumerate(order)}).astype(int).tolist()
data = {
    "y": ix("work_year", sorted(df.work_year.unique())), "e": ix("experience_label", labels["exp"]),
    "r": ix("role_family", roles), "m": ix("remote_label", labels["remote"]),
    "s": ix("company_size_label", labels["size"]), "g": ix("company_region", labels["region"]),
    "c": ix("company_country", labels["country"]), "d": df.is_duplicate.astype(int).tolist(),
    "p": df.salary_in_usd.tolist(), "L": labels,
}
tpl = (ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
out = tpl.replace("/*DATA*/", "const DATA=" + json.dumps(data, separators=(",", ":")) + ";")
(ROOT / "dashboard" / "index.html").write_text(out, encoding="utf-8")
print(f"dashboard/index.html written: {len(out) / 1e6:.1f} MB, {len(df):,} rows")
