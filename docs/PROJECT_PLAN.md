# Project Plan & Git Workflow (owner: Member 1 - Leader)

## 1. Schedule (matches the proposal)

| Weeks | Milestone | Lead | Done when |
|---|---|---|---|
| 1-2 | Topic approved, data acquired and cleaned, proposal submitted | M1 + M2 | `salaries_clean.csv` + CLEANING_LOG merged to `main` |
| 3-4 | EDA and statistical comparisons (role / experience / remote / year) | M2 | Notebook `01_eda.ipynb` answers the 4 decision questions with numbers |
| 5-6 | Three alternative layouts sketched, one selected | M3 | Wireframes reviewed by all three; layout decision recorded in an issue |
| 7-8 | Core dashboard (filters, distribution view, heatmap, summary table) | M1 + M3 | **Functional prototype - due the week after the midterm** |
| 9-10 | Optional features (salary estimator, choropleth map), usability review | M3 + M2 | 3-5 test users tried it; feedback logged in issues |
| 11-12 | Final testing, documentation, reproducibility check, presentation | All | Clean clone runs end-to-end; **final submission the week before the final exam** |

## 2. Member 1 checklist (Data Engineer & Architecture)

| Task | Status |
|---|---|
| Acquire raw dataset, record source | Done (add retrieval date + license to README) |
| Validate raw data (missing, codes, FX consistency) | Done - see CLEANING_LOG |
| Cleaning pipeline `src/data_cleaning.py` (re-runnable, no silent deletions); switched to `salaries.csv` | Done |
| Enrichment: labels, country names / ISO-3 / region, role families, flags | Done |
| Data dictionary + automated sanity tests | Done |
| QA figures (heatmap / box+strip / scatter - no line or bar) | Done |
| Create GitHub repo and push the project | Done (agreement: nobody pushes directly to `main`) |
| Invite M2 and M3, enable branch protection on `main`, create issues from the table above | **To do** |
| Verify dataset license on Kaggle, fill in README | **To do** |
| Review the role-family keyword rules with M2 (`src/lookups.py`, audit table in CLEANING_LOG) | **To do** |
| Dashboard skeleton (framework choice, app structure) | Next - weeks 7-8 |

## 2b. Member 2 checklist (Data Analyst & Content Lead)

| Task | Status |
|---|---|
| `notebooks/01_eda.ipynb`: four decision questions, tests, adjusted models, sensitivity checks | Done (draft - re-run and review) |
| Figures `docs/figures/eda_*.png` (heatmap / box / dot plots only) | Done |
| Numbers in `docs/EDA_RESULTS.md`, narrative in `docs/EDA_FINDINGS.md` | Done (review wording) |
| Check what is inside the `Management` family (2023 vs 2025 title mix) before quoting its +25% | **To do** |
| Review role-family keyword rules with M1 and agree the final list | **To do** |
| Turn `EDA_FINDINGS.md` into the report's Results and Limitations sections | **To do** |

## 3. Git workflow

- `main` - always runnable; only changed through pull requests (enable branch protection).
- Feature branches: `m1/data-cleaning`, `m2/eda-role-experience`, `m3/dashboard-heatmap` (member + topic).
- Commit messages: imperative and specific - `Add role_family mapping`, not `update`.
- Every PR needs one review from another member before merging. Keep PRs small (one topic).
- Never commit secrets, large files (> 50 MB) or hand-edited data; data changes go through `src/`.
- Do not edit `docs/CLEANING_LOG.md` by hand - re-run the pipeline to regenerate it.

## 4. Hand-off checklist

**To Member 2 (EDA):** use `data/processed/salaries_clean.csv`; read `docs/DATA_DICTIONARY.md` first.
Default view = non-duplicate rows (`is_duplicate == False`, 52,437 rows). Re-run key results with the
duplicates and the `is_salary_outlier` rows included and report whether conclusions change. Use medians.
Skip comparisons on groups under 30 rows. Compare years only within a role family (the role mix changed a lot
in 2024-2025).

**To Member 3 (visualization):** chart policy is **no line, no bar**. Suggested encodings:

| Question | Chart |
|---|---|
| Salary distribution by role / experience | Box or violin + strip/beeswarm |
| Role x experience salary | Heatmap (median salary; cell opacity or annotation = sample size) |
| Remote ratio vs salary | Strip/beeswarm or scatter with jitter |
| Country comparison | Choropleth on `company_iso3`, grey out n < 30 |
| Role composition by region/size | Treemap or sunburst |
| Change over years (2020-2022) | Line-free options: small-multiple box plots per year, or heatmap role x year |

Note: the proposal PDF (Section 6) lists an optional "year-over-year salary trend line" - switch it to the
small-multiple / heatmap option above so the proposal matches the chart policy.

## 5. Dataset change note (important for the final report)

The proposal PDF describes the earlier dataset (`ds_salaries.csv`, 607 rows, 2020-2022, no duplicates issue).
The project now uses `salaries.csv` (105,434 rows, 2020-2025, 50.3% exact duplicates). The final report and
presentation must describe **this** dataset: source/URL, retrieval date, license, row counts, the duplicate
decision and the limits listed in `DATA_DICTIONARY.md`.
