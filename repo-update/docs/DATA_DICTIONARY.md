# Data Dictionary - `data/processed/salaries_clean.csv`

105,434 rows x 27 columns, work years 2020-2025. One row = one anonymous, self-reported annual salary for a
data/IT role in a given year. There is no person ID, so rows cannot be linked across years.

**Origin:** `orig` = copied from the raw file `data/raw/salaries.csv`, `derived` = created by `src/data_cleaning.py`.

| Column | Type | Origin | Meaning / values |
|---|---|---|---|
| `record_id` | int | derived | Row key 1..105434 (not a person ID) |
| `work_year` | int | orig | 2020-2025 |
| `experience_level` | str | orig | EN, MI, SE, EX |
| `experience_label` | str | derived | Entry, Mid, Senior, Executive |
| `employment_type` | str | orig | FT, PT, CT, FL |
| `employment_label` | str | derived | Full-time, Part-time, Contract, Freelance |
| `job_title` | str | orig | 347 raw titles, exactly as in the source |
| `job_title_clean` | str | derived | Whitespace and typos fixed (e.g. "Data Analist" -> "Data Analyst"); 346 titles. Use for drill-down. |
| `role_family` | str | derived | Data Scientist, Data Analyst, Data Engineer, ML / AI, Data Management, Software / IT Engineering, Management, Other. Assigned by ordered keyword rules in `src/lookups.py` (first match wins); audit table in `CLEANING_LOG.md`. |
| `salary` | int | orig | Gross annual salary in the original currency |
| `salary_currency` | str | orig | ISO-4217 code (26 currencies, USD = 95% of rows) |
| `salary_in_usd` | int | orig | `salary` converted to USD at one fixed rate per currency-year - **use this for all comparisons** |
| `employee_residence` | str | orig | Country where the employee lives (ISO-2) |
| `employee_country` / `employee_iso3` / `employee_region` | str | derived | Country name / ISO alpha-3 / continent-level region |
| `company_location` | str | orig | Country of the employer (ISO-2) |
| `company_country` / `company_iso3` / `company_region` | str | derived | Country name / ISO alpha-3 (for choropleth maps) / region |
| `same_country` | bool | derived | `employee_residence == company_location` (99.9% True - see notes) |
| `remote_ratio` | int | orig | 0, 50, 100 (% of work done remotely) |
| `remote_label` | str | derived | On-site, Hybrid, Remote |
| `company_size` | str | orig | S, M, L |
| `company_size_label` | str | derived | Small, Medium, Large |
| `is_duplicate` | bool | derived | Identical to an earlier row on all 11 original fields: **52,997 rows (50.3%)**. Kept, flagged. |
| `is_salary_outlier` | bool | derived | Outside 1.5 x IQR fences within its experience level (fences computed on non-duplicate rows): 2,452 rows. Kept, flagged. |

## Recommended default view: exclude duplicates (52,437 rows)

Half of all rows are exact repeats, concentrated in 2022-2025 (33-56% per year; 2020-2021 have almost none).
Repeats may be a collection artifact or genuinely different people with identical records - the source has no ID,
so this cannot be settled. Therefore: analyse **without** `is_duplicate` rows by default, and report whether the
conclusions change when they are included (a toggle on the dashboard would show this nicely).

## Notes and known limits (for Members 2 and 3)

- **Year coverage is very uneven** (non-duplicate rows): 2020: 75, 2021: 214, 2022: 1,113, 2023: 4,537,
  2024: 27,686, 2025: 18,812. Treat 2020-2021 as anecdotal.
- **Composition changed over time.** "Software / IT Engineering" has 3 rows in 2020-2023 and ~11,000 in 2024-2025;
  "Management" has 33 rows before 2023 and ~5,800 in 2024-2025 (see `docs/figures/qa_4_year_heatmap.png`). Yearly median
  salary can therefore move because the *mix of roles* changed, not because pay changed. Compare years **within a
  role family** only, and prefer 2023-2025.
- **Geography:** United States = 84.5% of non-duplicate rows; only 27 of 92 company countries have >= 30 rows.
  Grey out the rest on the map. Kosovo uses the non-official code `XKX`, which some map libraries do not draw.
- **Residence vs. employer location are almost identical** (99.9% same country), so use `company_*` columns for
  geography; `employee_*` adds nothing.
- **Remote:** Hybrid has only 306 non-duplicate rows - warn users before showing detailed Hybrid breakdowns.
- **Company size:** Medium = 97% of rows; Small = 211 rows.
- **Executive** has 1,692 non-duplicate rows overall, but thin cells within some role families (see subgroup table).
- **Titles are broader than "data science"**: generic titles such as "Engineer", "Manager", "Associate" are
  frequent. `Other` holds 3.1% of rows.
- **No skills column** exists in this dataset.
- Salaries are right-skewed (non-duplicate median $139,475, max $800,000): report **medians**, not means.
