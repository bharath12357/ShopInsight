# Power BI Desktop Guide (free)
> A `.pbix` file can only be authored inside Power BI Desktop (Windows), so this guide gives every step. Save your file as `powerbi/ShopInsight.pbix`.

## 1. Import
Home → **Get data → Text/CSV** → load from `data/processed/`: `orders.csv`, `order_items.csv`, `customers.csv`, `products.csv`, `payments.csv`, `reviews.csv`, `sellers.csv` (optionally `master_sales.csv`).
## 2. Power Query (Transform data)
Check types: dates → *Date/Time*, price/revenue → *Decimal*, quantity/is_late/review_score → *Whole number*. Remove nothing else – data is already clean. Close & Apply.
## 3. Date table (Modeling → New table)
```DAX
DimDate = ADDCOLUMNS(CALENDAR(DATE(2023,1,1), DATE(2025,3,31)),
  "Year", YEAR([Date]), "MonthNo", MONTH([Date]), "Month", FORMAT([Date],"MMM yyyy"), "YearMonth", FORMAT([Date],"yyyy-MM"))
```
Select the Month column → Column tools → **Sort by column → MonthNo** (or sort by YearMonth). Mark as date table (Table tools).
## 4. Calculated columns
In `orders` table: `OrderDate = DATEVALUE(LEFT(orders[order_purchase_date],10))`
In `order_items`: `LineRevenue = order_items[quantity] * order_items[price]`
In `orders` (cross-table): `IsRevenueOrder = IF(orders[order_status] IN {"canceled","unavailable"}, 0, 1)`
In `order_items`: `RevenueLine = order_items[LineRevenue] * RELATED(orders[IsRevenueOrder])`
## 5. Star schema / relationships (Model view)
Fact tables: `order_items` (grain: item) and `orders`. Dimensions: `customers`, `products`, `sellers`, `DimDate`.
- `customers[customer_id]` 1→* `orders[customer_id]`
- `orders[order_id]` 1→* `order_items[order_id]`, `payments[order_id]`, `reviews[order_id]`
- `products[product_id]` 1→* `order_items[product_id]`; `sellers[seller_id]` 1→* `order_items[seller_id]`
- `DimDate[Date]` 1→* `orders[OrderDate]`
All single-direction (dimension filters fact). Delete any auto-created duplicate relationships.
## 6. DAX measures (create a table "Measures": Home → Enter data → empty)
```DAX
Total Revenue = SUM(order_items[RevenueLine])
Total Orders = DISTINCTCOUNT(orders[order_id])
Total Customers = DISTINCTCOUNT(orders[customer_id])
Average Order Value = DIVIDE([Total Revenue], CALCULATE(DISTINCTCOUNT(order_items[order_id]), orders[IsRevenueOrder]=1))
Total Quantity Sold = CALCULATE(SUM(order_items[quantity]), orders[IsRevenueOrder]=1)
Average Review Score = AVERAGE(reviews[review_score])
Cancelled Orders = CALCULATE([Total Orders], orders[order_status]="canceled")
Delivered Orders = CALCULATE([Total Orders], orders[order_status]="delivered")
Late Delivery Percentage = DIVIDE(CALCULATE(COUNTROWS(orders), orders[order_status]="delivered", orders[is_late]=1), [Delivered Orders])
Revenue Growth % = VAR Prev = CALCULATE([Total Revenue], DATEADD(DimDate[Date], -1, MONTH)) RETURN DIVIDE([Total Revenue] - Prev, Prev)
New Customers = COUNTROWS(FILTER(customers, customers[FirstOrderDate] >= MIN(DimDate[Date]) && customers[FirstOrderDate] <= MAX(DimDate[Date])))
```
Format: revenue → Currency; percentages → Percentage.
Customer columns (in `customers`, Modeling → New column):
```DAX
FirstOrderDate = CALCULATE(MIN(orders[OrderDate]))
OrderCount = COUNTROWS(RELATEDTABLE(orders))
Spend = SUMX(RELATEDTABLE(orders), CALCULATE(SUM(order_items[RevenueLine])))
Segment = SWITCH(TRUE(), [Spend]>1000,"Gold", [Spend]>200,"Silver", [Spend]>0,"Bronze", "Inactive")
CustomerType = IF([OrderCount]>1, "Repeat", "One-time")
```
> Note: the DAX in this guide could not be executed in this build environment (no Power BI Desktop on Linux). Expected check values: Total Revenue ≈ 779,971; Average Order Value ≈ 329.10; Cancelled Orders = 107.
## 7. Pages and visuals (Insert from the Visualizations pane)
**Page 1 Executive Overview:** 4 *Card* visuals (Revenue, Orders, Customers, AOV) · *Line chart* X=DimDate[Month], Y=Total Revenue · *Clustered bar* Axis=products[product_category], Value=Total Revenue · Slicers: DimDate[Year], products[product_category].
**Page 2 Product Performance:** *Bar* Axis=products[product_name], Value=Total Revenue, filter Visual → Top N = 10 by Total Revenue · *Column* category vs Total Quantity Sold · *Table* product, category, revenue, quantity.
**Page 3 Customer Insights:** *Card* New Customers · *Donut* Legend=Segment, Value=count of customer_id · *Map or bar* customers[customer_city] vs Total Revenue · *Column* repeat vs one-time (calculated column OrderCount).
**Page 4 Delivery & Satisfaction:** Cards for Late Delivery Percentage, Cancelled Orders, Average Review Score · *Column* reviews[review_score] vs count · *Line* Late Delivery Percentage by month · *Donut* order_status.
## 8. Formatting
View → Themes → pick a blue theme. Format pane: titles on, consistent fonts (Segoe UI), cards with white background and light-grey border, align visuals using Format → Align, add slicer sync (View → Sync slicers).
## 9. Save / export
File → Save as `powerbi/ShopInsight.pbix`. Export PDF: File → Export → PDF. Screenshots → `screenshots/`.
