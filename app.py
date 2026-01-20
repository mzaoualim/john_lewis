
# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
import pandas as pd
import altair as alt
import streamlit as st

from src.i18n import DEFAULT_LOCALE, LOCALE_LABELS, t, localize_action, localize_reason_codes, localize_tier
from src.mock_data import generate_mock_lots, make_template_csv
from src.schema import field_specs, standardize_columns
from src.quality import run_quality_checks
from src.scoring import score_lots, make_action_list
from src.reporting import build_audit_trail, audit_trail_to_bytes, dataframe_to_csv_bytes, make_zip_bytes, make_pdf_briefing_note


APP_ID = "johnlewis"
SCORING_VERSION = "v0.1"


def k(page: str, name: str) -> str:
    return f"{APP_ID}__{page}__{name}"


def _kpis(df_scored: pd.DataFrame, locale: str) -> dict:
    n = len(df_scored)
    nc = int(df_scored.get("reason_codes", "").astype(str).str.contains("NC_OUT_OF_SPEC").sum()) if n else 0
    open_capa = int(df_scored.get("capa_status", "").astype(str).isin(["Open", "In progress"]).sum()) if n else 0
    overdue = int(df_scored.get("capa_overdue", False).astype(bool).sum()) if "capa_overdue" in df_scored.columns else 0
    crit = int(df_scored.get("risk_tier", "").astype(str).eq("Critique").sum()) if n else 0
    high = int(df_scored.get("risk_tier", "").astype(str).isin(["Élevé", "Critique"]).sum()) if n else 0
    return {
        "# lots": n,
        "# lots NC": nc,
        "# CAPA ouvertes": open_capa,
        "# CAPA en retard": overdue,
        "# Élevé/Critique": high,
        "# Critique": crit,
    }


def _localize_display(df: pd.DataFrame, locale: str) -> pd.DataFrame:
    out = df.copy()
    if "risk_tier" in out.columns:
        out["risk_tier"] = out["risk_tier"].map(lambda x: localize_tier(str(x), locale))
    if "recommended_action" in out.columns:
        out["recommended_action"] = out["recommended_action"].map(lambda x: localize_action(str(x), locale))
    if "reason_codes" in out.columns:
        out["reason_codes"] = out["reason_codes"].map(lambda x: localize_reason_codes(str(x), locale))
    return out


def main():
    st.set_page_config(page_title="John Lewis MVP", layout="wide")

    # Sidebar
    locale = st.sidebar.selectbox(
        t(DEFAULT_LOCALE, "sidebar_language"),
        options=list(LOCALE_LABELS.keys()),
        format_func=lambda x: LOCALE_LABELS.get(x, x),
        index=list(LOCALE_LABELS.keys()).index(DEFAULT_LOCALE),
        key=k("sidebar", "locale"),
    )
    presenter = st.sidebar.toggle(t(locale, "sidebar_mode"), value=True, key=k("sidebar", "presenter"))

    st.title(t(locale, "app_title"))

    tabs = st.tabs(t(locale, "tabs"))

    # Data source
    if "df_raw" not in st.session_state:
        st.session_state["df_raw"] = generate_mock_lots(n=500, seed=7)
        st.session_state["data_source"] = "synthetic"

    # --- Tab 0: Home ---
    with tabs[0]:
        st.subheader(t(locale, "kpi_title"))

        df_raw = st.session_state.get("df_raw")
        df_std, rename_map = standardize_columns(df_raw)
        df_scored = score_lots(df_std)

        # KPIs
        kpis = _kpis(df_scored, locale)
        cols = st.columns(6)
        for i, (kpi, val) in enumerate(kpis.items()):
            cols[i].metric(kpi, val)

        # Top actions
        al = make_action_list(df_scored, top_n=100)
        top_actions = (
            al["recommended_action"].value_counts().head(5).to_dict()
            if "recommended_action" in al.columns and len(al)
            else {}
        )

        st.markdown("#### Top actions")
        if top_actions:
            show = pd.DataFrame({"action": list(top_actions.keys()), "count": list(top_actions.values())})
            show["action"] = show["action"].map(lambda x: localize_action(str(x), locale))
            st.dataframe(show, use_container_width=True, height=220)
        else:
            st.info("—")

        # Briefing note
        note_title = "Note de service — Qualité & traçabilité" if locale != "en" else "Briefing note — Quality & traceability"
        note_sub = "Démo MVP (données synthétiques) — priorisation des lots, CAPA et traçabilité." if locale != "en" else "MVP demo (synthetic data) — lot triage, CAPA and traceability."
        note_as_of = f"Date: {date.today().isoformat()}"

        pdf = make_pdf_briefing_note(
            locale=locale,
            title=note_title,
            subtitle=note_sub,
            as_of=note_as_of,
            kpis=kpis,
            top_actions=[(localize_action(a, locale), int(c)) for a, c in top_actions.items()],
            plan_30_60_90=[
                ("30 jours" if locale != "en" else "30 days", ["Valider données & définitions", "Calibrer règles score", "Mettre en place exports audit"]),
                ("60 jours" if locale != "en" else "60 days", ["Intégrer CAPA workflow", "Traçabilité lots (règles)" ]),
                ("90 jours" if locale != "en" else "90 days", ["Tableaux de bord récurrents", "Amélioration continue (Pareto causes)"]),
            ],
            disclaimer=t(locale, "disclaimer"),
        )

        c1, c2 = st.columns([1, 1])
        with c1:
            st.download_button(
                t(locale, "download_briefing"),
                data=pdf,
                file_name=("johnlewis_note_de_service.pdf" if locale != "en" else "johnlewis_briefing_note.pdf"),
                mime="application/pdf",
                key=k("home", "download_briefing"),
            )

        # Pack export
        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"top_n": 100},
        )
        pack = make_zip_bytes({
            "prioritized_lots.csv": dataframe_to_csv_bytes(_localize_display(al, locale)),
            "audit_trail.json": audit_trail_to_bytes(audit),
        })
        with c2:
            st.download_button(
                t(locale, "download_pack"),
                data=pack,
                file_name="johnlewis_pack.zip",
                mime="application/zip",
                key=k("home", "download_pack"),
            )

        if presenter:
            st.info(f"**{t(locale, 'talk_track')}**: Je propose un socle 'audit-ready' : données propres + règles explicables + exports traçables, puis on itère avec vos équipes QA.")

    # --- Tab 1: Data ---
    with tabs[1]:
        st.subheader(t(locale, "data_generate"))

        c1, c2, c3 = st.columns([1, 1, 2])
        with c1:
            n = st.slider("n", 100, 2000, 500, 50, key=k("data", "n"))
        with c2:
            seed = st.slider("seed", 1, 999, 7, 1, key=k("data", "seed"))
        with c3:
            if st.button(t(locale, "data_generate"), key=k("data", "btn_generate")):
                st.session_state["df_raw"] = generate_mock_lots(n=int(n), seed=int(seed))
                st.session_state["data_source"] = "synthetic"

        st.markdown("---")
        template = make_template_csv()
        st.caption(t(locale, "template_help"))
        st.download_button(
            t(locale, "download_template"),
            data=template.to_csv(index=False).encode("utf-8"),
            file_name="johnlewis_template.csv",
            mime="text/csv",
            key=k("data", "download_template"),
        )

        st.markdown("---")
        up = st.file_uploader(t(locale, "data_upload"), type=["csv"], key=k("data", "uploader"))
        if up is not None:
            df_u = pd.read_csv(up)
            st.session_state["df_raw"] = df_u
            st.session_state["data_source"] = "uploaded_csv"

        df_raw = st.session_state.get("df_raw")
        df_std, rename_map = standardize_columns(df_raw)
        st.markdown("### Preview")
        st.dataframe(df_std.head(30), use_container_width=True)

        if rename_map:
            st.caption(f"Auto-rename applied: {rename_map}")

        st.markdown("### Data dictionary")
        specs = field_specs()
        st.dataframe(pd.DataFrame({"field": list(specs.keys()), "description": list(specs.values())}), use_container_width=True)

    # --- Tab 2: Quality ---
    with tabs[2]:
        df_raw = st.session_state.get("df_raw")
        df_std, _ = standardize_columns(df_raw)
        summary, issues = run_quality_checks(df_std)

        st.subheader(t(locale, "dq_title"))
        st.markdown(f"#### {t(locale, 'dq_summary')}")
        st.dataframe(summary, use_container_width=True)

        st.markdown(f"#### {t(locale, 'dq_issues')}")
        if issues is None or issues.empty:
            st.success("OK")
        else:
            st.dataframe(issues, use_container_width=True, height=320)

    # --- Tab 3: Dashboard ---
    with tabs[3]:
        df_raw = st.session_state.get("df_raw")
        df_std, _ = standardize_columns(df_raw)
        df_scored = score_lots(df_std)

        # Weekly NC rate
        prod = pd.to_datetime(df_scored.get("production_date"), errors="coerce")
        df_scored = df_scored.assign(_week=prod.dt.to_period("W").astype(str))
        df_scored = df_scored.assign(_is_nc=df_scored.get("reason_codes", "").astype(str).str.contains("NC_OUT_OF_SPEC"))
        g = df_scored.groupby("_week", as_index=False).agg(n=("lot_id", "count"), nc=("_is_nc", "sum"))
        g["nc_rate"] = (g["nc"] / g["n"]).fillna(0)

        st.subheader(t(locale, "dash_nc_rate"))
        chart = alt.Chart(g).mark_line(point=True).encode(
            x=alt.X("_week:N", title="week"),
            y=alt.Y("nc_rate:Q", title="rate"),
            tooltip=["_week", "n", "nc", alt.Tooltip("nc_rate:Q", format=".1%")],
        )
        st.altair_chart(chart, use_container_width=True)

        st.subheader(t(locale, "dash_capa_status"))
        if "capa_status" in df_scored.columns:
            s = df_scored["capa_status"].astype(str).replace({"": "—"})
            counts = s.value_counts().reset_index()
            counts.columns = ["status", "count"]
            bar = alt.Chart(counts).mark_bar().encode(x=alt.X("status:N"), y=alt.Y("count:Q"), tooltip=["status", "count"])
            st.altair_chart(bar, use_container_width=True)

    # --- Tab 4: Triage ---
    with tabs[4]:
        df_raw = st.session_state.get("df_raw")
        df_std, _ = standardize_columns(df_raw)
        df_scored = score_lots(df_std)

        st.subheader(t(locale, "triage_filters"))
        c1, c2, c3 = st.columns([1, 1, 2])
        with c1:
            min_score = st.slider(t(locale, "triage_min_score"), 0, 100, 50, 5, key=k("triage", "min_score"))
        with c2:
            topn = st.slider(t(locale, "triage_topn"), 10, 300, 60, 10, key=k("triage", "topn"))
        with c3:
            tiers = st.multiselect("Tier", options=["Faible", "Moyen", "Élevé", "Critique"], default=["Élevé", "Critique"], key=k("triage", "tiers"))

        df_f = df_scored[(df_scored["risk_score"] >= min_score) & (df_scored["risk_tier"].isin(tiers))]
        al = make_action_list(df_f, top_n=int(topn))
        al_disp = _localize_display(al, locale)

        st.dataframe(al_disp, use_container_width=True, height=420)

        st.download_button(
            t(locale, "triage_download_csv"),
            data=dataframe_to_csv_bytes(al_disp),
            file_name="johnlewis_prioritized.csv",
            mime="text/csv",
            key=k("triage", "download_csv"),
        )

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"min_score": int(min_score), "tiers": tiers, "topn": int(topn)},
        )
        st.download_button(
            t(locale, "triage_download_audit"),
            data=audit_trail_to_bytes(audit),
            file_name="johnlewis_audit_trail.json",
            mime="application/json",
            key=k("triage", "download_audit"),
        )

    # --- Tab 5: Traceability ---
    with tabs[5]:
        df_raw = st.session_state.get("df_raw")
        df_std, _ = standardize_columns(df_raw)
        df_scored = score_lots(df_std)

        st.markdown(t(locale, "trace_rules"))
        st.write("• Same supplier batch OR same line within ±1 day (demo rules).")

        lots = df_scored["lot_id"].astype(str).tolist() if "lot_id" in df_scored.columns else []
        if not lots:
            st.warning("No lots")
            return

        selected = st.selectbox(t(locale, "trace_select_lot"), options=lots, index=0, key=k("trace", "lot"))
        row = df_scored[df_scored["lot_id"].astype(str) == str(selected)].head(1)
        if row.empty:
            st.info("—")
            return

        prod = pd.to_datetime(row.iloc[0].get("production_date"), errors="coerce")
        line = str(row.iloc[0].get("line", ""))
        sup = str(row.iloc[0].get("supplier_batch_id", ""))

        prod_all = pd.to_datetime(df_scored.get("production_date"), errors="coerce")
        within = (prod_all >= prod - pd.Timedelta(days=1)) & (prod_all <= prod + pd.Timedelta(days=1)) if pd.notna(prod) else False
        same_line = df_scored.get("line", "").astype(str).eq(line)
        same_sup = df_scored.get("supplier_batch_id", "").astype(str).eq(sup) if sup else False

        impacted = df_scored[within & (same_line | same_sup)].copy() if hasattr(within, '__len__') else df_scored.iloc[0:0].copy()
        impacted = impacted.sort_values(by=["risk_score"], ascending=False)

        st.markdown("### Impacted lots")
        st.write(f"Count: {len(impacted)}")
        impacted_disp = _localize_display(impacted[[c for c in impacted.columns if c in ["lot_id","production_date","shift","line","product","supplier_batch_id","risk_score","risk_tier","reason_codes"]]], locale)
        st.dataframe(impacted_disp, use_container_width=True, height=420)

        st.download_button(
            t(locale, "trace_download"),
            data=dataframe_to_csv_bytes(impacted_disp),
            file_name=f"traceability_{selected}.csv",
            mime="text/csv",
            key=k("trace", "download_csv"),
        )


if __name__ == "__main__":
    main()
