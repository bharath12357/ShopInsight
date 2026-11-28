import { Link } from "react-router-dom";
export default function NotFound() {
  return <div className="auth-page"><div className="auth-card" style={{ textAlign: "center" }}><h1 style={{ fontSize: 64, margin: 0, color: "#1d4ed8" }}>404</h1><p className="muted">This page does not exist.</p><Link className="btn" to="/">Back to dashboard</Link></div></div>;
}
