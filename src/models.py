#src/models.py
#Cung cấp median CI, OLS-HC3, Wald test và các phép so sánh.
"""Shared statistics helpers used by the EDA notebook and the dashboard builder.

Keeping one copy here means the notebook and the dashboard can never report
different numbers for the same model.
"""
import numpy as np
import pandas as pd
from scipy import stats

# Reference levels of the adjusted model (the "baseline" every % is compared with).
CONTROLS = {"experience_label": "Entry", "role_family": "Data Analyst", "work_year": "2023",
            "company_size_label": "Medium", "market": "Non-US", "employment_label": "Full-time"}


def add_market(d: pd.DataFrame) -> pd.DataFrame:
    """Gom các công ty theo thị trường (US / Non-US), để dễ so sánh."""
    d = d.copy()
    d["market"] = np.where(d.company_country == "United States", "US", "Non-US")
    d["work_year"] = d["work_year"].astype(int)
    return d


def median_ci(x, z=1.96):
    """tính khoảng tin cậy (CI) 95% cho median bằng phương pháp dựa trên thứ tự quan sát."""
    x = np.sort(np.asarray(x, dtype=float))
    n = len(x)
    lo = max(int(np.floor((n - z * np.sqrt(n)) / 2)) - 1, 0)
    hi = min(int(np.ceil(1 + (n + z * np.sqrt(n)) / 2)) - 1, n - 1)
    return x[lo], x[hi]


# Tóm tắt: Tạo log salary, Tạo intercept, Dummy encode các biến kiểm soát.
# Thêm các biến trong extra, Ước lượng beta và covariance HC3, Lấy các hệ số cần kiểm định.
# Tính thống kê chi-square và p-value.
def ols_hc3(d, terms):
    """OLS of log(salary_in_usd) on categorical terms {column: reference level}; HC3 robust SEs.

    Returns (table, r_squared, n). Table rows are '<column>: <level>' with the % difference
    vs the reference level, its 95% CI and a two-sided p-value.
    """
    y = np.log(d["salary_in_usd"].to_numpy(dtype=float))
    parts = [pd.Series(1.0, index=d.index, name="const")]
    for col, ref in terms.items():
        if d[col].nunique() < 2:
            continue                                      # constant inside this subset
        dm = pd.get_dummies(d[col].astype(str), prefix=col, prefix_sep=": ").astype(float)
        dm = dm.drop(columns=f"{col}: {ref}")
        parts.append(dm)
    X = pd.concat(parts, axis=1)
    Xv = X.to_numpy()
    xtx_inv = np.linalg.pinv(Xv.T @ Xv)
    beta = xtx_inv @ Xv.T @ y
    resid = y - Xv @ beta
    h = np.einsum("ij,jk,ik->i", Xv, xtx_inv, Xv)
    w = (resid / np.clip(1 - h, 1e-6, None)) ** 2
    cov = xtx_inv @ (Xv.T * w) @ Xv @ xtx_inv
    se = np.sqrt(np.diag(cov))
    z = beta / se
    out = pd.DataFrame({
        "pct": np.expm1(beta) * 100,
        "ci_low": np.expm1(beta - 1.96 * se) * 100,
        "ci_high": np.expm1(beta + 1.96 * se) * 100,
        "p": 2 * (1 - stats.norm.cdf(np.abs(z))),
    }, index=X.columns)
    r2 = 1 - resid.var() / y.var()
    return out, r2, len(d)
# We use HC3 robust standard errors because salary data may have heteroskedasticity (phương sai thay đổi), 
# meaning the error variance is not constant across observations. HC3 adjusts the standard 
# errors to make statistical inference more robust. It does not move 
# bias from omitted varireables or turn observational data into causal evidence.

def k_label(v: float) -> str:
    """'$134,500' -> '135k' chuyển đổi giá trị thành dạng nghìn USD."""
    return f"{int(v / 1000 + 0.5)}k"


def wald_hc3(d, terms, extra):
    """Joint HC3 Wald test that the `extra` columns (name -> 0/1 array) are all zero.

    Used for interaction terms, e.g. Remote x experience level. Returns
    (chi2, degrees of freedom, p-value, {name: % effect}).
    """
    y = np.log(d["salary_in_usd"].to_numpy(dtype=float))
    parts = [pd.Series(1.0, index=d.index, name="const")]
    for col, ref in terms.items():
        if d[col].nunique() < 2:
            continue
        dm = pd.get_dummies(d[col].astype(str), prefix=col, prefix_sep=": ").astype(float)
        parts.append(dm.drop(columns=f"{col}: {ref}"))
    for name, v in extra.items():
        parts.append(pd.Series(np.asarray(v, dtype=float), index=d.index, name=name))
    X = pd.concat(parts, axis=1)
    Xv = X.to_numpy()
    xtx_inv = np.linalg.pinv(Xv.T @ Xv)
    beta = xtx_inv @ Xv.T @ y
    resid = y - Xv @ beta
    h = np.einsum("ij,jk,ik->i", Xv, xtx_inv, Xv)
    cov = xtx_inv @ (Xv.T * (resid / np.clip(1 - h, 1e-6, None)) ** 2) @ Xv @ xtx_inv
    idx = [list(X.columns).index(n) for n in extra]
    b = beta[idx]
    chi2 = float(b @ np.linalg.inv(cov[np.ix_(idx, idx)]) @ b)
    return chi2, len(idx), float(stats.chi2.sf(chi2, len(idx))), {n: float(np.expm1(beta[i]) * 100) for n, i in zip(extra, idx)}


# Đây là phương pháp kiểm tra phi tham số bổ sung.
# Ý tưởng: so sánh median của nhóm B với nhóm A bên trong các nhóm con có cùng đặc điểm.
def cell_median_ratio(d, var, a, b, cells, min_n=10):
    """Non-parametric check: median of `b` vs median of `a` inside each cell defined by `cells`,
    combined as a weighted geometric mean (weight = smaller group size). Returns (% difference, cells used)."""
    logs, w = [], []
    for _, g in d.groupby(cells, observed=True):
        ga, gb = g.loc[g[var] == a, "salary_in_usd"], g.loc[g[var] == b, "salary_in_usd"]
        if len(ga) >= min_n and len(gb) >= min_n:
            logs.append(np.log(gb.median() / ga.median()))
            w.append(min(len(ga), len(gb)))
    return (float(np.exp(np.average(logs, weights=w))) - 1) * 100, len(logs)
