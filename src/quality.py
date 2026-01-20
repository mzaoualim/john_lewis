
from __future__ import annotations

from datetime import date
from typing import List, Tuple

import pandas as pd

from .schema import required_columns


def run_quality_checks(df: pd.DataFrame, as_of: date | None = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    if as_of is None:
        as_of = date.today()

    issues: List[dict] = []

    n_rows = len(df)
    missing_cols = [c for c in required_columns() if c not in df.columns]
    if missing_cols:
        for c in missing_cols:
            issues.append({"issue_type": f"Missing required column: {c}", "severity": "Critical", "count": n_rows, "examples": "—"})

    # Basic missing values
    for c in required_columns():
        if c in df.columns:
            cnt = int(df[c].isna().sum())
            if cnt > 0:
                issues.append({"issue_type": f"Missing values: {c}", "severity": "High" if c in ["lot_id", "production_date", "line"] else "Medium", "count": cnt, "examples": "—"})

    # Duplicates
    if "lot_id" in df.columns:
        dup = df["lot_id"].duplicated(keep=False)
        cnt = int(dup.sum())
        if cnt:
            ex = df.loc[dup, "lot_id"].head(5).tolist()
            issues.append({"issue_type": "Duplicate lot_id", "severity": "High", "count": cnt, "examples": ", ".join(map(str, ex))})

    # Date coherence
    if "production_date" in df.columns and "capa_due_date" in df.columns:
        prod = pd.to_datetime(df["production_date"], errors="coerce")
        due = pd.to_datetime(df["capa_due_date"], errors="coerce")
        bad = (due.notna()) & (prod.notna()) & (due.dt.date < prod.dt.date)
        cnt = int(bad.sum())
        if cnt:
            ex = df.loc[bad, "lot_id"].head(5).tolist() if "lot_id" in df.columns else []
            issues.append({"issue_type": "CAPA due date before production date", "severity": "High", "count": cnt, "examples": ", ".join(map(str, ex))})

    # Spec checks
    for metric, lo, hi in [("qc_moisture", 0, 30), ("qc_length_mm", 10, 250)]:
        if metric in df.columns:
            v = pd.to_numeric(df[metric], errors="coerce")
            bad = (v < lo) | (v > hi)
            cnt = int(bad.sum())
            if cnt:
                issues.append({"issue_type": f"Out of plausible range: {metric}", "severity": "Low", "count": cnt, "examples": "—"})

    # NC consistency
    if "nc_flag" in df.columns and "nc_type" in df.columns:
        nc = df["nc_flag"].astype(bool)
        miss_type = nc & (df["nc_type"].isna() | (df["nc_type"].astype(str).str.strip() == "") | (df["nc_type"].astype(str) == "—"))
        cnt = int(miss_type.sum())
        if cnt:
            issues.append({"issue_type": "nc_flag=True but nc_type missing", "severity": "Medium", "count": cnt, "examples": "—"})

    # CAPA status consistency
    if "capa_status" in df.columns and "capa_id" in df.columns:
        st = df["capa_status"].astype(str)
        no_id = (st.isin(["Open", "In progress", "Verified"])) & (df["capa_id"].astype(str).str.strip() == "")
        cnt = int(no_id.sum())
        if cnt:
            issues.append({"issue_type": "CAPA status set but capa_id missing", "severity": "Medium", "count": cnt, "examples": "—"})

    # Training
    if "training_compliance" in df.columns:
        tc = pd.to_numeric(df["training_compliance"], errors="coerce")
        bad = (tc < 0) | (tc > 1)
        cnt = int(bad.sum())
        if cnt:
            issues.append({"issue_type": "training_compliance outside [0,1]", "severity": "Low", "count": cnt, "examples": "—"})

    completeness = 1.0
    if n_rows and required_columns():
        miss_total = 0
        for c in required_columns():
            if c in df.columns:
                miss_total += int(df[c].isna().sum())
            else:
                miss_total += n_rows
        completeness = 1 - (miss_total / (len(required_columns()) * n_rows))

    summary = pd.DataFrame([
        {
            "rows": n_rows,
            "columns": int(len(df.columns)),
            "required_fields": len(required_columns()),
            "completeness_score": round(float(completeness), 3),
        }
    ])

    issues_df = pd.DataFrame(issues)
    return summary, issues_df
