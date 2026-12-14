# Customer Engagement & Product Utilization Analytics for Retention Strategy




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
