# EDA Findings (Member 2)

All numbers come from `notebooks/01_eda.ipynb` and are listed in full in `docs/EDA_RESULTS.md`.
Default view = **52,437 non-duplicate rows**; salaries are `salary_in_usd`; "adjusted" means an OLS model on
log(salary) with robust (HC3) confidence intervals. Everything below is an **association in self-reported,
cross-sectional data** - not a cause, and not a prediction for any individual.

## Answers to the four decision questions

### Q1. How does salary vary by role family and experience level?
- **Experience is a strong, steady gradient.** Median salary: Entry $85,484, Mid $124,000, Senior $157,500,
  Executive $190,000 (Senior is about 1.8x Entry, Executive about 2.2x). Holding everything else fixed, Mid earns
  about 24% more than Entry, Senior 53% more, Executive 88% more.
- **Role family matters too.** Medians: ML / AI $173,000 > Management $158,000 ~ Software / IT Engineering
  $157,500 > Data Scientist $142,513 > Data Engineer $137,629 > Other $117,250 > Data Analyst $105,000 > Data
  Management $91,800. Compared with Data Analyst (same experience, year, employer location, ...), ML / AI is about
  +48%, Management +33%, Software / IT +32%, Data Scientist +23%, Data Engineer +18%, Data Management -12.5%.
- **Size of the effect:** experience level and role family each explain roughly 13-14% of the variation in
  salary ranks (epsilon-squared 0.140 and 0.129) - substantial, but most variation is left to other factors,
  mainly country (Q3). The full model explains R-squared = 0.32 of log-salary variance.
- **Highest cell:** Software / IT Engineering, Executive ($224k, n = 306). Lowest cells: Other / Entry ($63k, n = 181),
  then Data Management Entry and Mid ($75k / $79k).
- *Duplicates:* including them changes a typical reported cell median by only 1.7% (largest: Other / Executive, 19.2%).

### Q2. Is remote work associated with higher or lower pay?
- **Raw:** Remote and On-site have the same median ($140,000; n = 12,821 and 39,310); the chance that a random
  Remote salary exceeds a random On-site salary is 0.49 (0.50 = no difference). Hybrid looks much lower
  ($68,276) but has only 306 rows.
- **Adjusted:** Remote is **slightly lower, about 1.5-5% below On-site** (primary -2.6%, 95% CI -3.5% to -1.8%;
  -4.9% with duplicates, -1.5% without outliers, -3.0% for US employers only). So the data give **no support for a
  remote pay premium**.
- **Hybrid is not reliable:** -20% in the primary model, but -8% (CI -19.5% to +4.2%) among US employers. With
  306 rows, do not present a Hybrid conclusion.

### Q3. Which locations and company sizes pay most?
- **Country is the largest single factor.** Medians (countries with >= 100 rows): United States $147,300, Canada
  $120,000, Australia $113,562, Germany $84,210, United Kingdom $76,045, Netherlands $73,162, France $58,888,
  Spain $55,849, Austria $55,555, Lithuania $53,666, India $33,321.
- Holding role, experience, year and company size fixed, a US employer pays about **52% more** than a non-US one
  (CI +50.5% to +54.2%); relative to the US: Australia -7%, Canada -16%, Germany -34%, UK -38%, Netherlands -42%,
  France -52%, Spain -57%, Austria -57%, Lithuania -59%, India -69%.
- **Regions** (company region x experience, n >= 30): North America Senior median $161,800 vs Europe $87,500 vs
  Asia $54,547.
- **Company size:** Medium $140,000 (n = 50,855), Large $127,300 (n = 1,371), Small $75,648 (n = 211).
  Small is about **19-22% lower** than Medium under all four data views (robust, but only 211 rows). The
  Large-vs-Medium gap (-5.0% in the primary model) **disappears** with duplicates included (-0.8%) or for US
  employers only (-0.8%), so do not claim a Large-company penalty.

### Q4. How has salary changed over time (2020-2025)?
- **Raw medians jump, but mostly because the sample changed.** Raw: 2021 $82,528 -> 2022 $129,300 -> 2023
  $142,200 -> 2024 $140,000 -> 2025 $139,600. Over the same period the Senior share of rows went from 35% (2021)
  to 61-65% (2022-2023) and back to about 52% (2024-2025), and Software / IT Engineering rows went from 0.0% (2023)
  to 21.9% (2024) and 26.0% (2025).
- **Adjusted for role, experience, remote ratio, company size, US/non-US and employment type** (vs 2023): 2021
  -12.4%, 2022 -6.2%, 2024 +2.5%, 2025 +1.9% (2020: -3.8% but CI -15.2% to +9.1%, n = 75). So real movement is a
  **modest rise to 2023, then roughly flat (+2-3%)**.
- **Within role families, 2023 -> 2025 (adjusted):** Management +25.1% (CI +17.1% to +33.7%), Data Management +7.4%
  (CI -1.9% to +17.6%), ML / AI +4.1% (+1.1% to +7.3%), Data Analyst +1.7% (-1.2% to +4.6%), Data Engineer -0.7%
  (-3.6% to +2.3%), Data Scientist -5.4% (-8.4% to -2.3%). The raw changes look different (Data Scientist -11.2%, Data
  Analyst -4.7%) because experience mix shifted - another reason to show adjusted figures.
- **Caution on Management:** 152 rows in 2023 vs 2,572 in 2025; the kinds of titles in this group probably changed
  (e.g. more product/people managers). Treat the +25% as unexplained until the title mix is checked.

## Limitations to state in the report
1. **Self-reported, non-random sample.** United States = 84.5% of rows; Medium companies = 97%; Hybrid = 306 rows.
2. **Half of the raw rows are exact duplicates.** Main results use non-duplicates; key conclusions were re-checked with
   duplicates included (shown in `EDA_RESULTS.md`). The Large-company result is the one that changed.
3. **Uneven years:** 2020-2021 have 289 rows in total; the role mix changed sharply in 2024-2025.
4. **Role families come from keyword rules** on job titles, not from verified job descriptions; "Other" is 3.1% of rows.
5. **Round-number salaries** (e.g. $140,000 is the median of several groups) make medians coincide - differences under about 2-3% should
   not be over-interpreted.
6. **Associations, not causes.** The adjusted models leave out skills, education, employer name, bonus/equity and
   exact location, which are not in the data (R-squared 0.32).
7. **Inference assumes independent rows;** with no respondent ID this cannot be verified, so confidence intervals are
   probably somewhat too narrow.

## Suggested report text (edit freely)
> Using 52,437 non-duplicate salary records (2020-2025), we find that pay rises steadily with seniority (median
> $85k for Entry to $190k for Executive) and differs by role family (median $173k for ML / AI versus $105k for
> Data Analyst). Employer country is the dominant factor: after holding role, experience and year fixed, US employers
> pay about 52% more than non-US employers. Remote work is not associated with higher pay (about 1.5-5% lower than on-site
> in adjusted models), and the Hybrid group is too small to interpret. Apparent year-over-year jumps in raw medians
> largely reflect changes in the sample mix; adjusted for role and seniority, pay was roughly flat (+2-3%) after 2023.
> These are associations in self-reported data and do not imply that changing any one factor would change an
> individual's salary.

## Implications for the dashboard (for Member 3)
- Offer an **adjusted vs raw** toggle where it matters (year trend, remote), and always show **n** with every statistic.
- Default filters should exclude duplicates; a "include duplicates" switch lets users see the effect.
- **Mask or warn** below 30 rows - this removes Hybrid detail, most countries and most 2020-2021 cells.
- Strong visual stories: role x experience heatmap, country dot plot (raw + adjusted), year-effect dot plot,
  experience-mix heatmap by year (explains the raw jump).

## Figures (in `docs/figures/`)
| File | Shows |
|---|---|
| `eda_q1_heatmap_role_experience.png` | Median salary, role family x experience (n shown) |
| `eda_q1_box_role_family.png` | Salary distribution by role family |
| `eda_q2_box_remote_experience.png` | Salary by experience and remote ratio |
| `eda_q2_adjusted_remote.png` | Adjusted remote effect under four data views |
| `eda_q3_country_dots.png` | Raw median and adjusted gap vs US, by country |
| `eda_q3_heatmap_region_experience.png` | Median salary, region x experience |
| `eda_q4_heatmap_role_year.png` | Median salary, role family x year |
| `eda_q4_mix_heatmap.png` | Experience and role mix by year |
| `eda_q4_adjusted_year_effect.png` | Adjusted year effect vs 2023 |
