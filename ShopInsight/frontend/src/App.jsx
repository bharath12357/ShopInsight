import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./context/AuthContext";
import Layout from "./components/Layout";
import { Loader } from "./components/ui";
import Login from "./pages/Login"; import Register from "./pages/Register"; import Dashboard from "./pages/Dashboard";
import Sales from "./pages/Sales"; import Customers from "./pages/Customers"; import Products from "./pages/Products";
import Orders from "./pages/Orders"; import Reports from "./pages/Reports"; import Profile from "./pages/Profile"; import NotFound from "./pages/NotFound";

function Protected({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <Loader />;
  return user ? children : <Navigate to="/login" replace />;
}
function Public({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <Loader />;
  return user ? <Navigate to="/" replace /> : children;
}
export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Public><Login /></Public>} />
      <Route path="/register" element={<Public><Register /></Public>} />
      <Route element={<Protected><Layout /></Protected>}>
        <Route index element={<Dashboard />} /><Route path="sales" element={<Sales />} /><Route path="customers" element={<Customers />} />
        <Route path="products" element={<Products />} /><Route path="orders" element={<Orders />} /><Route path="reports" element={<Reports />} />
        <Route path="profile" element={<Profile />} />
      </Route>
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
