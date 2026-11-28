"""Builds data/exports/ShopInsight_Report.xlsx. Run: python scripts/export_reports.py"""
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.formatting.rule import ColorScaleRule, CellIsRule
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter
from common import RAW, PROC, EXPORTS
import sales_analysis, customer_analysis, product_analysis, delivery_analysis

HDR = PatternFill("solid", fgColor="1D4ED8"); WHITE = Font(color="FFFFFF", bold=True)

def sheet(wb, name, df, table=True, widths=True):
    ws = wb.create_sheet(name)
    df = df.reset_index() if df.index.name else df
    ws.append(list(df.columns))
    for r in df.itertuples(index=False): ws.append([None if pd.isna(v) else (v.item() if hasattr(v, "item") else (str(v) if not isinstance(v, (int, float, str)) else v)) for v in r])
    for c in ws[1]: c.fill, c.font = HDR, WHITE
    if table and len(df):
        t = Table(displayName=name.replace(" ", "") + "Tbl", ref=f"A1:{get_column_letter(len(df.columns))}{len(df) + 1}")
        t.tableStyleInfo = TableStyleInfo(name="TableStyleMedium2", showRowStripes=True); ws.add_table(t)
    for i, col in enumerate(df.columns, 1): ws.column_dimensions[get_column_letter(i)].width = max(12, min(30, len(str(col)) + 4))
    ws.freeze_panes = "A2"
    return ws

def main():
    wb = Workbook(); wb.remove(wb.active)
    raw = pd.read_csv(RAW / "order_items.csv"); sheet(wb, "Raw Data", raw)
    master = pd.read_csv(PROC / "master_sales.csv")
    keep = ["order_id", "customer_id", "order_status", "order_month", "customer_city", "product_name", "product_category", "quantity", "price", "freight_value", "revenue", "delivery_days", "is_late", "review_score", "is_revenue"]
    cd = master[keep]; wc = sheet(wb, "Cleaned Data", cd)   # pivot-ready flat table
    res, monthly, daily, cat, city = sales_analysis.run()

    # Sales Summary with live formulas over Cleaned Data
    ws = wb.create_sheet("Sales Summary"); n = len(cd) + 1
    ws["A1"] = "ShopInsight – Sales Summary"; ws["A1"].font = Font(size=16, bold=True, color="1D4ED8")
    k = [("Total Revenue", f"=SUMIFS('Cleaned Data'!K2:K{n},'Cleaned Data'!O2:O{n},1)"),
         ("Total Orders", "=" + str(res["total_orders"])),
         ("Total Customers", f"=SUMPRODUCT(('Cleaned Data'!B2:B{n}<>\"\")/COUNTIF('Cleaned Data'!B2:B{n},'Cleaned Data'!B2:B{n}&\"\"))"),
         ("Average Order Value", None), ("Late Delivery %", f"=AVERAGEIFS('Cleaned Data'!M2:M{n},'Cleaned Data'!C2:C{n},\"delivered\")")]
    for i, (lab, f) in enumerate(k, 3):
        ws.cell(i, 1, lab).font = Font(bold=True); ws.cell(i, 2, f)
    ws["B6"] = "=B3/" + str(int(master[master.is_revenue == 1].order_id.nunique()))
    ws["B3"].number_format = ws["B6"].number_format = "#,##0.00"; ws["B7"].number_format = "0.0%"
    ws["A10"], ws["B10"], ws["C10"] = "Month", "Revenue", "Growth %"
    for c in ws[10]: c.fill, c.font = HDR, WHITE
    for i, (m, r) in enumerate(monthly.iterrows(), 11):
        ws.cell(i, 1, m); ws.cell(i, 2, float(r.revenue))
        ws.cell(i, 3, f"=IF(ROW()=11,\"\",B{i}/B{i-1}-1)").number_format = "0.0%"
    last = 10 + len(monthly)
    ws.conditional_formatting.add(f"C12:C{last}", CellIsRule(operator="lessThan", formula=["0"], font=Font(color="C00000")))
    ws.conditional_formatting.add(f"B11:B{last}", ColorScaleRule(start_type="min", start_color="DBEAFE", end_type="max", end_color="1D4ED8"))
    ch = LineChart(); ch.title = "Monthly Revenue"; ch.add_data(Reference(ws, min_col=2, min_row=10, max_row=last), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=11, max_row=last)); ch.width, ch.height = 22, 9; ws.add_chart(ch, "E3")
    ws.column_dimensions["A"].width = 24; ws.column_dimensions["B"].width = 18

    cres, cust = customer_analysis.run(); cust["segment"] = cust.segment.astype(str)
    w = sheet(wb, "Customer Analysis", cust.head(200)); w.conditional_formatting.add("C2:C201", ColorScaleRule(start_type="min", start_color="FFFFFF", end_type="max", end_color="22C55E"))
    prod, pcat = product_analysis.run(); sheet(wb, "Product Analysis", prod.sort_values("revenue", ascending=False).head(50))
    d, rc = delivery_analysis.run()
    dd = pd.DataFrame([("Average delivery days", d["avg_delivery_days"]), ("Late delivery %", d["late_pct"]), ("On-time %", d["on_time_pct"]),
                       ("Cancelled orders", d["cancelled_orders"]), ("Average review score", d["avg_review"])], columns=["Metric", "Value"])
    sheet(wb, "Delivery Analysis", dd, table=False)
    wcat = sheet(wb, "Category Analysis", pcat)
    bc = BarChart(); bc.type = "bar"; bc.title = "Revenue by Category"; bc.add_data(Reference(wcat, min_col=3, min_row=1, max_row=len(pcat) + 1), titles_from_data=True)
    bc.set_categories(Reference(wcat, min_col=1, min_row=2, max_row=len(pcat) + 1)); bc.width, bc.height = 18, 9; wcat.add_chart(bc, "F2")
    wd = wb.create_sheet("Dashboard Data")
    wd.append(["KPI", "Value"])
    for kv in [("Revenue", res["total_revenue"]), ("Orders", res["total_orders"]), ("Customers", cres["total_customers"]), ("Avg Order Value", res["avg_order_value"])]: wd.append([kv[0], float(kv[1])])
    wd.append([]); wd.append(["Top Products", "Revenue"])
    for r in prod.sort_values("revenue", ascending=False).head(5).itertuples(): wd.append([r.product_name, r.revenue])
    wd.append([]); wd.append(["Top Categories", "Revenue"])
    for c, r in pcat.head(5).iterrows(): wd.append([c, r.revenue])
    for c in (wd[1]): c.fill, c.font = HDR, WHITE
    wd.column_dimensions["A"].width = 26
    out = EXPORTS / "ShopInsight_Report.xlsx"; wb.save(out); print("Saved", out)
if __name__ == "__main__": main()
