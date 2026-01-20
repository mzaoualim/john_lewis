
from __future__ import annotations

from typing import Dict


def required_columns() -> list[str]:
    return [
        "lot_id",
        "production_date",
        "shift",
        "line",
        "product",
        "supplier_batch_id",
        "qc_moisture",
        "spec_moisture_min",
        "spec_moisture_max",
        "qc_length_mm",
        "spec_length_min",
        "spec_length_max",
        "nc_flag",
        "nc_type",
        "capa_id",
        "capa_status",
        "capa_due_date",
        "training_compliance",
    ]


def column_synonyms() -> Dict[str, str]:
    # Simple auto-rename map for imports
    return {
        "lot": "lot_id",
        "lot_no": "lot_id",
        "date": "production_date",
        "prod_date": "production_date",
        "shift_name": "shift",
        "line_id": "line",
        "supplier_lot": "supplier_batch_id",
        "moisture": "qc_moisture",
        "len_mm": "qc_length_mm",
        "capa": "capa_id",
        "capa_due": "capa_due_date",
    }


def standardize_columns(df):
    if df is None:
        return df, {}
    rename = {}
    syn = column_synonyms()
    for c in list(df.columns):
        key = str(c).strip()
        low = key.lower().strip()
        if low in syn:
            rename[c] = syn[low]
    if rename:
        df = df.rename(columns=rename)
    return df, rename


def field_specs() -> Dict[str, str]:
    return {
        "lot_id": "Identifiant du lot (texte)",
        "production_date": "Date de production (YYYY-MM-DD)",
        "shift": "Quart (Jour/Nuit)",
        "line": "Ligne / équipement",
        "product": "Produit",
        "supplier_batch_id": "Lot matière / fournisseur",
        "qc_moisture": "Mesure QC: humidité (%)",
        "spec_moisture_min": "Spec min humidité",
        "spec_moisture_max": "Spec max humidité",
        "qc_length_mm": "Mesure QC: longueur (mm)",
        "spec_length_min": "Spec min longueur",
        "spec_length_max": "Spec max longueur",
        "nc_flag": "Non-conformité? (True/False)",
        "nc_type": "Type NC (enum)",
        "capa_id": "ID CAPA (optionnel)",
        "capa_status": "Statut CAPA (Open/In progress/Verified)",
        "capa_due_date": "Échéance CAPA (YYYY-MM-DD)",
        "training_compliance": "Conformité formation (0-1)",
    }
