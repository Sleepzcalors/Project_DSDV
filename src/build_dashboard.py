#src/build_dashboard.py
#Chuẩn bị dữ liệu, tính adjusted estimates và nhúng dữ liệu vào HTML.
#Luồng hoạt động: salaries_clean.csv -> build_dashboard.py -> template.html -> index.html
"""Build the self-contained dashboard: dashboard/template.html + data -> dashboard/index.html.

Run from the repository root:   python src/build_dashboard.py
Then open dashboard/index.html in a browser (no server, no internet needed).

The adjusted estimates shown in the "Remote & company" view are computed here with the same
model as the EDA notebook (src/models.py). They use all non-duplicate rows and do NOT change
with the dashboard filters.
"""
import json
from pathlib import Path

import pandas as pd

import lookups as L
from models import CONTROLS, add_market, ols_hc3

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "processed" / "salaries_clean.csv")

#tạo thứ tự role family theo median salary, giúp dashboard hiển thị nhóm nghề có mức lương trung vị cao trước.
roles = df[~df.is_duplicate].groupby("role_family").salary_in_usd.median().sort_values(ascending=False).index.tolist()
#Tập hợp tất cả nhãn cần dùng trong dashboard.
labels = {
    "exp": L.EXPERIENCE_ORDER, "role": roles, "remote": L.REMOTE_ORDER, "size": L.COMPANY_SIZE_ORDER,
    "region": sorted(df.company_region.unique()), "years": [str(y) for y in sorted(df.work_year.unique())],
    "country": sorted(df.company_country.unique()),
}
# Chuyển đổi các cột thành các chỉ số số nguyên để giảm kích thước JSON.
ix = lambda col, order: df[col].map({v: i for i, v in enumerate(order)}).astype(int).tolist()


# ---- Precomputed adjusted estimates (primary model: non-duplicate rows) ----
# lọc bỏ dữ liệu trùng lặp và chạy mô hình thống kê nhằm đo lường mức chênh lệch lương
nd = add_market(df[~df.is_duplicate])
terms = {"remote_label": "On-site", **CONTROLS}
t, _, _ = ols_hc3(nd, terms)


# trích xuất một dòng kết quả từ bảng thống kê table
# làm tròn các chỉ số (mức chênh lệch phần trăm và khoảng tin cậy) 
# đóng gói lại thành một từ điển (dictionary) gọn gàng để vẽ biểu đồ hoặc xuất báo cáo
def est(label, key, table=t, group="model"):
    r = table.loc[key]
    return {"label": label, "g": group, "pct": round(r.pct, 1), "lo": round(r.ci_low, 1), "hi": round(r.ci_high, 1)}


#tổng hợp danh sách các kết quả so sánh chênh lệch lương (theo hình thức làm việc, cấp bậc kinh nghiệm, quy mô/thị trường công ty và từng năm) vào một biến chung tên là adjusted
adjusted = [
    est("Remote vs On-site", "remote_label: Remote", group="All levels"),
    est("Hybrid vs On-site (n = 306)", "remote_label: Hybrid", group="All levels"),
]
terms_lvl = {k: v for k, v in terms.items() if k != "experience_label"}
for lvl in L.EXPERIENCE_ORDER:
    tl, _, _ = ols_hc3(nd[nd.experience_label == lvl], terms_lvl)
    adjusted.append(est(f"Remote vs On-site: {lvl}", "remote_label: Remote", tl, "By experience level"))
adjusted += [
    est("US vs non-US employer", "market: US", group="Company"),
    est("Small vs Medium company (n = 211)", "company_size_label: Small", group="Company"),
    est("Large vs Medium (not robust)", "company_size_label: Large", group="Company"),
]
adjusted += [est(f"{y} vs 2023", f"work_year: {y}", group="Year") for y in ["2020", "2021", "2022", "2024", "2025"]]

# ---- Story chapters: every number is computed here, from the same data and model ----
import numpy as np  # noqa: E402

med = lambda x: float(np.median(x))
story = {"n_all": int(len(df)), "n_nd": int(len(nd)), "dup_share": round(float(df.is_duplicate.mean()) * 100, 1),
         "median_all": med(df.salary_in_usd), "median_nd": med(nd.salary_in_usd)}
story["levels"] = [{"label": l, "median": med(nd.loc[nd.experience_label == l, "salary_in_usd"]),
                    "n": int((nd.experience_label == l).sum()),
                    "analyst_share": round(float((nd.loc[nd.experience_label == l, "role_family"] == "Data Analyst").mean()) * 100, 4)}
                   for l in L.EXPERIENCE_ORDER]
lv = [0.0] + [float(t.loc[f"experience_label: {l}", "pct"]) for l in L.EXPERIENCE_ORDER[1:]]
story["adj_steps"] = [round(((1 + lv[i] / 100) / (1 + lv[i - 1] / 100) - 1) * 100, 1) for i in range(1, 4)]
# Countries with >= 100 rows: raw gap and adjusted gap vs the United States (same model as the notebook)
cc = nd.company_country.value_counts()
top = cc[cc >= 100].index.tolist()
d3 = nd[nd.company_country.isin(top)]
tc, _, _ = ols_hc3(d3, {"company_country": "United States", "experience_label": "Entry", "role_family": "Data Analyst",
                        "work_year": "2023", "company_size_label": "Medium", "employment_label": "Full-time"})
tcu, _, _ = ols_hc3(d3, {"company_country": "United States"})   # same statistic, no controls
story["countries"] = sorted([{"c": c, "n": int(cc[c]), "raw": round(float(tcu.loc[f"company_country: {c}", "pct"]), 1),
                              "adj": round(float(tc.loc[f"company_country: {c}", "pct"]), 1)} for c in top if c != "United States"],
                            key=lambda r: r["adj"])
story["us_adj"] = round(float(t.loc["market: US", "pct"]), 1)
# Years: raw median vs 2023 and adjusted effect vs 2023, plus Senior share
m23 = med(nd.loc[nd.work_year == 2023, "salary_in_usd"])
tyu, _, _ = ols_hc3(nd, {"work_year": "2023"})                     # same statistic as "adj", no controls
story["years"] = []
for y in sorted(nd.work_year.unique()):
    g = nd[nd.work_year == y]
    story["years"].append({"y": int(y), "n": int(len(g)), "median": med(g.salary_in_usd), "raw": 0.0 if y == 2023 else round(float(tyu.loc[f"work_year: {y}", "pct"]), 1),
                           "adj": 0.0 if y == 2023 else round(float(t.loc[f"work_year: {y}", "pct"]), 1),
                           "senior": round(float((g.experience_label == "Senior").mean()) * 100, 1)})
# Management: title mix 2023 vs 2025, and the 2023->2025 change with and without job title held fixed
mg = nd[(nd.role_family == "Management") & nd.work_year.isin([2023, 2025])].copy()
terms_f = {"work_year": "2023", "experience_label": "Entry", "remote_label": "On-site",
           "company_size_label": "Medium", "market": "Non-US", "employment_label": "Full-time"}
r_raw = ols_hc3(mg, terms_f)[0].loc["work_year: 2025"]
cnt_t = mg.job_title_clean.value_counts()
mg["title_grp"] = np.where(mg.job_title_clean.map(cnt_t) >= 20, mg.job_title_clean, "(rarer titles)")
r_fix = ols_hc3(mg, {**terms_f, "title_grp": cnt_t.index[0]})[0].loc["work_year: 2025"]
story["mgmt"] = {"adj": round(float(r_raw.pct), 1), "fixed": round(float(r_fix.pct), 1),
                 "fixed_lo": round(float(r_fix.ci_low), 1), "fixed_hi": round(float(r_fix.ci_high), 1), "mix": {}}
for y in (2023, 2025):
    g = mg[mg.work_year == y]
    vc = g.job_title_clean.value_counts()
    story["mgmt"]["mix"][str(y)] = {"n": int(len(g)), "titles": [[t_, round(v / len(g) * 100, 1)] for t_, v in vc.head(4).items()]}

data = {
    "y": ix("work_year", sorted(df.work_year.unique())), "e": ix("experience_label", labels["exp"]),
    "r": ix("role_family", roles), "m": ix("remote_label", labels["remote"]),
    "s": ix("company_size_label", labels["size"]), "g": ix("company_region", labels["region"]),
    "c": ix("company_country", labels["country"]), "d": df.is_duplicate.astype(int).tolist(),
    "p": df.salary_in_usd.tolist(), "L": labels, "ADJ": adjusted, "STORY": story,
}
tpl = (ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
assert tpl.count("/*DATA*/") == 1, "template must contain exactly one /*DATA*/ marker"
out = tpl.replace("/*DATA*/", "const DATA=" + json.dumps(data, separators=(",", ":")) + ";")
(ROOT / "dashboard" / "index.html").write_text(out, encoding="utf-8")
print(f"dashboard/index.html written: {len(out) / 1e6:.1f} MB, {len(df):,} rows, {len(adjusted)} adjusted estimates")
