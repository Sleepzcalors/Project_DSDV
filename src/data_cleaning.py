"""Data-preparation pipeline for the Data Science Job Salaries dashboard.

Run from the repository root:

    python src/data_cleaning.py

Reads   data/raw/ds_salaries.csv
Writes  data/processed/ds_salaries_clean.csv
        docs/CLEANING_LOG.md   (every decision + row counts, regenerated each run)

Design rule: NOTHING is silently deleted. Questionable rows (duplicates,
salary outliers) are *flagged* with boolean columns so that the analysis and
the dashboard can include or exclude them explicitly.
"""
from pathlib import Path

import numpy as np
import pandas as pd

import lookups as L

ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "ds_salaries.csv"
OUT_PATH = ROOT / "data" / "processed" / "ds_salaries_clean.csv"
LOG_PATH = ROOT / "docs" / "CLEANING_LOG.md"

# ---- Pipeline switches (change here, re-run, and the log updates itself) ----
DROP_DUPLICATES = False   # False = keep and flag; True = remove flagged rows
IQR_FACTOR = 1.5          # Tukey fences for the salary-outlier flag
FX_SPREAD_WARN = 0.15     # warn if implied FX rate varies >15% inside a currency

log_steps = []            # (step, what we did, rows after, note)


def record(step: str, action: str, n_rows: int, note: str = "") -> None:
    log_steps.append((step, action, n_rows, note))


def md_table(df: pd.DataFrame) -> str:
    """Tiny markdown-table writer (avoids an extra dependency)."""
    cols = [df.index.name or ""] + [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for idx, row in df.iterrows():
        lines.append("| " + " | ".join([str(idx)] + [str(v) for v in row.values]) + " |")
    return "\n".join(lines)


def main() -> None:
    # ------------------------------------------------------------------ 1
    df = pd.read_csv(RAW_PATH)
    n_raw = len(df)
    record("1. Load", f"Read `{RAW_PATH.name}` ({df.shape[1]} columns)", len(df))

    # ------------------------------------------------------------------ 2
    unnamed = [c for c in df.columns if c.startswith("Unnamed")]
    df = df.drop(columns=unnamed)
    df.insert(0, "record_id", np.arange(1, len(df) + 1))
    record("2. Index", f"Dropped export index column {unnamed}; added stable `record_id` (1..N)",
           len(df), "No employee ID exists in the source, so record_id is only a row key.")

    # ------------------------------------------------------------------ 3
    n_missing = int(df.isna().sum().sum())
    assert n_missing == 0, f"Unexpected missing values: {n_missing}"
    assert set(df.experience_level) <= set(L.EXPERIENCE_LABELS)
    assert set(df.employment_type) <= set(L.EMPLOYMENT_LABELS)
    assert set(df.company_size) <= set(L.COMPANY_SIZE_LABELS)
    assert set(df.remote_ratio) <= set(L.REMOTE_LABELS)
    assert df.work_year.between(2020, 2022).all()
    assert (df.salary > 0).all() and (df.salary_in_usd > 0).all()
    usd = df[df.salary_currency == "USD"]
    assert (usd.salary == usd.salary_in_usd).all(), "USD rows must have salary == salary_in_usd"
    record("3. Validate", "Checked missing values, allowed codes, year range, positive salaries, "
           "USD rows consistent", len(df), f"Missing values: {n_missing}. All checks passed.")

    # FX consistency: implied rate = salary_in_usd / salary should be stable per currency
    fx = (df.assign(fx=df.salary_in_usd / df.salary)
            .groupby("salary_currency")["fx"].agg(["min", "median", "max", "count"]))
    fx["count"] = fx["count"].astype(int)
    fx["spread_%"] = ((fx["max"] / fx["min"] - 1) * 100).round(1)
    fx_flag = fx[fx["spread_%"] > FX_SPREAD_WARN * 100]
    record("3b. FX check", "Computed implied FX rate (`salary_in_usd / salary`) per currency",
           len(df), "All currencies within the tolerance; `salary_in_usd` is trusted as the "
           "comparison field." if fx_flag.empty else f"Check currencies: {list(fx_flag.index)}")

    # ------------------------------------------------------------------ 4
    df["experience_label"] = df.experience_level.map(L.EXPERIENCE_LABELS)
    df["employment_label"] = df.employment_type.map(L.EMPLOYMENT_LABELS)
    df["company_size_label"] = df.company_size.map(L.COMPANY_SIZE_LABELS)
    df["remote_label"] = df.remote_ratio.map(L.REMOTE_LABELS)
    record("4. Decode", "Added readable labels for experience, employment type, company size, remote ratio",
           len(df), "Original coded columns are kept so nothing is lost.")

    # ------------------------------------------------------------------ 5
    for side, src in (("employee", "employee_residence"), ("company", "company_location")):
        df[f"{side}_country"] = df[src].map(lambda c: L.COUNTRIES[c][0])
        df[f"{side}_iso3"] = df[src].map(lambda c: L.COUNTRIES[c][1])
        df[f"{side}_region"] = df[src].map(lambda c: L.COUNTRIES[c][2])
    df["same_country"] = df.employee_residence == df.company_location
    record("5. Geography", "Mapped ISO-2 codes to country name, ISO-3 (for choropleth) and region; "
           "added `same_country` flag", len(df),
           f"{df.same_country.mean():.1%} of rows have employee residence == company location.")

    # ------------------------------------------------------------------ 6
    df["role_family"] = df.job_title.map(L.ROLE_FAMILY)
    assert df.role_family.notna().all(), "Unmapped job titles"
    record("6. Role taxonomy", f"Grouped {df.job_title.nunique()} raw job titles into "
           f"{df.role_family.nunique()} role families (`role_family`)", len(df),
           "Raw `job_title` is kept for drill-down. Mapping lives in `src/lookups.py`.")

    # ------------------------------------------------------------------ 7
    key = ["work_year", "experience_level", "employment_type", "job_title", "salary",
           "salary_currency", "salary_in_usd", "employee_residence", "remote_ratio",
           "company_location", "company_size"]
    df["is_duplicate"] = df.duplicated(subset=key, keep="first")
    n_dup = int(df.is_duplicate.sum())
    if DROP_DUPLICATES:
        df = df[~df.is_duplicate].copy()
        dup_note = f"{n_dup} repeated rows REMOVED (DROP_DUPLICATES=True)."
    else:
        dup_note = (f"{n_dup} repeated rows kept and flagged. The source has no respondent ID, so "
                    "identical rows can be different people with the same round salary. "
                    "Run a sensitivity check (with vs. without) in the EDA.")
    record("7. Duplicates", "Flagged rows identical to an earlier row on all 11 original fields",
           len(df), dup_note)

    # ------------------------------------------------------------------ 8
    grp = df.groupby("experience_level")["salary_in_usd"]
    q1, q3 = grp.transform(lambda s: s.quantile(0.25)), grp.transform(lambda s: s.quantile(0.75))
    iqr = q3 - q1
    lo, hi = q1 - IQR_FACTOR * iqr, q3 + IQR_FACTOR * iqr
    df["is_salary_outlier"] = (df.salary_in_usd < lo) | (df.salary_in_usd > hi)
    record("8. Outliers", f"Flagged salaries outside Tukey fences ({IQR_FACTOR} x IQR) within each "
           "experience level", len(df),
           f"{int(df.is_salary_outlier.sum())} rows flagged, kept. Max salary = "
           f"${int(df.salary_in_usd.max()):,}. Inspect before reporting averages; prefer medians.")

    # ------------------------------------------------------------------ 9
    order = ["record_id", "work_year",
             "experience_level", "experience_label",
             "employment_type", "employment_label",
             "job_title", "role_family",
             "salary", "salary_currency", "salary_in_usd",
             "employee_residence", "employee_country", "employee_iso3", "employee_region",
             "company_location", "company_country", "company_iso3", "company_region",
             "same_country",
             "remote_ratio", "remote_label",
             "company_size", "company_size_label",
             "is_duplicate", "is_salary_outlier"]
    df = df[order]
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PATH, index=False)
    record("9. Export", f"Wrote `{OUT_PATH.relative_to(ROOT)}` ({df.shape[1]} columns)", len(df))

    write_log(df, fx, n_raw, n_dup)
    print(f"Clean dataset: {len(df)} rows x {df.shape[1]} cols -> {OUT_PATH.relative_to(ROOT)}")
    print(f"Log written  : {LOG_PATH.relative_to(ROOT)}")


def write_log(df: pd.DataFrame, fx: pd.DataFrame, n_raw: int, n_dup: int) -> None:
    out = ["# Cleaning Log", "",
           "_Generated by `src/data_cleaning.py` - do not edit by hand; change the pipeline and re-run._", "",
           f"**Raw rows:** {n_raw} | **Clean rows:** {len(df)} | **Rows flagged as duplicate:** {n_dup} | "
           f"**Rows flagged as salary outlier:** {int(df.is_salary_outlier.sum())}", "",
           "## Steps", "",
           "| Step | Action | Rows after | Note |", "|---|---|---|---|"]
    for step, action, n, note in log_steps:
        out.append(f"| {step} | {action} | {n} | {note} |")

    out += ["", "## Implied FX rates per currency (`salary_in_usd / salary`)", "",
            md_table(fx.rename_axis("currency").round(4)), ""]

    fam = (df.groupby(["role_family", "experience_label"]).size().unstack(fill_value=0)
             .reindex(columns=L.EXPERIENCE_ORDER, fill_value=0))
    fam["total"] = fam.sum(axis=1)
    out += ["## Subgroup sizes: role family x experience level", "",
            "Cells below ~10 rows are too small for stable comparisons - the dashboard should warn "
            "the user or hide them.", "",
            md_table(fam.rename_axis("role_family")), ""]

    out += ["## Other group sizes", ""]
    for col in ["work_year", "employment_label", "remote_label", "company_size_label", "company_region"]:
        vc = df[col].value_counts().rename("rows").to_frame().rename_axis(col)
        out += [f"**{col}**", "", md_table(vc), ""]

    top = (df.groupby("company_country").size().sort_values(ascending=False).head(10)
             .rename("rows").to_frame().rename_axis("company_country"))
    n_small = int((df.groupby("company_country").size() < 10).sum())
    out += ["**Top-10 company countries**", "", md_table(top), "",
            f"{n_small} of {df.company_country.nunique()} company countries have fewer than 10 rows "
            "- a choropleth should grey them out or show a 'low sample' marker.", ""]

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
