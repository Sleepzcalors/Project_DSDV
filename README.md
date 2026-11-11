# Interactive Web-based Visualization for IT & Data Science Job Market and Salary Trends

Course project - IT135IU, International University (VNU-HCMC).
Interactive web dashboard that lets users explore how role, experience level, location and
remote-work arrangement relate to data-science salaries (2020-2022).

## Team

| Member | Student ID | Role | Ownership |
|---|---|---|---|
| Mai Hoàng Gia Bảo (Leader) | [ITDSIU25005] | Data Engineer & Architecture | Problem framing, data acquisition/cleaning, repository, schedule |
| Vũ Tiến Dũng | [ITDSIU25011] | Data Analyst & Content Lead | Research questions, EDA, statistics, proposal/report writing |
| Huỳnh Bá Dũng | [ITDSIU25012] | UI/UX & Visualization Lead | Wireframes, chart selection, interaction design, dashboard UI |

## Data

- **Source:** Kaggle - *Data Science Job Salaries* (`ds_salaries.csv`), 607 rows x 11 columns, 2020-2022.
- **Retrieved:** [14/10/2026] - **License:** [verify on the Kaggle dataset page and write it here].
- Raw file is kept untouched in `data/raw/`. All changes happen in code, never by hand in the CSV.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python src/data_cleaning.py     # raw -> data/processed/ds_salaries_clean.csv + docs/CLEANING_LOG.md
python tests/test_cleaning.py   # 7 sanity checks on the processed data
python src/qa_figures.py        # data-quality figures -> docs/figures/
```

## Repository layout

```
data/raw/          original CSV (do not edit)
data/processed/    cleaned dataset used by EDA and the dashboard
src/               lookups.py (mappings), data_cleaning.py (pipeline), qa_figures.py
tests/             sanity checks on the processed data
notebooks/         EDA notebooks (Member 2)
docs/              DATA_DICTIONARY, CLEANING_LOG (auto-generated), PROJECT_PLAN, figures/
```

## Which file to use

Use **`data/processed/ds_salaries_clean.csv`** for everything downstream. Column meanings are in
[`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md). Every cleaning decision and row count is in
[`docs/CLEANING_LOG.md`](docs/CLEANING_LOG.md).

## Project conventions

- **Chart policy:** no line charts and no bar charts (histograms count as bars). Preferred types:
  heatmap, box/violin, strip/beeswarm, scatter/bubble, choropleth map, treemap/sunburst, dot-matrix.
- **Statistics:** report medians, not means, for salary (right-skewed, outliers up to $600k).
- **Small groups:** hide or warn on any subgroup with fewer than 10 rows (see the CLEANING_LOG tables).
- **Reproducibility:** fixed random seed (`SEED = 42`) wherever randomness is used; no manual edits to data.

## Git workflow

See [`docs/PROJECT_PLAN.md`](docs/PROJECT_PLAN.md) (branching, pull requests, schedule, hand-off checklist).

## Data attribution & responsible use

Data comes from a public Kaggle dataset; attribution is given here and in the report. Respondents are
anonymous and not identified or re-identified. AI tools were used only for learning, drafting and
debugging; every number in the report is checked against the notebooks.
