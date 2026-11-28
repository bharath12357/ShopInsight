import { useEffect, useState } from "react";
import api, { errMsg } from "../api";
import { money } from "../csv";

export const COLORS = ["#1d4ed8", "#3b82f6", "#60a5fa", "#93c5fd", "#64748b", "#94a3b8", "#0ea5e9", "#1e3a8a", "#cbd5e1", "#475569"];

export const Loader = () => <div className="center"><div className="spinner" /><span>Loading…</span></div>;
export const ErrorBox = ({ message }) => message ? <div className="alert error">{message}</div> : null;
export const Empty = ({ text = "No data for the selected filters." }) => <div className="empty">📭 {text}</div>;

export function KpiCard({ label, value, sub, accent }) {
  return <div className={"kpi" + (accent ? " " + accent : "")}><div className="kpi-label">{label}</div><div className="kpi-value">{value}</div>{sub && <div className="kpi-sub">{sub}</div>}</div>;
}
export function Card({ title, action, children, className = "" }) {
  return <section className={"card " + className}><div className="card-head"><h3>{title}</h3>{action}</div>{children}</section>;
}

/** Fetch hook: re-fetches when url/params change. */
export function useFetch(url, params) {
  const [data, setData] = useState(null); const [loading, setLoading] = useState(true); const [error, setError] = useState("");
  const key = url + JSON.stringify(params || {});
  useEffect(() => {
    let live = true; setLoading(true); setError("");
    api.get(url, { params }).then((r) => live && setData(r.data)).catch((e) => live && setError(errMsg(e))).finally(() => live && setLoading(false));
    return () => { live = false; };
    // eslint-disable-next-line
  }, [key]);
  return { data, loading, error };
}

export function Filters({ filters, setFilters, showCategory = true }) {
  const { data: cats } = useFetch("/dashboard/categories");
  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });
  return (
    <div className="filters">
      <label>From<input type="date" value={filters.start || ""} onChange={set("start")} /></label>
      <label>To<input type="date" value={filters.end || ""} onChange={set("end")} /></label>
      {showCategory && <label>Category<select value={filters.category || ""} onChange={set("category")}><option value="">All categories</option>{(cats || []).map((c) => <option key={c}>{c}</option>)}</select></label>}
      <button className="btn ghost" onClick={() => setFilters({})}>Reset</button>
    </div>
  );
}

export function Pagination({ page, pages, total, onPage }) {
  return (
    <div className="pager"><span>{total} records</span>
      <div><button className="btn ghost" disabled={page <= 1} onClick={() => onPage(page - 1)}>‹ Prev</button>
        <span className="pg">Page {page} of {pages}</span>
        <button className="btn ghost" disabled={page >= pages} onClick={() => onPage(page + 1)}>Next ›</button></div></div>
  );
}

/** Paginated, searchable server table with CSV export. */
export function DataTable({ url, columns, extraParams = {}, searchPlaceholder = "Search…", exportName = "export.csv", statusFilter }) {
  const [page, setPage] = useState(1); const [search, setSearch] = useState(""); const [q, setQ] = useState(""); const [status, setStatus] = useState("");
  useEffect(() => { const t = setTimeout(() => { setQ(search); setPage(1); }, 350); return () => clearTimeout(t); }, [search]);
  const params = { page, page_size: 10, search: q || undefined, status: status || undefined, ...extraParams };
  const { data, loading, error } = useFetch(url, params);
  const exportAll = async () => {
    const { downloadCsv } = await import("../csv");
    const r = await api.get(url, { params: { ...params, page: 1, page_size: 200 } }); downloadCsv(exportName, r.data.items);
  };
  return (
    <div>
      <div className="toolbar">
        <input className="search" placeholder={searchPlaceholder} value={search} onChange={(e) => setSearch(e.target.value)} />
        {statusFilter && <select value={status} onChange={(e) => { setStatus(e.target.value); setPage(1); }}><option value="">All statuses</option>{["delivered", "shipped", "processing", "approved", "canceled", "unavailable"].map((s) => <option key={s}>{s}</option>)}</select>}
        <button className="btn" onClick={exportAll} disabled={!data?.items?.length}>⬇ Export CSV</button>
      </div>
      <ErrorBox message={error} />
      {loading ? <Loader /> : !data?.items?.length ? <Empty text="No records match your search." /> : (
        <>
          <div className="table-wrap"><table><thead><tr>{columns.map((c) => <th key={c.key}>{c.label}</th>)}</tr></thead>
            <tbody>{data.items.map((r, i) => <tr key={i}>{columns.map((c) => <td key={c.key}>{c.render ? c.render(r[c.key], r) : r[c.key]}</td>)}</tr>)}</tbody></table></div>
          <Pagination page={data.page} pages={data.pages} total={data.total} onPage={setPage} />
        </>)}
    </div>
  );
}
export const StatusBadge = (s) => <span className={"badge " + s}>{s}</span>;
export { money };
