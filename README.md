
# Industries John Lewis (La Tuque) — MVP Streamlit

**Objectif** : démontrer, en 24h, une solution de départ orientée **audit SQF/HACCP**, **traçabilité** et **CAPA**.

## Lancer l'application

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
# source .venv/bin/activate

pip install -r requirements.txt
streamlit run app.py
```

## Données

- Par défaut, l'app génère des **données synthétiques** (safe) pour une démo.
- Tu peux aussi importer un CSV anonymisé.

## Ce que ça démontre

- Gouvernance & conformité : règles explicables, contrôles de qualité de données, audit trail.
- Data / analytics : score de risque (0–100) + priorisation + exports.
- Traçabilité : "mock recall" (lot → lots potentiellement impactés).
