import { useState } from "react";
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, BarChart, Bar, PieChart, Pie, Cell, Legend } from "recharts";
import { Card, ErrorBox, Filters, KpiCard, Loader, Empty, useFetch, COLORS } from "../components/ui";
import { money, num } from "../csv";

function Chart({ url, params, children, height = 280 }) {
  const { data, loading, error } = useFetch(url, params);
  if (loading) return <Loader />; if (error) return <ErrorBox message={error} />; if (!data || !data.length) return <Empty />;
  return <div style={{ height }}><ResponsiveContainer width="100%" height="100%">{children(data)}</ResponsiveContainer></div>;
}
export const MonthlyChart = ({ params }) => <Chart url="/dashboard/monthly-sales" params={params}>{(d) =>
  <LineChart data={d}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" /><XAxis dataKey="month" tick={{ fontSize: 11 }} interval={2} /><YAxis tickFormatter={(v) => "$" + v / 1000 + "k"} /><Tooltip formatter={(v) => money(v)} /><Line type="monotone" dataKey="revenue" stroke="#1d4ed8" strokeWidth={2.5} dot={false} /></LineChart>}</Chart>;
export const CategoryChart = ({ params }) => <Chart url="/dashboard/category-sales" params={params}>{(d) =>
  <BarChart data={d} layout="vertical" margin={{ left: 30 }}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" /><XAxis type="number" tickFormatter={(v) => "$" + v / 1000 + "k"} /><YAxis type="category" dataKey="category" width={110} tick={{ fontSize: 11 }} /><Tooltip formatter={(v) => money(v)} /><Bar dataKey="revenue" fill="#1d4ed8" radius={[0, 4, 4, 0]} /></BarChart>}</Chart>;
const PieC = ({ url, params, nameKey, valueKey }) => <Chart url={url} params={params}>{(d) =>
  <PieChart><Pie data={d} dataKey={valueKey} nameKey={nameKey} innerRadius={55} outerRadius={95} paddingAngle={2}>{d.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}</Pie><Tooltip /><Legend /></PieChart>}</Chart>;
export const PaymentChart = (p) => <PieC url="/dashboard/payment-methods" nameKey="type" valueKey="count" {...p} />;
export const StatusChart = (p) => <PieC url="/dashboard/status-distribution" nameKey="status" valueKey="count" {...p} />;
export const TopProductsChart = ({ params }) => <Chart url="/analytics/top-products" params={{ ...params, limit: 10 }} height={320}>{(d) =>
  <BarChart data={d} layout="vertical" margin={{ left: 40 }}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" /><XAxis type="number" tickFormatter={(v) => "$" + v / 1000 + "k"} /><YAxis type="category" dataKey="name" width={120} tick={{ fontSize: 11 }} /><Tooltip formatter={(v) => money(v)} /><Bar dataKey="revenue" fill="#3b82f6" radius={[0, 4, 4, 0]} /></BarChart>}</Chart>;
export const CityChart = ({ params }) => <Chart url="/dashboard/city-sales" params={params} height={320}>{(d) =>
  <BarChart data={d}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" /><XAxis dataKey="city" tick={{ fontSize: 10 }} interval={0} angle={-30} textAnchor="end" height={70} /><YAxis tickFormatter={(v) => "$" + v / 1000 + "k"} /><Tooltip formatter={(v) => money(v)} /><Bar dataKey="revenue" fill="#64748b" radius={[4, 4, 0, 0]} /></BarChart>}</Chart>;
export const ReviewChart = ({ params }) => <Chart url="/dashboard/review-distribution" params={params}>{(d) =>
  <BarChart data={d}><CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" /><XAxis dataKey="score" label={{ value: "Stars", position: "insideBottom", offset: -2 }} /><YAxis /><Tooltip /><Bar dataKey="count" fill="#1d4ed8" radius={[4, 4, 0, 0]} /></BarChart>}</Chart>;

export default function Dashboard() {
  const [filters, setFilters] = useState({});
  const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v));
  const { data: s, loading, error } = useFetch("/dashboard/summary", params);
  return (
    <div>
      <div className="page-head"><h1>Dashboard</h1><p className="muted">Business performance at a glance</p></div>
      <Filters filters={filters} setFilters={setFilters} />
      <ErrorBox message={error} />
      {loading ? <Loader /> : s && (
        <div className="kpi-grid">
          <KpiCard label="Total Revenue" value={money(s.total_revenue)} accent="blue" />
          <KpiCard label="Total Orders" value={num(s.total_orders)} />
          <KpiCard label="Total Customers" value={num(s.total_customers)} />
          <KpiCard label="Avg Order Value" value={"$" + s.avg_order_value} />
          <KpiCard label="Delivered Orders" value={num(s.delivered_orders)} />
          <KpiCard label="Cancelled Orders" value={num(s.cancelled_orders)} accent="red" />
          <KpiCard label="Late Delivery" value={s.late_delivery_pct + "%"} accent="amber" />
          <KpiCard label="Avg Review Score" value={s.avg_review_score + " ★"} />
        </div>)}
      <div className="grid-2">
        <Card title="Monthly Revenue Trend"><MonthlyChart params={params} /></Card>
        <Card title="Revenue by Category"><CategoryChart params={params} /></Card>
        <Card title="Payment Method Distribution"><PaymentChart params={params} /></Card>
        <Card title="Order Status Distribution"><StatusChart params={params} /></Card>
        <Card title="Top 10 Products"><TopProductsChart params={params} /></Card>
        <Card title="City-wise Sales"><CityChart params={params} /></Card>
        <Card title="Customer Review Distribution"><ReviewChart params={params} /></Card>
      </div>
    </div>
  );
}
