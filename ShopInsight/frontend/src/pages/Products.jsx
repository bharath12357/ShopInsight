import { useState } from "react";
import { Card, DataTable, Filters, useFetch } from "../components/ui";
import { CategoryChart, TopProductsChart } from "./Dashboard";
import { money } from "../csv";
export default function Products() {
  const [filters, setFilters] = useState({}); const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v));
  return (
    <div><div className="page-head"><h1>Product Analytics</h1><p className="muted">Best sellers and category performance</p></div>
      <Filters filters={filters} setFilters={setFilters} />
      <div className="grid-2"><Card title="Top 10 Products by Revenue"><TopProductsChart params={params} /></Card><Card title="Category Revenue"><CategoryChart params={params} /></Card></div>
      <Card title="Product Catalogue"><DataTable url="/products" extraParams={{ category: params.category }} exportName="products.csv" searchPlaceholder="Search product…" columns={[
        { key: "product_id", label: "ID" }, { key: "product_name", label: "Product" }, { key: "product_category", label: "Category" },
        { key: "base_price", label: "Base price", render: (v) => "$" + v }, { key: "units_sold", label: "Units" }, { key: "revenue", label: "Revenue", render: (v) => money(v) }]} /></Card>
    </div>
  );
}
