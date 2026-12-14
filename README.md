# Customer Engagement & Product Utilization Analytics for Retention Strategy
Unified Mentor | Project ID 26340 | 2025 European Bank cohort

## Submission checklist
- Research_Paper.pdf: EDA, validation, findings, methodology, recommendations and limitations.
- Executive_Summary.pdf: one-page government stakeholder brief.
- app.py: Streamlit dashboard with four modules and adjustable engagement, geography, product, balance and salary filters.
- analysis.py: reproducible Python cleaning, KPI calculation and group analysis.
- analysis.sql / run_sql.py: SQLite analysis with exported query results.
- outputs/: cleaned CSV, aggregate results, charts and SQL outputs.
- Excel_Analysis.xlsx: analysis summary, KPI formulas and group tables.

## Run locally on Windows
1. Extract the ZIP. Open the extracted Bank_Retention_Project folder in VS Code or File Explorer.
2. Open a terminal in that folder (type `cmd` in the File Explorer address bar).
3. Run `py -m pip install -r requirements.txt` (or use `python` instead of `py`).
4. Run `py analysis.py`, then `py run_sql.py` to regenerate outputs.
5. Run `py -m streamlit run app.py` and open the local URL shown (normally http://localhost:8501).

## Live deployment (only if required)
Use a private repository or an authorized deployment service. Do not publish the supplied customer-level dataset, derived customer IDs, or premium review lists without permission. A public demo should use a separately authorized or synthetic dataset. Streamlit source is supplied; this package does not contain an already hosted live URL. The Python and SQL scripts were executed on the supplied data; the Streamlit source passed syntax checking, but interactive execution was not available in the build environment (Streamlit not installed).

## Data provenance and assumptions
Source: https://drive.google.com/file/d/1TpMEWG4De0sD_P7_VJ7HtjT_89jlJHpQ/view
Instructions: https://projects.unifiedmentor.com/project_instructions?id=26340
The package CSV preserves all 10,000 source records and removes only Surname; it is still customer-level data. High balance is Q3 (127644.24), high salary is median (100193.915). The five KPI definitions are analyst-defined operationalizations, because the brief names KPIs but does not prescribe formulas. The relationship score is a heuristic, not a model; high scores do not guarantee retention. No product identity, currency or multi-year timeline is provided. Review the paper and explain the analysis in your own words before submission.
