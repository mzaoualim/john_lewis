
# -*- coding: utf-8 -*-
from __future__ import annotations

DEFAULT_LOCALE = "fr_qc"

LOCALE_LABELS = {
    "fr_qc": "FR‑QC",
    "fr": "FR",
    "en": "EN",
}

STRINGS = {
    "fr_qc": {
        "app_title": "Industries John Lewis — Audit & traçabilité (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité & contrôles",
            "3) Tableau de bord",
            "4) Triage & CAPA",
            "5) Traçabilité (mock recall)",
        ],
        "data_generate": "Générer données synthétiques",
        "data_upload": "Importer un CSV",
        "download_template": "Télécharger le gabarit CSV",
        "template_help": "Utilise ce gabarit si tu veux tester un export anonymisé.",
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "dq_title": "Contrôles de qualité",
        "dq_summary": "Résumé",
        "dq_issues": "Anomalies détectées",
        "dash_nc_rate": "Taux de non‑conformité (par semaine)",
        "dash_capa_status": "Statut des CAPA",
        "triage_filters": "Filtres",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "triage_download_csv": "Télécharger — liste priorisée (CSV)",
        "triage_download_audit": "Télécharger — audit trail (JSON)",
        "trace_select_lot": "Choisir un lot",
        "trace_rules": "Règles de traçabilité (démo)",
        "trace_download": "Télécharger — rapport de traçabilité (CSV)",
        "disclaimer": "Démo sur données synthétiques. Le score est un outil d'aide à la décision et doit être calibré selon vos politiques et vos données.",
        "talk_track": "Ce que tu peux dire",
    },
    "fr": {
        "app_title": "Industries John Lewis — Audit et traçabilité (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité et contrôles",
            "3) Tableau de bord",
            "4) Triage et CAPA",
            "5) Traçabilité (mock recall)",
        ],
        "data_generate": "Générer des données synthétiques",
        "data_upload": "Importer un CSV",
        "download_template": "Télécharger le modèle CSV",
        "template_help": "Utilisez ce modèle si vous voulez tester un export anonymisé.",
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "dq_title": "Contrôles de qualité",
        "dq_summary": "Résumé",
        "dq_issues": "Anomalies détectées",
        "dash_nc_rate": "Taux de non‑conformité (par semaine)",
        "dash_capa_status": "Statut des CAPA",
        "triage_filters": "Filtres",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "triage_download_csv": "Télécharger — liste priorisée (CSV)",
        "triage_download_audit": "Télécharger — audit trail (JSON)",
        "trace_select_lot": "Choisir un lot",
        "trace_rules": "Règles de traçabilité (démo)",
        "trace_download": "Télécharger — rapport de traçabilité (CSV)",
        "disclaimer": "Démo sur données synthétiques. Le score est un outil d'aide à la décision et doit être calibré selon vos politiques et vos données.",
        "talk_track": "Ce que vous pouvez dire",
    },
    "en": {
        "app_title": "Industries John Lewis — Audit & Traceability (MVP)",
        "sidebar_language": "Language",
        "sidebar_mode": "Presenter mode (interview)",
        "tabs": [
            "0) Home — interview demo",
            "1) Data",
            "2) Data quality & controls",
            "3) Dashboard",
            "4) Triage & CAPA",
            "5) Traceability (mock recall)",
        ],
        "data_generate": "Generate synthetic data",
        "data_upload": "Upload a CSV",
        "download_template": "Download CSV template",
        "template_help": "Use this template to test an anonymized extract.",
        "kpi_title": "Executive snapshot",
        "download_briefing": "Download — Briefing note (PDF)",
        "download_pack": "Download — Pack (ZIP)",
        "dq_title": "Data quality checks",
        "dq_summary": "Summary",
        "dq_issues": "Detected issues",
        "dash_nc_rate": "Non‑conformance rate (weekly)",
        "dash_capa_status": "CAPA status",
        "triage_filters": "Filters",
        "triage_topn": "Top N",
        "triage_min_score": "Minimum score",
        "triage_download_csv": "Download — prioritized list (CSV)",
        "triage_download_audit": "Download — audit trail (JSON)",
        "trace_select_lot": "Select a lot",
        "trace_rules": "Traceability rules (demo)",
        "trace_download": "Download — traceability report (CSV)",
        "disclaimer": "Demo uses synthetic data. The score is decision support and must be calibrated with your policy and historical data.",
        "talk_track": "Talk track",
    },
}


def t(locale: str, key: str):
    loc = locale if locale in STRINGS else DEFAULT_LOCALE
    return STRINGS.get(loc, {}).get(key) or STRINGS["en"].get(key) or key


# Risk tiers (kept consistent across apps)
RISK_TIER_ORDER_FR = ["Faible", "Moyen", "Élevé", "Critique"]
RISK_TIER_ORDER_EN = ["Low", "Medium", "High", "Critical"]


def risk_tier_map(locale: str) -> dict:
    if locale == "en":
        return {"Faible": "Low", "Moyen": "Medium", "Élevé": "High", "Critique": "Critical"}
    return {"Faible": "Faible", "Moyen": "Moyen", "Élevé": "Élevé", "Critique": "Critique"}


def localize_tier(value: str, locale: str) -> str:
    return risk_tier_map(locale).get(str(value), str(value))


def localize_action(value: str, locale: str) -> str:
    # Internal action codes → display strings
    mapping = {
        "fr_qc": {
            "hold_and_inspect": "Bloquer le lot + inspection QA",
            "open_capa": "Ouvrir CAPA / investigation",
            "escalate_capa": "Escalader CAPA (retard)",
            "refresh_training": "Rafraîchir formation / rappel",
            "supplier_followup": "Suivi fournisseur (lot matière)",
            "monitor": "Surveiller",
        },
        "fr": {
            "hold_and_inspect": "Bloquer le lot + inspection QA",
            "open_capa": "Ouvrir une CAPA / investigation",
            "escalate_capa": "Escalader la CAPA (retard)",
            "refresh_training": "Rafraîchir la formation",
            "supplier_followup": "Suivi fournisseur",
            "monitor": "Surveiller",
        },
        "en": {
            "hold_and_inspect": "Hold lot + QA inspection",
            "open_capa": "Open CAPA / investigation",
            "escalate_capa": "Escalate overdue CAPA",
            "refresh_training": "Refresh training",
            "supplier_followup": "Supplier follow‑up",
            "monitor": "Monitor",
        },
    }
    loc = locale if locale in mapping else "fr_qc"
    return mapping[loc].get(str(value), str(value))


def localize_reason_codes(value: str, locale: str) -> str:
    # Value is a semicolon-separated list of codes
    if not value or value == "—":
        return "—"
    codes = [c.strip() for c in str(value).split(";") if c.strip()]
    mapping = {
        "fr_qc": {
            "NC_OUT_OF_SPEC": "Hors spécification",
            "NC_SEVERE": "Non‑conformité sévère",
            "CAPA_OVERDUE": "CAPA en retard",
            "CAPA_DUE_SOON": "CAPA bientôt due",
            "TRAINING_GAP": "Écart de formation",
            "REPEAT_LINE_7D": "Récurrence (ligne 7 jours)",
            "TRACE_GAP": "Écart traçabilité",
        },
        "fr": {
            "NC_OUT_OF_SPEC": "Hors spécification",
            "NC_SEVERE": "Non‑conformité sévère",
            "CAPA_OVERDUE": "CAPA en retard",
            "CAPA_DUE_SOON": "CAPA bientôt due",
            "TRAINING_GAP": "Écart de formation",
            "REPEAT_LINE_7D": "Récurrence (ligne 7 jours)",
            "TRACE_GAP": "Écart de traçabilité",
        },
        "en": {
            "NC_OUT_OF_SPEC": "Out of spec",
            "NC_SEVERE": "Severe non‑conformance",
            "CAPA_OVERDUE": "CAPA overdue",
            "CAPA_DUE_SOON": "CAPA due soon",
            "TRAINING_GAP": "Training gap",
            "REPEAT_LINE_7D": "Repeat (line, 7d)",
            "TRACE_GAP": "Traceability gap",
        },
    }
    loc = locale if locale in mapping else "fr_qc"
    return "; ".join([mapping[loc].get(c, c) for c in codes])

