import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useState } from "react";
import { useAuth } from "../context/AuthContext";
const links = [["/", "📊", "Dashboard"], ["/sales", "💰", "Sales Analytics"], ["/customers", "👥", "Customer Analytics"], ["/products", "📦", "Product Analytics"], ["/orders", "🧾", "Orders"], ["/reports", "📁", "Reports"], ["/profile", "👤", "Profile"]];
export default function Layout() {
  const { user, logout } = useAuth(); const nav = useNavigate(); const [open, setOpen] = useState(false);
  return (
    <div className="shell">
      <aside className={"sidebar" + (open ? " open" : "")}>
        <div className="brand">🛍️ ShopInsight</div>
        <nav>{links.map(([to, icon, label]) => <NavLink key={to} to={to} end={to === "/"} onClick={() => setOpen(false)}><span>{icon}</span>{label}</NavLink>)}</nav>
        <div className="sidebar-foot"><div className="who"><b>{user.name}</b><small>{user.role}</small></div>
          <button className="btn ghost light" onClick={async () => { await logout(); nav("/login"); }}>Logout</button></div>
      </aside>
      <div className="main">
        <header className="topbar"><button className="menu" onClick={() => setOpen(!open)}>☰</button><h2>E-Commerce Analytics &amp; Intelligence</h2></header>
        <main className="content"><Outlet /></main>
      </div>
    </div>
  );
}
