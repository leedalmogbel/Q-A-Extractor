import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import api from "../services/api";

export default function Register() {
    const [form, setForm] = useState({ email: "", username: "", password: "", role: "student" });
    const [error, setError] = useState("");
    const navigate = useNavigate();

    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            await api.post("/auth/register", form);
            navigate("/login");
        } catch (err) {
            setError(err.response?.data?.detail || "Registration failed");
        }
    };

    return (
        <div style={{ maxWidth: 400, margin: "80px auto", padding: 24 }}>
            <h1>Register</h1>
            {error && <p style={{ color: "red" }}>{error}</p>}
            <form onSubmit={handleSubmit}>
                <input type="email" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }} />
                <input placeholder="Username" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} required style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }} />
                <input type="password" placeholder="Password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }} />
                <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })} style={{ display: "block", width: "100%", marginBottom: 12, padding: 8 }}>
                    <option value="student">Student</option>
                    <option value="teacher">Teacher</option>
                </select>
                <button type="submit" style={{ width: "100%", padding: 10 }}>Register</button>
            </form>
            <p>Already have an account? <Link to="/login">Login</Link></p>
        </div>
    );
}
