import { useState } from "react";
import { Card, DataTable, Filters, StatusBadge } from "../components/ui";
import { money } from "../csv";
export default function Orders() {
  const [filters, setFilters] = useState({}); const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v));
  return (
    <div><div className="page-head"><h1>Orders</h1><p className="muted">Search, filter and export orders</p></div>
      <Filters filters={filters} setFilters={setFilters} />
      <Card title="Order List"><DataTable url="/orders" extraParams={params} statusFilter exportName="orders.csv" searchPlaceholder="Search order ID, customer or city…" columns={[
        { key: "order_id", label: "Order" }, { key: "order_date", label: "Date" }, { key: "customer_name", label: "Customer" }, { key: "customer_city", label: "City" },
        { key: "order_status", label: "Status", render: StatusBadge }, { key: "order_value", label: "Value", render: (v) => money(v) },
        { key: "delivery_days", label: "Delivery (days)", render: (v) => v ?? "—" }, { key: "is_late", label: "Late?", render: (v, r) => r.order_status === "delivered" ? (v ? "Yes" : "No") : "—" }]} /></Card>
    </div>
  );
}
