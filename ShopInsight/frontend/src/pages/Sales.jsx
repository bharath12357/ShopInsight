import { useState } from "react";
import { Card, Filters, useFetch, Loader, ErrorBox } from "../components/ui";
import { MonthlyChart, CategoryChart, CityChart } from "./Dashboard";
import { downloadCsv, money } from "../csv";
export default function Sales() {
  const [filters, setFilters] = useState({}); const params = Object.fromEntries(Object.entries(filters).filter(([, v]) => v));
  const { data, loading, error } = useFetch("/dashboard/monthly-sales", params);
  return (
    <div><div className="page-head"><h1>Sales Analytics</h1><p className="muted">Revenue trends, growth and regional performance</p></div>
      <Filters filters={filters} setFilters={setFilters} />
      <div className="grid-2">
        <Card title="Monthly Revenue"><MonthlyChart params={params} /></Card>
        <Card title="Revenue by Category"><CategoryChart params={params} /></Card>
        <Card title="Top Cities"><CityChart params={params} /></Card>
        <Card title="Monthly Growth" action={<button className="btn ghost" onClick={() => downloadCsv("monthly_sales.csv", data)} disabled={!data?.length}>⬇ CSV</button>}>
          <ErrorBox message={error} />{loading ? <Loader /> :
            <div className="table-wrap short"><table><thead><tr><th>Month</th><th>Revenue</th><th>Orders</th><th>MoM %</th></tr></thead><tbody>
              {(data || []).map((r) => <tr key={r.month}><td>{r.month}</td><td>{money(r.revenue)}</td><td>{r.orders}</td>
                <td className={r.growth_pct < 0 ? "neg" : "pos"}>{r.growth_pct == null ? "—" : r.growth_pct + "%"}</td></tr>)}</tbody></table></div>}
        </Card>
      </div></div>
  );
}
