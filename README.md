# Interactive Web-based Visualization for IT & Data Science Job Market and Salary Trends

Course project - IT135IU, International University (VNU-HCMC).
Interactive web dashboard that lets users explore how role, experience level, location and
remote-work arrangement relate to data/IT salaries (2020-2025).

## Team

| Member | Student ID | Role | Ownership |
|---|---|---|---|
| Mai Hoàng Gia Bảo (Leader) | [ITDSIU25005] | Data Engineer & Architecture | Problem framing, data acquisition/cleaning, repository, schedule |
| Vũ Tiến Dũng | [ITDSIU25012] | Data Analyst & Content Lead | Research questions, EDA, statistics, proposal/report writing |
| Huỳnh Bá Dũng | [ITDSIU25011] | UI/UX & Visualization Lead | Wireframes, chart selection, interaction design, dashboard UI |

## Data

- **Source:** Kaggle - [(https://www.kaggle.com/datasets/arnabchaki/data-science-salaries-2025/data)] (`salaries.csv`), 105,434 rows x 11 columns, work years 2020-2025.
- **Retrieved:** [14/10/2026] - **License:** [(http://opendatacommons.org/licenses/dbcl/1.0/)].
- The raw file is kept untouched in `data/raw/`. All changes happen in code, never by hand in the CSV.
- **About half of the rows (50.3%) are exact duplicates.** They are flagged (`is_duplicate`), not deleted. The
  default analysis view excludes them (52,437 rows). See `docs/DATA_DICTIONARY.md` for this and other limits.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/data_cleaning.py     # raw -> data/processed/salaries_clean.csv + docs/CLEANING_LOG.md
python tests/test_cleaning.py   # 9 sanity checks on the processed data
python src/qa_figures.py        # data-quality figures -> docs/figures/
```

## Repository layout

```
data/raw/          original CSV (do not edit)
data/processed/    cleaned dataset used by EDA and the dashboard
src/               lookups.py (labels, role rules, countries), data_cleaning.py (pipeline), qa_figures.py
tests/             sanity checks on the processed data
notebooks/         EDA notebooks (Member 2)
docs/              DATA_DICTIONARY, CLEANING_LOG (auto-generated), PROJECT_PLAN, figures/
```

## Which file to use

Use **`data/processed/salaries_clean.csv`** for everything downstream. Column meanings and known limits are in
[`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md). Every cleaning decision and row count is in
[`docs/CLEANING_LOG.md`](docs/CLEANING_LOG.md).

## Project conventions

- **Chart policy:** no line charts and no bar charts (histograms count as bars). Preferred types:
  heatmap, box/violin, strip/beeswarm, scatter/bubble, choropleth map, treemap/sunburst, dot-matrix.
- **Statistics:** report medians, not means, for salary (right-skewed, outliers up to $800k).
- **Duplicates:** default view = `is_duplicate == False`; check that key results hold when duplicates are included.
- **Small groups:** hide or warn on any subgroup with fewer than 30 rows (see the CLEANING_LOG tables).
- **Years:** 2020-2021 have under 300 usable rows and the role mix changed in 2024-2025 - compare years within a
  role family, and prefer 2023-2025.
- **Reproducibility:** fixed random seed (`SEED = 42`) wherever randomness is used; no manual edits to data.

## Git workflow

See [`docs/PROJECT_PLAN.md`](docs/PROJECT_PLAN.md) (branching, pull requests, schedule, hand-off checklist).
Nobody pushes directly to `main`: work on a branch, open a pull request, get one review, then merge.

## Data attribution & responsible use

Data comes from a public Kaggle dataset; attribution is given here and in the report. Respondents are
anonymous and not identified or re-identified. AI tools were used only for learning, drafting and
debugging; every number in the report is checked against the notebooks.
