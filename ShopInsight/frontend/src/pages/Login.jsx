import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { errMsg } from "../api";
import { ErrorBox } from "../components/ui";
export default function Login() {
  const { login } = useAuth(); const nav = useNavigate();
  const [f, setF] = useState({ email: "", password: "" }); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const submit = async (e) => { e.preventDefault(); setErr(""); setBusy(true);
    try { await login(f.email, f.password); nav("/"); } catch (x) { setErr(errMsg(x)); } finally { setBusy(false); } };
  return (
    <div className="auth-page"><form className="auth-card" onSubmit={submit}>
      <div className="brand dark">🛍️ ShopInsight</div><h2>Welcome back</h2><p className="muted">Sign in to your analytics workspace</p>
      <ErrorBox message={err} />
      <label>Email<input type="email" required value={f.email} onChange={(e) => setF({ ...f, email: e.target.value })} placeholder="admin@shopinsight.com" /></label>
      <label>Password<input type="password" required value={f.password} onChange={(e) => setF({ ...f, password: e.target.value })} /></label>
      <button className="btn block" disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
      <p className="muted small">Demo: admin@shopinsight.com / Admin@123</p>
      <p className="muted">No account? <Link to="/register">Register</Link></p>
    </form></div>
  );
}
