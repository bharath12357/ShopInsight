from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
EXPORTS = ROOT / "data" / "exports"
REPORTS = ROOT / "reports"
for p in (RAW, PROC, EXPORTS, REPORTS):
    p.mkdir(parents=True, exist_ok=True)
VALID_STATUS = ["delivered", "shipped", "processing", "approved"]  # revenue-generating statuses

def load_master():
    """Item-level merged cleaned dataset."""
    return pd.read_csv(PROC / "master_sales.csv", parse_dates=["order_purchase_date", "order_delivered_date", "order_estimated_date"])
