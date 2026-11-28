import axios from "axios";
const api = axios.create({ baseURL: import.meta.env.VITE_API_URL || "http://localhost:5000/api", withCredentials: true });
export const errMsg = (e) => e?.response?.data?.error || (e?.request ? "Cannot reach the server. Is the Flask backend running on port 5000?" : e.message);
export default api;
