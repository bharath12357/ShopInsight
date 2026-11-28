# Explanations, Interview Prep & Resume
## 2-minute explanation
"ShopInsight is a full-stack e-commerce analytics project. I generated an Olist-style dataset with 2,500 orders and 1,200 customers, cleaned it in Pandas (duplicates, missing values, invalid prices, outliers), loaded it into SQLite with keys and indexes, and wrote 21 SQL queries including CTEs and window functions. I built an Excel report and a Power BI model, then a Flask API with hashed-password authentication and a React/Recharts dashboard with filters, search, pagination and CSV export. I validated numbers across SQL, Pandas and the API with 13 pytest tests. Findings: Electronics, Furniture and Fashion drive 61% of revenue, Gold customers drive 58%, and late deliveries cut ratings from 4.2 to 2.6."
## 5-minute explanation (outline)
Problem (30s) → data & cleaning (60s) → SQL/model (60s) → Excel/Power BI (45s) → backend/auth/security (60s) → frontend (45s) → testing & insights (60s) → improvements (15s).
## Demo script
1. Show folder/README. 2. Run `run_pipeline.py` output. 3. Open the SQLite DB and run Q18 (MoM growth). 4. Open Excel report. 5. Start API + frontend, register, login. 6. Apply category/date filters; show KPIs change. 7. Orders page: search, paginate, export CSV. 8. Show `pytest` passing.
## Python questions
- *Why Pandas?* Vectorised tabular ops. - *loc vs iloc?* label vs position. - *How did you find outliers?* IQR fence and 10× product median. - *merge types?* inner/left; I used inner for facts, left for optional reviews. - *Virtual env?* isolates dependencies. - *How do you hash passwords?* `werkzeug.security.generate_password_hash` (salted scrypt) – never store plain text. - *Flask blueprints?* modular route groups. - *Session vs JWT?* I used signed cookie sessions (HttpOnly); JWT is stateless but needs storage/refresh handling.
## SQL questions
- Difference WHERE vs HAVING (Q11). - What is a CTE (Q15)? - ROW_NUMBER vs RANK vs DENSE_RANK (Q17). - How did you compute MoM growth? `LAG()` (Q18). - Why parameterised queries? Prevent SQL injection (`?` placeholders). - Why indexes? Speed joins/filters on `customer_id`, `order_id`, dates. - INNER vs LEFT JOIN (segmentation uses LEFT to keep inactive customers). - Normalisation: separate customers/products/orders/items/payments.
## Power BI questions
Star schema vs snowflake · calculated column vs measure (row context vs filter context) · CALCULATE · DATEADD · why a date table · relationship cardinality/filter direction · DIVIDE vs `/`.
## Excel questions
SUMIFS/AVERAGEIFS · pivot tables & slicers · conditional formatting · tables vs ranges · VLOOKUP vs XLOOKUP · absolute references.
## Business analyst questions
Which KPIs matter and why? AOV, repeat rate, late %, cancellation %. What would you do about late deliveries? (carrier SLA, regional warehouses, realistic ETAs.) How to grow revenue? Retain Gold, convert one-time buyers, push top categories before Q4. How would you validate data quality? Reconciliation across SQL/Python/API.
## Resume
**Title:** ShopInsight – E-Commerce Analytics & Intelligence Platform (Python, SQL, React, Power BI)
- Built an end-to-end analytics platform: cleaned 6,000+ order-item records with Pandas, modelled a 9-table SQLite schema with FK constraints and indexes, and authored 21 SQL queries (CTEs, window functions, ranking, MoM growth).
- Developed a Flask REST API (13+ endpoints) with hashed-password session auth, role-based access, search, filters and pagination, backed by 13 pytest tests reconciling SQL, Pandas and API KPIs.
- Created a React + Recharts dashboard (8 KPIs, 7 charts, CSV export) plus an automated Excel report and Power BI star-schema model.
- Derived insights: 3 categories = 61% of revenue; top 23% of customers = 58% of revenue; late deliveries lower ratings from 4.2★ to 2.6★.
**LinkedIn:** Built ShopInsight, a full-stack e-commerce analytics platform – Python/Pandas cleaning, SQL analysis, Excel & Power BI reporting, and a Flask + React dashboard with secure login. Tested with pytest and published on GitHub.
**GitHub description:** E-commerce analytics platform: Pandas + SQLite + Flask API + React/Recharts dashboard + Excel/Power BI reports.
**Skills:** Python, Pandas, NumPy, Matplotlib, SQL (CTE/window functions), SQLite, Excel (formulas, pivots), Power BI/DAX, Flask, REST APIs, React, Recharts, authentication, pytest, Git/GitHub, data cleaning, KPI design, storytelling.
## GitHub steps
Create account at github.com → New repository `ShopInsight` (no README) →
```bat
git init
git add .
git commit -m "Initial commit: ShopInsight analytics platform"
git branch -M main
git remote add origin https://github.com/<your-username>/ShopInsight.git
git push -u origin main
```
Verify files and screenshots render on the repo page. (`.gitignore` already excludes venv, node_modules, .env.)
