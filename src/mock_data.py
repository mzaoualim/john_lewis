
# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date, timedelta
import numpy as np
import pandas as pd

from .schema import required_columns


def make_template_csv() -> pd.DataFrame:
    return pd.DataFrame(columns=required_columns())


def generate_mock_lots(n: int = 500, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    today = date.today()
    start = today - timedelta(days=120)
    dates = [start + timedelta(days=int(x)) for x in rng.integers(0, 121, size=n)]

    shifts = rng.choice(["Jour", "Nuit"], size=n, p=[0.55, 0.45])
    lines = rng.choice(["L1", "L2", "L3"], size=n, p=[0.45, 0.35, 0.20])
    products = rng.choice(["Bâtonnet bouleau", "Bâtonnet trempé", "Bâtonnet premium"], size=n, p=[0.55, 0.30, 0.15])

    supplier_batches = [f"SUP-{int(x):04d}" for x in rng.integers(1, 160, size=n)]

    # Specs
    spec_m_min, spec_m_max = 6.0, 10.0
    spec_l_min, spec_l_max = 90.0, 110.0

    # QC metrics around specs (some outliers)
    qc_m = rng.normal(loc=8.0, scale=1.2, size=n)
    qc_l = rng.normal(loc=100.0, scale=4.0, size=n)

    # Inject a few out-of-spec
    out_idx = rng.choice(np.arange(n), size=max(10, n // 18), replace=False)
    qc_m[out_idx] += rng.choice([3.0, -3.0], size=len(out_idx))
    qc_l[out_idx] += rng.choice([12.0, -12.0], size=len(out_idx))

    # Non-conformity flag
    nc_flag = (qc_m < spec_m_min) | (qc_m > spec_m_max) | (qc_l < spec_l_min) | (qc_l > spec_l_max)

    nc_types = []
    for f in nc_flag:
        if not f:
            nc_types.append("—")
        else:
            nc_types.append(rng.choice(["out_of_spec", "traceability_gap", "foreign_material", "critical"], p=[0.60, 0.18, 0.17, 0.05]))

    # CAPA fields
    capa_id = []
    capa_status = []
    capa_due_date = []

    for i in range(n):
        if nc_flag[i] and rng.random() < 0.55:
            cid = f"CAPA-{int(rng.integers(1000, 9999))}"
            capa_id.append(cid)
            status = rng.choice(["Open", "In progress", "Verified"], p=[0.45, 0.35, 0.20])
            capa_status.append(status)
            due = dates[i] + timedelta(days=int(rng.integers(7, 35)))
            capa_due_date.append(due.isoformat())
        else:
            capa_id.append("")
            capa_status.append("—")
            capa_due_date.append("")

    # Training compliance
    training = np.clip(rng.normal(loc=0.92, scale=0.08, size=n), 0, 1)

    df = pd.DataFrame({
        "lot_id": [f"LOT-{i:05d}" for i in range(1, n + 1)],
        "production_date": [d.isoformat() for d in dates],
        "shift": shifts,
        "line": lines,
        "product": products,
        "supplier_batch_id": supplier_batches,
        "qc_moisture": np.round(qc_m, 2),
        "spec_moisture_min": spec_m_min,
        "spec_moisture_max": spec_m_max,
        "qc_length_mm": np.round(qc_l, 1),
        "spec_length_min": spec_l_min,
        "spec_length_max": spec_l_max,
        "nc_flag": nc_flag,
        "nc_type": nc_types,
        "capa_id": capa_id,
        "capa_status": capa_status,
        "capa_due_date": capa_due_date,
        "training_compliance": np.round(training, 3),
    })

    return df
