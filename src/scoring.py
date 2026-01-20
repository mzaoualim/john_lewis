
# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import timedelta
import numpy as np
import pandas as pd


def _tier(score: int) -> str:
    if score < 25:
        return "Faible"
    if score < 50:
        return "Moyen"
    if score < 75:
        return "Élevé"
    return "Critique"


def score_lots(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    # Parse dates
    prod_dt = pd.to_datetime(out.get("production_date"), errors="coerce")
    out["_prod_dt"] = prod_dt

    # Identify out-of-spec
    m = pd.to_numeric(out.get("qc_moisture"), errors="coerce")
    m_min = pd.to_numeric(out.get("spec_moisture_min"), errors="coerce")
    m_max = pd.to_numeric(out.get("spec_moisture_max"), errors="coerce")
    l = pd.to_numeric(out.get("qc_length_mm"), errors="coerce")
    l_min = pd.to_numeric(out.get("spec_length_min"), errors="coerce")
    l_max = pd.to_numeric(out.get("spec_length_max"), errors="coerce")

    oos = (m < m_min) | (m > m_max) | (l < l_min) | (l > l_max)
    out["_oos"] = oos.fillna(False)

    # CAPA overdue / due soon
    due = pd.to_datetime(out.get("capa_due_date"), errors="coerce")
    status = out.get("capa_status", "—").astype(str)
    today = pd.Timestamp.today().normalize()
    overdue = due.notna() & (due < today) & status.isin(["Open", "In progress"])
    due_soon = due.notna() & (due >= today) & (due <= today + pd.Timedelta(days=3)) & status.isin(["Open", "In progress"])

    out["capa_overdue"] = overdue
    out["capa_due_soon"] = due_soon
    out["capa_days_overdue"] = np.where(overdue, (today - due).dt.days, 0)

    # Training gap
    tc = pd.to_numeric(out.get("training_compliance"), errors="coerce")
    training_gap = tc.notna() & (tc < 0.85)

    # Repeat on same line within 7 days
    repeat = np.zeros(len(out), dtype=bool)
    if "line" in out.columns and prod_dt.notna().any():
        tmp = out[["line"]].copy()
        tmp["prod"] = prod_dt
        tmp["oos"] = out["_oos"].astype(bool)
        # For each line, count oos in last 7d; flag if >=2
        for line, g in tmp.groupby("line"):
            g = g.sort_values("prod")
            if g["prod"].isna().all():
                continue
            for idx, row in g.iterrows():
                d = row["prod"]
                if pd.isna(d):
                    continue
                window = (g["prod"] >= d - pd.Timedelta(days=7)) & (g["prod"] <= d)
                if int((g.loc[window, "oos"]).sum()) >= 2 and bool(row["oos"]):
                    repeat[idx] = True
    out["repeat_line_7d"] = repeat

    # Severity from nc_type
    nc_type = out.get("nc_type", "—").astype(str)
    severe = nc_type.isin(["critical", "foreign_material"])

    scores = []
    tiers = []
    actions = []
    reasons = []

    for i, row in out.iterrows():
        s = 0
        r = []

        if bool(row.get("_oos")):
            s += 35
            r.append("NC_OUT_OF_SPEC")
        if bool(row.get("repeat_line_7d")):
            s += 10
            r.append("REPEAT_LINE_7D")
        if bool(severe.iloc[i]) and bool(row.get("_oos")):
            s += 20
            r.append("NC_SEVERE")

        if bool(row.get("capa_overdue")):
            s += 25
            r.append("CAPA_OVERDUE")
        elif bool(row.get("capa_due_soon")):
            s += 10
            r.append("CAPA_DUE_SOON")

        if bool(training_gap.iloc[i]):
            s += 10
            r.append("TRAINING_GAP")

        # Traceability gap example
        if str(row.get("supplier_batch_id", "")).strip() == "":
            s += 5
            r.append("TRACE_GAP")

        s = int(np.clip(s, 0, 100))
        tier = _tier(s)

        # Recommend action
        action = "monitor"
        if "CAPA_OVERDUE" in r:
            action = "escalate_capa"
        if "NC_OUT_OF_SPEC" in r:
            action = "hold_and_inspect"
        if "NC_OUT_OF_SPEC" not in r and ("CAPA_DUE_SOON" in r):
            action = "open_capa"
        if "TRAINING_GAP" in r and s < 50:
            action = "refresh_training"
        if str(row.get("nc_type", "")) in ["critical", "foreign_material"]:
            action = "hold_and_inspect"

        scores.append(s)
        tiers.append(tier)
        actions.append(action)
        reasons.append(";".join(r[:5]) if r else "—")

    out["risk_score"] = scores
    out["risk_tier"] = tiers
    out["recommended_action"] = actions
    out["reason_codes"] = reasons

    # Clean
    out = out.drop(columns=[c for c in ["_prod_dt", "_oos"] if c in out.columns], errors="ignore")
    return out


def make_action_list(df_scored: pd.DataFrame, top_n: int = 50) -> pd.DataFrame:
    cols = [
        "lot_id",
        "production_date",
        "shift",
        "line",
        "product",
        "supplier_batch_id",
        "nc_type",
        "capa_id",
        "capa_status",
        "capa_due_date",
        "capa_days_overdue",
        "training_compliance",
        "risk_score",
        "risk_tier",
        "recommended_action",
        "reason_codes",
    ]
    existing = [c for c in cols if c in df_scored.columns]
    sort_cols = [c for c in ["risk_score", "capa_days_overdue"] if c in df_scored.columns]
    df_sorted = df_scored.sort_values(by=sort_cols, ascending=[False, False], kind="mergesort")
    return df_sorted[existing].head(int(top_n)).reset_index(drop=True)
