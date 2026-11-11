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
CLEAN = ROOT / "data" / "processed" / "ds_salaries_clean.csv"
FIG_DIR = ROOT / "docs" / "figures"
BLUE, ORANGE = "#003f72", "#d9621f"

FIG_DIR.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(CLEAN)
usd_fmt = mticker.FuncFormatter(lambda x, _: f"${x/1000:.0f}k")

# 1 ---- Subgroup-size heatmap: role family x experience level ---------------
pivot = (df.groupby(["role_family", "experience_label"]).size().unstack(fill_value=0)
           .reindex(columns=L.EXPERIENCE_ORDER, fill_value=0))
pivot = pivot.loc[pivot.sum(axis=1).sort_values(ascending=False).index]
fig, ax = plt.subplots(figsize=(6.4, 3.4))
sns.heatmap(pivot, annot=True, fmt="d", cmap="Blues", linewidths=0.5, linecolor="white",
            cbar_kws={"label": "Rows"}, ax=ax)
ax.set_title("Subgroup sizes: role family x experience level\n(cells < 10 rows = unreliable)")
ax.set_xlabel(""); ax.set_ylabel("")
fig.tight_layout(); fig.savefig(FIG_DIR / "qa_1_subgroup_heatmap.png", dpi=180); plt.close(fig)

# 2 ---- Outlier check: box + strip of salary by experience ------------------
fig, ax = plt.subplots(figsize=(6.4, 3.6))
sns.boxplot(data=df, x="experience_label", y="salary_in_usd", order=L.EXPERIENCE_ORDER,
            color="#cfe0ef", fliersize=0, ax=ax)
normal, out = df[~df.is_salary_outlier], df[df.is_salary_outlier]
sns.stripplot(data=normal, x="experience_label", y="salary_in_usd", order=L.EXPERIENCE_ORDER,
              color=BLUE, size=2.5, alpha=0.45, jitter=0.25, ax=ax)
sns.stripplot(data=out, x="experience_label", y="salary_in_usd", order=L.EXPERIENCE_ORDER,
              color=ORANGE, size=5, jitter=0.1, ax=ax)
ax.yaxis.set_major_formatter(usd_fmt)
ax.set_xlabel(""); ax.set_ylabel("Salary (USD)")
ax.set_title(f"Salary by experience level - {len(out)} flagged outliers (orange)")
fig.tight_layout(); fig.savefig(FIG_DIR / "qa_2_salary_outliers.png", dpi=180); plt.close(fig)

# 3 ---- FX consistency: local salary vs USD salary (log-log scatter) ---------
top = df.salary_currency.value_counts().head(5).index.tolist()
fig, ax = plt.subplots(figsize=(6.4, 3.8))
rest = df[~df.salary_currency.isin(top)]
ax.scatter(rest.salary, rest.salary_in_usd, s=14, color="#aaaaaa", label="other currencies")
palette = sns.color_palette("tab10", len(top))
for cur, col in zip(top, palette):
    sub = df[df.salary_currency == cur]
    ax.scatter(sub.salary, sub.salary_in_usd, s=14, color=col, alpha=0.8, label=cur)
ax.set_xscale("log"); ax.set_yscale("log")
ax.set_xlabel("Salary in original currency (log)"); ax.set_ylabel("salary_in_usd (log)")
ax.set_title("Currency conversion check: each currency should form one tight line")
ax.legend(fontsize=7, ncol=2, frameon=False)
fig.tight_layout(); fig.savefig(FIG_DIR / "qa_3_fx_scatter.png", dpi=180); plt.close(fig)

print("Figures written to", FIG_DIR.relative_to(ROOT))
