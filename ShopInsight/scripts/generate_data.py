"""Synthetic Olist-style e-commerce dataset generator. Run: python scripts/generate_data.py"""
import numpy as np, pandas as pd
from common import RAW
rng = np.random.default_rng(42)
N_CUST, N_ORD, N_PROD, N_SELL = 1200, 2500, 200, 50

cats = {"Electronics": (80, 900), "Fashion": (15, 120), "Home & Kitchen": (20, 250), "Beauty": (8, 80),
        "Sports": (15, 300), "Books": (5, 40), "Toys": (8, 90), "Grocery": (3, 30),
        "Furniture": (60, 700), "Automotive": (15, 400), "Health": (8, 100), "Pet Supplies": (6, 70)}
cat_names = list(cats)
categories = pd.DataFrame({"category_id": range(1, len(cat_names) + 1), "category_name": cat_names})

cities = [("Sao Paulo", "SP"), ("Rio de Janeiro", "RJ"), ("Belo Horizonte", "MG"), ("Brasilia", "DF"), ("Curitiba", "PR"),
          ("Porto Alegre", "RS"), ("Salvador", "BA"), ("Recife", "PE"), ("Fortaleza", "CE"), ("Campinas", "SP"),
          ("Manaus", "AM"), ("Goiania", "GO")]
cw = np.array([30, 18, 9, 7, 7, 6, 6, 5, 4, 4, 2, 2], float); cw /= cw.sum()

ci = rng.choice(len(cities), N_CUST, p=cw)
customers = pd.DataFrame({"customer_id": [f"C{i:05d}" for i in range(1, N_CUST + 1)],
    "customer_name": [f"Customer {i}" for i in range(1, N_CUST + 1)],
    "customer_city": [cities[i][0] for i in ci], "customer_state": [cities[i][1] for i in ci]})

si = rng.choice(len(cities), N_SELL)
sellers = pd.DataFrame({"seller_id": [f"S{i:03d}" for i in range(1, N_SELL + 1)],
    "seller_name": [f"Seller {i}" for i in range(1, N_SELL + 1)],
    "seller_city": [cities[i][0] for i in si], "seller_state": [cities[i][1] for i in si]})

prod_rows = []
for i in range(1, N_PROD + 1):
    c = cat_names[(i - 1) % len(cat_names)]
    lo, hi = cats[c]
    price = round(float(np.exp(rng.uniform(np.log(lo), np.log(hi)))), 2)
    prod_rows.append((f"P{i:04d}", f"{c.split()[0]} Item {i}", c, price, round(rng.uniform(0.2, 15), 2)))
products = pd.DataFrame(prod_rows, columns=["product_id", "product_name", "product_category", "base_price", "weight_kg"])

# orders: 2023-01-01 .. 2024-12-31 with growth + seasonality
days = pd.date_range("2023-01-01", "2024-12-31")
w = np.linspace(1, 2, len(days)) * (1 + 0.5 * (days.month.isin([11, 12])))
w /= w.sum()
odates = pd.to_datetime(rng.choice(days, N_ORD, p=w)) + pd.to_timedelta(rng.integers(0, 86400, N_ORD), unit="s")
cust_w = rng.pareto(2.5, N_CUST) + 1; cust_w /= cust_w.sum()
cust_ids = np.concatenate([customers.customer_id.values, rng.choice(customers.customer_id.values, N_ORD - N_CUST, p=cust_w)])
rng.shuffle(cust_ids)
status = rng.choice(["delivered", "shipped", "canceled", "processing", "unavailable", "approved"], N_ORD, p=[.86, .04, .05, .02, .01, .02])
cutoff = pd.Timestamp("2024-12-31")
# recent orders cannot be delivered yet in some cases -> keep as is; set delivery dates
ship_days = rng.integers(2, 12, N_ORD)
est_days = rng.integers(7, 16, N_ORD)
deliv = pd.Series(odates + pd.to_timedelta(ship_days + rng.integers(0, 8, N_ORD) * (rng.random(N_ORD) < .2), unit="D"))
est = pd.Series(odates + pd.to_timedelta(est_days, unit="D"))
deliv[status != "delivered"] = pd.NaT
orders = pd.DataFrame({"order_id": [f"O{i:06d}" for i in range(1, N_ORD + 1)], "customer_id": cust_ids,
    "order_status": status, "order_purchase_date": odates.strftime("%Y-%m-%d %H:%M:%S"),
    "order_delivered_date": deliv.dt.strftime("%Y-%m-%d %H:%M:%S"), "order_estimated_date": est.dt.strftime("%Y-%m-%d %H:%M:%S")})

# order items: ~2.4 per order  -> ~6000 rows
n_items = rng.choice([1, 2, 3, 4, 5], N_ORD, p=[.3, .3, .2, .12, .08])
rows = []
prod_pop = rng.pareto(1.5, N_PROD) + 1; prod_pop /= prod_pop.sum()
for oid, n in zip(orders.order_id, n_items):
    for k in range(1, n + 1):
        j = rng.choice(N_PROD, p=prod_pop)
        p = products.iloc[j]
        rows.append((oid, k, p.product_id, sellers.seller_id.iloc[rng.integers(N_SELL)], int(rng.choice([1, 1, 1, 2, 3], )),
                     round(p.base_price * rng.uniform(.9, 1.1), 2), round(p.weight_kg * rng.uniform(2, 5) + 5, 2)))
items = pd.DataFrame(rows, columns=["order_id", "order_item_id", "product_id", "seller_id", "quantity", "price", "freight_value"])

# payments
tot = items.assign(t=items.quantity * items.price + items.freight_value).groupby("order_id").t.sum()
pay_rows = []
for oid in orders.order_id:
    t = round(float(tot[oid]), 2)
    ptype = rng.choice(["credit_card", "upi", "debit_card", "boleto", "voucher"], p=[.5, .2, .12, .13, .05])
    inst = int(rng.choice([1, 2, 3, 6, 10])) if ptype == "credit_card" else 1
    pay_rows.append((oid, 1, ptype, inst, t))
payments = pd.DataFrame(pay_rows, columns=["order_id", "payment_sequential", "payment_type", "payment_installments", "payment_value"])

# reviews: delivered orders mostly; lower score if late
late = (pd.to_datetime(orders.order_delivered_date) > pd.to_datetime(orders.order_estimated_date)).values
rev = orders[(status == "delivered") & (rng.random(N_ORD) < .9)].copy()
lt = late[rev.index]
score = np.where(lt, rng.choice([1, 2, 3, 4, 5], len(rev), p=[.3, .2, .2, .15, .15]),
                 rng.choice([1, 2, 3, 4, 5], len(rev), p=[.04, .04, .1, .32, .5]))
reviews = pd.DataFrame({"review_id": [f"R{i:06d}" for i in range(1, len(rev) + 1)], "order_id": rev.order_id.values,
                        "review_score": score, "review_date": (pd.to_datetime(rev.order_delivered_date) + pd.Timedelta(days=2)).dt.strftime("%Y-%m-%d")})

# inject realistic dirt for the cleaning script to fix
dirty = orders.sample(15, random_state=1); orders = pd.concat([orders, dirty])           # duplicates
items.loc[items.sample(5, random_state=2).index, "price"] = -1                           # invalid
customers.loc[customers.sample(10, random_state=3).index, "customer_city"] = np.nan      # missing
items.loc[items.sample(3, random_state=4).index, "price"] *= 50                          # outliers

for n, d in {"customers": customers, "orders": orders, "products": products, "order_items": items, "payments": payments,
             "reviews": reviews, "sellers": sellers, "product_categories": categories}.items():
    d.to_csv(RAW / f"{n}.csv", index=False)
    print(f"{n:20s} {len(d):6d} rows")
