# Data Dictionary - `data/processed/ds_salaries_clean.csv`

607 rows x 26 columns. One row = one anonymous, self-reported annual salary for a data/IT role in a given
year. There is no person ID, so rows cannot be linked across years.

**Origin:** `orig` = copied from the raw file, `derived` = created by `src/data_cleaning.py`.

| Column | Type | Origin | Meaning / values |
|---|---|---|---|
| `record_id` | int | derived | Row key 1..607 (not a person ID) |
| `work_year` | int | orig | 2020, 2021, 2022 |
| `experience_level` | str | orig | EN, MI, SE, EX |
| `experience_label` | str | derived | Entry, Mid, Senior, Executive |
| `employment_type` | str | orig | FT, PT, CT, FL |
| `employment_label` | str | derived | Full-time, Part-time, Contract, Freelance |
| `job_title` | str | orig | 50 raw titles (use for drill-down) |
| `role_family` | str | derived | Data Scientist, Data Analyst, Data Engineer, ML / AI, Management, Other (mapping in `src/lookups.py`) |
| `salary` | int | orig | Gross annual salary in the original currency |
| `salary_currency` | str | orig | ISO-4217 code (17 currencies) |
| `salary_in_usd` | int | orig | `salary` converted to USD - **use this for all comparisons** |
| `employee_residence` | str | orig | Country where the employee lives (ISO-2) |
| `employee_country` | str | derived | Country name |
| `employee_iso3` | str | derived | ISO alpha-3 (for choropleth maps) |
| `employee_region` | str | derived | Continent-level region |
| `company_location` | str | orig | Country of the employer (ISO-2) |
| `company_country` | str | derived | Country name |
| `company_iso3` | str | derived | ISO alpha-3 (for choropleth maps) |
| `company_region` | str | derived | Continent-level region |
| `same_country` | bool | derived | `employee_residence == company_location` (91.6% True) |
| `remote_ratio` | int | orig | 0, 50, 100 (% of work done remotely) |
| `remote_label` | str | derived | On-site, Hybrid, Remote |
| `company_size` | str | orig | S, M, L |
| `company_size_label` | str | derived | Small, Medium, Large |
| `is_duplicate` | bool | derived | Identical to an earlier row on all 11 original fields (42 rows). Kept, flagged. |
| `is_salary_outlier` | bool | derived | Outside 1.5 x IQR fences within its experience level (13 rows). Kept, flagged. |

## Usage notes for Members 2 and 3

- **Default view** should include all rows; offer duplicates/outliers as a toggle rather than deleting them.
- **Filters** map directly to: `role_family` (+ `job_title` drill-down), `experience_label`, `company_region`
  / `company_country`, `remote_label`, `work_year`, `company_size_label`, `employment_label`.
- **Map:** join on `company_iso3`. 42 of 50 company countries have < 10 rows - grey them out or show a
  "low sample" marker.
- **Known weak cells:** Executive (26 rows), non-full-time (19 rows), `role_family = Other` (1 row),
  Management x Entry (0 rows) and Management x Mid (5 rows). Warn users before showing statistics for these.
