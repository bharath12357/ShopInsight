import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, PieChart, Pie, Cell, Legend } from "recharts";
import { Card, DataTable, ErrorBox, KpiCard, Loader, useFetch, COLORS } from "../components/ui";
import { money, num } from "../csv";
export default function Customers() {
  const { data: d, loading, error } = useFetch("/analytics/customer-insights");
  return (
    <div><div className="page-head"><h1>Customer Analytics</h1><p className="muted">Loyalty, segmentation and top spenders</p></div>
      <ErrorBox message={error} />
      {loading ? <Loader /> : d && <>
        <div className="kpi-grid">
          <KpiCard label="Repeat Customers" value={num(d.repeat_customers)} accent="blue" /><KpiCard label="One-time Customers" value={num(d.one_time_customers)} />
          <KpiCard label="Repeat Rate" value={((d.repeat_customers / (d.repeat_customers + d.one_time_customers || 1)) * 100).toFixed(1) + "%"} />
        </div>
        <div className="grid-2">
          <Card title="Customer Segments (Gold>$1000, Silver>$200)"><div style={{ height: 280 }}><ResponsiveContainer><PieChart><Pie data={d.segments} dataKey="customers" nameKey="segment" outerRadius={95} label>{d.segments.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}</Pie><Tooltip /><Legend /></PieChart></ResponsiveContainer></div></Card>
          <Card title="Purchase Frequency"><div style={{ height: 280 }}><ResponsiveContainer><BarChart data={d.frequency}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" /><XAxis dataKey="orders" label={{ value: "Orders placed", position: "insideBottom", offset: -2 }} /><YAxis /><Tooltip /><Bar dataKey="customers" fill="#1d4ed8" radius={[4, 4, 0, 0]} /></BarChart></ResponsiveContainer></div></Card>
          <Card title="New Customers per Month" className="span2"><div style={{ height: 240 }}><ResponsiveContainer><BarChart data={d.new_customers}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" /><XAxis dataKey="month" tick={{ fontSize: 10 }} interval={1} /><YAxis /><Tooltip /><Bar dataKey="new_customers" fill="#60a5fa" /></BarChart></ResponsiveContainer></div></Card>
          <Card title="Top 10 Customers" className="span2"><div className="table-wrap"><table><thead><tr><th>Customer</th><th>City</th><th>Orders</th><th>Spend</th></tr></thead><tbody>
            {d.top_customers.map((c) => <tr key={c.customer_id}><td>{c.name}</td><td>{c.city}</td><td>{c.orders}</td><td>{money(c.spend)}</td></tr>)}</tbody></table></div></Card>
        </div></>}
      <Card title="All Customers"><DataTable url="/customers" exportName="customers.csv" searchPlaceholder="Search name, city or ID…" columns={[
        { key: "customer_id", label: "ID" }, { key: "customer_name", label: "Name" }, { key: "customer_city", label: "City" }, { key: "customer_state", label: "State" },
        { key: "orders", label: "Orders" }, { key: "total_spent", label: "Total spent", render: (v) => money(v) }]} /></Card>
    </div>
  );
}
