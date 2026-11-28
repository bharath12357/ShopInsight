import { useAuth } from "../context/AuthContext";
import { Card } from "../components/ui";
export default function Profile() {
  const { user } = useAuth();
  return (<div><div className="page-head"><h1>Profile</h1></div><Card title="Account details"><dl className="dl">
    <dt>Name</dt><dd>{user.name}</dd><dt>Email</dt><dd>{user.email}</dd><dt>Role</dt><dd><span className={"badge " + (user.role === "admin" ? "delivered" : "shipped")}>{user.role}</span></dd>
    <dt>Member since</dt><dd>{user.created_at}</dd></dl></Card></div>);
}
