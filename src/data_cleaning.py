#src/data_cleaning.py
#Kiểm tra dữ liệu, chuẩn hóa, phân loại, gắn cờ duplicate và outlier.
"""Data-preparation pipeline for the salaries dashboard.

Run from the repository root:

    python src/data_cleaning.py

Reads   data/raw/salaries.csv
Writes  data/processed/salaries_clean.csv
        docs/CLEANING_LOG.md   (every decision + row counts, regenerated each run)

Design rule: NOTHING is silently deleted. Questionable rows (duplicates,
salary outliers) are *flagged* with boolean columns so that the analysis and
the dashboard can include or exclude them explicitly.
"""
from pathlib import Path #tìm đường dẫn file chính xác, không cần viết đường dẫn thủ công

import numpy as np #tạo ID và thực hiện tính toán số học
import pandas as pd #xử lý dataset dạng bảng

import lookups as L

ROOT = Path(__file__).resolve().parents[1] #đường dẫn của file Python hiện tại và chuyển đường dẫn thành đối tượng Path
RAW_PATH = ROOT / "data" / "raw" / "salaries.csv" #đường dẫn đến dữ liệu đầu vào
OUT_PATH = ROOT / "data" / "processed" / "salaries_clean.csv"#cleaning sau khi đã dọn
LOG_PATH = ROOT / "docs" / "CLEANING_LOG.md"

# ---- Pipeline switches (change here, re-run, and the log updates itself) ----
DROP_DUPLICATES = False   # False = keep and flag; True = remove flagged rows, chuyển mặc định không xóa duplicates
IQR_FACTOR = 1.5          # Tukey fences for the salary-outlier flag, tạo hàng rào vượt ngưỡng => outliers
FX_SPREAD_WARN = 0.15     # warn if implied FX rate varies >15% inside one currency-year, khi chuyển về đơn vị USD đánh dấu các nhóm vượt ngưỡng

ORIGINAL_COLS = ["work_year", "experience_level", "employment_type", "job_title", "salary",
                 "salary_currency", "salary_in_usd", "employee_residence", "remote_ratio",
                 "company_location", "company_size"] #các cột trong file Kaggle

log_steps = []            # (step, what we did, rows after, note)


def record(step: str, action: str, n_rows: int, note: str = "") -> None:
    log_steps.append((step, action, n_rows, note)) #hàm record lại các bước, bước nào, đã làm gì, số lượng rows còn lại, ghi chú


def md_table(df: pd.DataFrame) -> str:
    """Tiny markdown-table writer (avoids an extra dependency)."""
    cols = [df.index.name or ""] + [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for idx, row in df.iterrows():
        lines.append("| " + " | ".join([str(idx)] + [str(v) for v in row.values]) + " |")
    return "\n".join(lines) #chuyển DataFrame thành bảng Markdown để ghi vào log => Để ghi các bảng thống kê vào CLEANING_LOG.md mà không cần cài thêm thư viện tạo Markdown table.


def main() -> None: #dùng panda để đọc số cột và dòng
    # ------------------------------------------------------------------ 1
    df = pd.read_csv(RAW_PATH)
    n_raw = len(df) #đếm tổng số dòng trong file raw
    record("1. Load", f"Read `{RAW_PATH.name}` ({df.shape[1]} columns)", len(df)) #cột

    # ------------------------------------------------------------------ 2
    unnamed = [c for c in df.columns if c.startswith("Unnamed")] #duyệt qua các cột unamed = bỏ
    df = df.drop(columns=unnamed) #drop nếu có cột Unnamed
    assert list(df.columns) == ORIGINAL_COLS, f"Unexpected columns: {list(df.columns)}" #check đủ 11 cột chưa, chưa thì báo lỗi
    df.insert(0, "record_id", np.arange(1, len(df) + 1)) #QUAN TRỌNG, tạo record id và đánh số từ đầu tới cuối cho các dữ liệu, vì file raw không có ID của người trả lời nên record_id chỉ là key của dòng
    record("2. Key", "Checked the 11 expected columns; added stable `record_id` (1..N)", len(df),
           "The source has no respondent ID, so record_id is only a row key.")

    # ------------------------------------------------------------------ 3
    n_missing = int(df.isna().sum().sum())
    assert n_missing == 0, f"Unexpected missing values: {n_missing}"
    assert set(df.experience_level) <= set(L.EXPERIENCE_LABELS)
    assert set(df.employment_type) <= set(L.EMPLOYMENT_LABELS)
    assert set(df.company_size) <= set(L.COMPANY_SIZE_LABELS)
    assert set(df.remote_ratio) <= set(L.REMOTE_LABELS)
    assert df.work_year.between(2020, 2026).all()
    assert (df.salary > 0).all() and (df.salary_in_usd > 0).all()
    usd = df[df.salary_currency == "USD"]
    assert (usd.salary == usd.salary_in_usd).all(), "USD rows must have salary == salary_in_usd"
    record("3. Validate", "Checked missing values, allowed codes, year range, positive salaries, "
           "USD rows consistent", len(df),
           f"Missing values: {n_missing}. Years {df.work_year.min()}-{df.work_year.max()}. All checks passed.")

    # FX consistency: the implied rate (salary_in_usd / salary) should be stable inside a currency-year, ktra tính nhất quán
    fx = (df.assign(fx=df.salary_in_usd / df.salary)
            .groupby(["salary_currency", "work_year"])["fx"].agg(["min", "median", "max", "count"]))
    fx["spread_%"] = ((fx["max"] / fx["min"] - 1) * 100).round(1)
    n_fx_bad = int((fx["spread_%"] > FX_SPREAD_WARN * 100).sum())
    record("3b. FX check", "Computed implied FX rate (`salary_in_usd / salary`) per currency and year",
           len(df), f"{len(fx)} currency-year groups; {n_fx_bad} with spread > {FX_SPREAD_WARN:.0%}. "
           "`salary_in_usd` is trusted as the comparison field." if n_fx_bad == 0 else
           f"{n_fx_bad} currency-year groups exceed the spread tolerance - see table below.")

    # ------------------------------------------------------------------ 4
    #Chuyển mã thành nhãn bằng map
    df["experience_label"] = df.experience_level.map(L.EXPERIENCE_LABELS)
    df["employment_label"] = df.employment_type.map(L.EMPLOYMENT_LABELS)
    df["company_size_label"] = df.company_size.map(L.COMPANY_SIZE_LABELS)
    df["remote_label"] = df.remote_ratio.map(L.REMOTE_LABELS)
    record("4. Decode", "Added readable labels for experience, employment type, company size, remote ratio",
           len(df), "Original coded columns are kept so nothing is lost.")

    # ------------------------------------------------------------------ 5
    #xử lý thông tin địa lý: employee_residence và company_location thành country, iso3, region
    #Tại sao cần ISO-3? Vì thư viện bản đồ choropleth thường cần mã quốc gia chuẩn để xác định khu vực cần tô màu.
    for side, src in (("employee", "employee_residence"), ("company", "company_location")):
        df[f"{side}_country"] = df[src].map(lambda c: L.COUNTRIES[c][0])
        df[f"{side}_iso3"] = df[src].map(lambda c: L.COUNTRIES[c][1])
        df[f"{side}_region"] = df[src].map(lambda c: L.COUNTRIES[c][2])
    df["same_country"] = df.employee_residence == df.company_location
    record("5. Geography", "Mapped ISO-2 codes to country name, ISO-3 (for choropleth) and region; "
           "added `same_country` flag", len(df),
           f"{df.same_country.mean():.1%} of rows have employee residence == company location.")

    # ------------------------------------------------------------------ 6
    #Xử lý tiêu đề công việc: làm sạch và phân nhóm
    titles = pd.Series(df.job_title.unique())
    cleaned = titles.map(L.clean_title)
    n_fixed = int((titles != cleaned).sum())
    df["job_title_clean"] = df.job_title.map(dict(zip(titles, cleaned)))
    fam_map = {t: L.classify_role(t) for t in df.job_title_clean.unique()}
    df["role_family"] = df.job_title_clean.map(fam_map)
    record("6. Role taxonomy", f"Cleaned titles ({n_fixed} fixed: whitespace/typos) and grouped "
           f"{df.job_title_clean.nunique()} titles into {df.role_family.nunique()} role families "
           "with ordered keyword rules", len(df),
           f"`Other` holds {(df.role_family == 'Other').mean():.1%} of rows. Rules live in "
           "`src/lookups.py`; see the audit table below.")

    # ------------------------------------------------------------------ 7
    #Xử lý duplicate: đánh dấu các dòng giống nhau trên tất cả 11 cột gốc, giữ lại dòng đầu tiên và đánh dấu các dòng sau là duplicate
    df["is_duplicate"] = df.duplicated(subset=ORIGINAL_COLS, keep="first")
    n_dup = int(df.is_duplicate.sum())
    if DROP_DUPLICATES:
        df = df[~df.is_duplicate].copy()
        dup_note = f"{n_dup} repeated rows REMOVED (DROP_DUPLICATES=True)."
    else:
        dup_note = (f"{n_dup:,} repeated rows ({n_dup / n_raw:.1%}) kept and flagged. The source has no "
                    "respondent ID, so identical rows might be different people - but the share is far "
                    "too high to ignore. Analysis default: exclude flagged rows, and report whether "
                    "conclusions change when they are included.")
    record("7. Duplicates", "Flagged rows identical to an earlier row on all 11 original fields",
           len(df), dup_note)

    # ------------------------------------------------------------------ 8
    #Xử lý outlier: đánh dấu các dòng có salary vượt quá Tukey fences (1.5 x IQR) trong mỗi nhóm experience_level, dựa trên các hàng không duplicate
    base = df[~df.is_duplicate]                       # fences computed WITHOUT repeated rows
    q = base.groupby("experience_level")["salary_in_usd"].quantile([0.25, 0.75]).unstack()
    iqr = q[0.75] - q[0.25]
    lo = df.experience_level.map(q[0.25] - IQR_FACTOR * iqr)
    hi = df.experience_level.map(q[0.75] + IQR_FACTOR * iqr)
    df["is_salary_outlier"] = (df.salary_in_usd < lo) | (df.salary_in_usd > hi)
    record("8. Outliers", f"Flagged salaries outside Tukey fences ({IQR_FACTOR} x IQR) within each "
           "experience level (fences computed on non-duplicate rows)", len(df),
           f"{int(df.is_salary_outlier.sum()):,} rows flagged, kept. Max salary = "
           f"${int(df.salary_in_usd.max()):,}. Prefer medians when reporting.")

    # ------------------------------------------------------------------ 9
    #Ghi dữ liệu đã dọn dẹp ra file CSV, ghi log các bước vào file Markdown
    order = ["record_id", "work_year",
             "experience_level", "experience_label",
             "employment_type", "employment_label",
             "job_title", "job_title_clean", "role_family",
             "salary", "salary_currency", "salary_in_usd",
             "employee_residence", "employee_country", "employee_iso3", "employee_region",
             "company_location", "company_country", "company_iso3", "company_region",
             "same_country",
             "remote_ratio", "remote_label",
             "company_size", "company_size_label",
             "is_duplicate", "is_salary_outlier"]
    #Sắp xếp các cột theo thứ tự mong muốn, để dễ đọc và dễ phân tích hơn. Các cột quan trọng được đặt ở đầu, các cột flag được đặt ở cuối.
    df = df[order]
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PATH, index=False)
    record("9. Export", f"Wrote `{OUT_PATH.relative_to(ROOT)}` ({df.shape[1]} columns)", len(df))

    write_log(df, fx, n_raw, n_dup)
    print(f"Clean dataset: {len(df)} rows x {df.shape[1]} cols -> {OUT_PATH.relative_to(ROOT)}")
    print(f"Log written  : {LOG_PATH.relative_to(ROOT)}")


#Tạo bảng thống kê quy mô nhóm dữ liệu.
def size_table(df: pd.DataFrame, col: str, order=None) -> pd.DataFrame:
    """Row counts per category: all rows vs. non-duplicate rows."""
    allr = df.groupby(col).size().rename("rows")
    nd = df[~df.is_duplicate].groupby(col).size().rename("non_duplicate_rows")
    out = pd.concat([allr, nd], axis=1).fillna(0).astype(int)
    out["duplicate_share"] = (1 - out["non_duplicate_rows"] / out["rows"]).map("{:.0%}".format)
    if order is not None:
        out = out.reindex(order)
    else:
        out = out.sort_values("rows", ascending=False)
    return out.rename_axis(col)


#Hàm này ghi báo cáo quá trình cleaning vào docs/CLEANING_LOG.md.
def write_log(df: pd.DataFrame, fx: pd.DataFrame, n_raw: int, n_dup: int) -> None:
    nd = df[~df.is_duplicate]
    out = ["# Cleaning Log", "",
           "_Generated by `src/data_cleaning.py` - do not edit by hand; change the pipeline and re-run._", "",
           f"**Raw rows:** {n_raw:,} | **Clean rows:** {len(df):,} | **Rows flagged as duplicate:** {n_dup:,} "
           f"({n_dup / n_raw:.1%}) | **Non-duplicate rows:** {len(nd):,} | "
           f"**Rows flagged as salary outlier:** {int(df.is_salary_outlier.sum()):,}", "",
           "## Steps", "",
           "| Step | Action | Rows after | Note |", "|---|---|---|---|"]
    for step, action, n, note in log_steps:
        out.append(f"| {step} | {action} | {n:,} | {note} |")

    max_spread = float(fx["spread_%"].max())
    common = [c for c in df.salary_currency.value_counts().index if c != "USD"][:6]
    fx_year = (fx.reset_index().query("salary_currency in @common")
                 .pivot(index="salary_currency", columns="work_year", values="median").round(4))
    fx_year = fx_year.reindex(common).rename_axis("currency")
    fx_year.columns = [str(c) for c in fx_year.columns]
    out += ["", "## Currency conversion check",
            "", f"The implied rate (`salary_in_usd / salary`) varies by at most **{max_spread:.1f}%** inside any "
            "currency-year, i.e. each year uses one fixed rate per currency. Rates do drift between years "
            "(table below: USD per 1 unit, 6 most common non-USD currencies), which is expected. "
            "Figure `qa_3_fx_scatter.png` shows the same check visually.", "",
            md_table(fx_year.fillna("")), ""]

    out += ["## Rows per year (all vs. non-duplicate)", "",
            "Duplicates are concentrated in the newer years; 2020-2021 are thin either way.", "",
            md_table(size_table(df, "work_year", sorted(df.work_year.unique()))), ""]

    def pivot(d):
        p = (d.groupby(["role_family", "experience_label"]).size().unstack(fill_value=0)
               .reindex(columns=L.EXPERIENCE_ORDER, fill_value=0))
        p["total"] = p.sum(axis=1)
        return p.sort_values("total", ascending=False).rename_axis("role_family")
    out += ["## Subgroup sizes: role family x experience level (non-duplicate rows)", "",
            "Cells below ~30 rows are too small for stable comparisons - the dashboard should warn "
            "the user or hide them.", "", md_table(pivot(nd)), ""]

    out += ["## Role-family audit (review the rules in `src/lookups.py` against this)", ""]
    for fam in L.ROLE_FAMILIES:
        sub = df[df.role_family == fam]
        top = sub.job_title_clean.value_counts().head(6)
        out.append(f"- **{fam}** ({len(sub):,} rows, {sub.job_title_clean.nunique()} titles): "
                   + "; ".join(f"{k} ({v:,})" for k, v in top.items()))
    out.append("")

    out += ["## Other group sizes (all vs. non-duplicate)", ""]
    for col, order in [("experience_label", L.EXPERIENCE_ORDER), ("employment_label", None),
                       ("remote_label", L.REMOTE_ORDER), ("company_size_label", L.COMPANY_SIZE_ORDER),
                       ("company_region", None)]:
        out += [f"**{col}**", "", md_table(size_table(df, col, order)), ""]

    cc = size_table(df, "company_country").head(10)
    nd_counts = nd.groupby("company_country").size()
    out += ["**Top-10 company countries**", "", md_table(cc), "",
            f"{int((nd_counts < 30).sum())} of {df.company_country.nunique()} company countries have fewer "
            "than 30 non-duplicate rows - a choropleth should grey them out or show a 'low sample' marker.", ""]

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    main()
