"""Data-quality figures for the cleaned dataset.

Chart policy for this project: NO line charts and NO bar charts (histograms
count as bars). QA figures therefore use heatmaps, box/strip plots and scatter.

Run from the repository root:   python src/qa_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
import seaborn as sns

import lookups as L

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "processed" / "salaries_clean.csv"
FIG_DIR = ROOT / "docs" / "figures"
BLUE, ORANGE = "#003f72", "#d9621f"
SEED = 42                 # fixed seed for every random sample drawn below

FIG_DIR.mkdir(parents=True, exist_ok=True)
df_all = pd.read_csv(CLEAN)
df = df_all[~df_all.is_duplicate].copy()   # QA figures describe non-duplicate rows
usd_fmt = mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}k")

# 1 ---- Subgroup-size heatmap: role family x experience level ---------------
pivot = (df.groupby(["role_family", "experience_label"]).size().unstack(fill_value=0)
           .reindex(columns=L.EXPERIENCE_ORDER, fill_value=0))
pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).index]
fig, ax = plt.subplots(figsize=(6.8, 4.0))
sns.heatmap(pivot, annot=True, fmt="d", cmap="Blues", linewidths=0.5, linecolor="white",
            cbar_kws={"label": "Rows"}, ax=ax)
ax.set_title("Subgroup sizes (non-duplicate rows): role family x experience\n(cells < 30 rows = unreliable)")
ax.set_xlabel(""); ax.set_ylabel("")
fig.tight_layout(); fig.savefig(FIG_DIR / "qa_1_subgroup_heatmap.png", dpi=180); plt.close(fig)

# 2 ---- Outlier check: box (all rows) + strip (random sample) -----------------
sample = df.sample(n=min(3000, len(df)), random_state=SEED)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
sns.boxplot(data=df, x="experience_label", y="salary_in_usd", order=L.EXPERIENCE_ORDER,
            color="#cfe0ef", fliersize=0, ax=ax)
normal, out = sample[~sample.is_salary_outlier], sample[sample.is_salary_outlier]
sns.stripplot(data=normal, x="experience_label", y="salary_in_usd", order=L.EXPERIENCE_ORDER,
              color=BLUE, size=1.8, alpha=0.35, jitter=0.28, ax=ax)
sns.stripplot(data=out, x="experience_label", y="salary_in_usd", order=L.EXPERIENCE_ORDER,
              color=ORANGE, size=3.5, jitter=0.2, ax=ax)
ax.yaxis.set_major_formatter(usd_fmt)
ax.set_xlabel(""); ax.set_ylabel("Salary (USD)")
n_out_all = int(df.is_salary_outlier.sum())
ax.set_title(f"Salary by experience level (boxes: {len(df):,} non-duplicate rows)\n"
             f"points: random sample of {len(sample):,}; orange = flagged outliers ({n_out_all:,} in total)",
             fontsize=9)
fig.tight_layout(); fig.savefig(FIG_DIR / "qa_2_salary_outliers.png", dpi=180); plt.close(fig)

# 3 ---- FX consistency: local salary vs USD salary (log-log scatter) ---------
top = df.salary_currency.value_counts().head(6).index.tolist()
non_usd = df[df.salary_currency != "USD"]
fig, ax = plt.subplots(figsize=(6.4, 3.8))
rest = non_usd[~non_usd.salary_currency.isin(top)]
ax.scatter(rest.salary, rest.salary_in_usd, s=8, color="#aaaaaa", label="other currencies")
palette = sns.color_palette("tab10", len(top))
for cur, col in zip(top, palette):
    sub = df[df.salary_currency == cur]
    if cur == "USD":
        sub = sub.sample(n=min(2000, len(sub)), random_state=SEED)   # USD is ~95% of rows; sample it
    ax.scatter(sub.salary, sub.salary_in_usd, s=8, color=col, alpha=0.7, label=cur)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Salary in original currency (log)"); ax.set_ylabel("salary_in_usd (log)")
ax.set_title("Currency conversion check: each currency forms parallel lines (one rate per year)", fontsize=9)
ax.legend(fontsize=7, ncol=2, frameon=False)
fig.tight_layout(); fig.savefig(FIG_DIR / "qa_3_fx_scatter.png", dpi=180); plt.close(fig)

# 4 ---- Sample skew: role family x work year (heatmap of row counts) ----------
yr = (df.groupby(["role_family", "work_year"]).size().unstack(fill_value=0))
yr = yr.loc[yr.sum(axis=1).sort_values(ascending=False).index]
fig, ax = plt.subplots(figsize=(6.8, 4.0))
sns.heatmap(yr, annot=True, fmt="d", cmap="Blues", linewidths=0.5, linecolor="white",
            cbar_kws={"label": "Rows"}, ax=ax)
ax.set_title("Where the data is: role family x work year (non-duplicate rows)\n"
             "2020-2021 are thin; any trend before 2022 is unreliable", fontsize=9)
ax.set_xlabel(""); ax.set_ylabel("")
fig.tight_layout(); fig.savefig(FIG_DIR / "qa_4_year_heatmap.png", dpi=180); plt.close(fig)

print("Figures written to", FIG_DIR.relative_to(ROOT))
