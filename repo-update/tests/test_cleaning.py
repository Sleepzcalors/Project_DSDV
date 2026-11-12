"""Sanity checks on the processed dataset.

Run from the repo root:   python tests/test_cleaning.py     (or `pytest` if installed)
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import lookups as L  # noqa: E402

CLEAN = ROOT / "data" / "processed" / "salaries_clean.csv"
RAW = ROOT / "data" / "raw" / "salaries.csv"


def load():
    return pd.read_csv(CLEAN)


def test_row_count_matches_raw_when_nothing_dropped():
    assert len(load()) == len(pd.read_csv(RAW))


def test_no_missing_values():
    assert load().isna().sum().sum() == 0


def test_record_id_unique():
    assert load().record_id.is_unique


def test_labels_cover_all_codes():
    d = load()
    assert d.experience_label.notna().all() and d.remote_label.notna().all()
    assert set(d.remote_label) == {"On-site", "Hybrid", "Remote"}


def test_every_row_has_geo_and_role_family():
    d = load()
    for c in ["employee_iso3", "company_iso3", "company_region", "role_family"]:
        assert d[c].notna().all(), c
    assert d.company_iso3.str.len().eq(3).all()
    assert set(d.role_family) <= set(L.ROLE_FAMILIES)


def test_role_rules_leave_few_unclassified():
    share_other = (load().role_family == "Other").mean()
    assert share_other < 0.10, f"'Other' share is {share_other:.1%} - check ROLE_RULES in lookups.py"


def test_known_typo_fixed():
    assert "Data Analist" not in set(load().job_title_clean)


def test_usd_rows_consistent():
    d = load()
    usd = d[d.salary_currency == "USD"]
    assert (usd.salary == usd.salary_in_usd).all()


def test_flags_are_boolean():
    d = load()
    for c in ["same_country", "is_duplicate", "is_salary_outlier"]:
        assert set(d[c].unique()) <= {True, False}


if __name__ == "__main__":
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
        print("PASS", t.__name__)
    print(f"{len(tests)} tests passed")
