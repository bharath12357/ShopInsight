# ShopInsight – Project Documentation
## 1. Abstract
ShopInsight is an end-to-end e-commerce analytics platform. A reproducible synthetic Olist-style dataset is cleaned with Pandas, loaded into a relational SQLite database, analysed with Python and SQL, reported in Excel and Power BI, and served through a Flask REST API to a React dashboard with authentication and role-based access.
## 2. Problem statement
Retail data is spread over orders, items, payments and reviews. Managers cannot quickly see revenue drivers, customer loyalty, delivery performance and satisfaction.
## 3. Objectives
Clean data · compute KPIs · SQL analysis · Excel & Power BI reporting · secure API · interactive dashboard · tests · documentation.
## 4. Existing system
Manual spreadsheets, static exports, no filters, no access control, inconsistent KPI definitions.
## 5. Proposed system
Single source of truth (SQLite) with one KPI definition shared by the API, SQL, Python and tests; interactive, authenticated dashboard.
## 6. Architecture
See Mermaid diagram in README: data pipeline → SQLite → Flask API (session auth) → React/Recharts.
## 7. Modules
Data generation · Cleaning · Analysis (sales, customer, product, delivery) · Visualisation · Database build · Excel export · Auth · Dashboard API · Orders/Customers/Products APIs · React pages (Login, Register, Dashboard, Sales, Customers, Products, Orders, Reports, Profile, 404).
## 8. Technologies
Python, Pandas, NumPy, Matplotlib, openpyxl, Flask, Flask-CORS, SQLite, React, Vite, Recharts, Axios, React Router, pytest, Power BI, Git.
## 9. Database design
Tables: `product_categories`, `customers`, `sellers`, `products`, `orders`, `order_items` (PK order_id+order_item_id), `payments`, `reviews`, `users`. Relationships: customers 1→* orders 1→* order_items *←1 products *←1 sellers; orders 1→* payments, reviews. Foreign keys enforced, CHECK constraints (price>0, score 1–5, status list), 8 indexes. See `sql/schema.sql`.
## 10. Methodology
Generate → profile (EDA) → clean (dedupe, fill missing, drop invalid prices, cap outliers >10× product median, parse dates, derive `delivery_days`, `is_late`, `revenue`) → merge to a master table → analyse → validate SQL vs Pandas vs API (tests).
## 11. Results
Revenue $779,971 · 2,500 orders · 1,200 customers · AOV $329 · avg delivery 7.1 days · 14.9% late · 107 cancellations (4.3%) · avg rating 3.94. Electronics, Furniture, Fashion = 61% of revenue. Gold customers (23%) = 58% of revenue. Late orders rate 2.6★ vs 4.2★. (Synthetic data.)
## 12. Conclusion
The platform turns raw transactional tables into verified KPIs and interactive insight, demonstrating the full analytics lifecycle.
## 13. Future enhancements
Real Olist data, forecasting, RFM/K-means, Docker, CI, JWT, user admin UI, cloud deployment.

## Postman / manual API check
1. POST http://localhost:5000/api/auth/login body JSON `{"email":"admin@shopinsight.com","password":"Admin@123"}` (Postman stores the cookie).
2. GET /api/dashboard/summary, /api/orders?page=1&search=O0000, /api/analytics/top-products?category=Toys.
3. POST /api/auth/logout then GET /api/auth/me → 401.
## Manual frontend test checklist
Register (bad email / weak password show errors; duplicate email shows error) · login wrong password · protected routes redirect · filters change KPIs · pagination & search · Export CSV downloads · stop backend → friendly error message.
