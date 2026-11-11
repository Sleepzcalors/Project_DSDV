"""Sanity checks on the processed dataset.

Run from the repo root:   python tests/test_cleaning.py     (or `pytest` if installed)
"""
from pathlib import Path
import pandas as pd

CLEAN = Path(__file__).resolve().parents[1] / "data" / "processed" / "ds_salaries_clean.csv"
RAW = Path(__file__).resolve().parents[1] / "data" / "raw" / "ds_salaries.csv"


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
