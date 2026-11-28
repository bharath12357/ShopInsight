import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { errMsg } from "../api";
import { ErrorBox } from "../components/ui";
export default function Register() {
  const { register } = useAuth(); const nav = useNavigate();
  const [f, setF] = useState({ name: "", email: "", password: "", confirm: "" }); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  const submit = async (e) => { e.preventDefault(); setErr("");
    if (f.password !== f.confirm) return setErr("Passwords do not match");
    setBusy(true);
    try { await register(f.name, f.email, f.password); nav("/"); } catch (x) { const d = x?.response?.data; setErr(d?.fields ? Object.values(d.fields).join(". ") : errMsg(x)); } finally { setBusy(false); } };
  const s = (k) => (e) => setF({ ...f, [k]: e.target.value });
  return (
    <div className="auth-page"><form className="auth-card" onSubmit={submit}>
      <div className="brand dark">🛍️ ShopInsight</div><h2>Create account</h2><p className="muted">Join as an analyst</p>
      <ErrorBox message={err} />
      <label>Full name<input required value={f.name} onChange={s("name")} /></label>
      <label>Email<input type="email" required value={f.email} onChange={s("email")} /></label>
      <label>Password<input type="password" required value={f.password} onChange={s("password")} placeholder="8+ chars, letters and numbers" /></label>
      <label>Confirm password<input type="password" required value={f.confirm} onChange={s("confirm")} /></label>
      <button className="btn block" disabled={busy}>{busy ? "Creating…" : "Create account"}</button>
      <p className="muted">Already registered? <Link to="/login">Sign in</Link></p>
    </form></div>
  );
}
