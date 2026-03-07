import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

export default function TeacherDashboard() {
    const [classrooms, setClassrooms] = useState([]);
    const [name, setName] = useState("");
    const navigate = useNavigate();

    const fetchClassrooms = async () => {
        // Teacher doesn't have a list endpoint in our API, so we store locally
        const stored = JSON.parse(localStorage.getItem("classrooms") || "[]");
        setClassrooms(stored);
    };

    useEffect(() => { fetchClassrooms(); }, []);

    const handleCreate = async (e) => {
        e.preventDefault();
        const { data } = await api.post("/teacher/classroom", { name });
        const updated = [...classrooms, data];
        localStorage.setItem("classrooms", JSON.stringify(updated));
        setClassrooms(updated);
        setName("");
    };

    const logout = () => {
        localStorage.clear();
        navigate("/login");
    };

    return (
        <div style={{ maxWidth: 700, margin: "40px auto", padding: 24 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <h1>Teacher Dashboard</h1>
                <button onClick={logout}>Logout</button>
            </div>

            <section style={{ marginBottom: 32, padding: 16, border: "1px solid #ccc", borderRadius: 8 }}>
                <h2>Create Classroom</h2>
                <form onSubmit={handleCreate} style={{ display: "flex", gap: 8 }}>
                    <input placeholder="Classroom Name" value={name} onChange={(e) => setName(e.target.value)} required style={{ flex: 1, padding: 8 }} />
                    <button type="submit">Create</button>
                </form>
            </section>

            <section>
                <h2>My Classrooms</h2>
                {classrooms.length === 0 ? (
                    <p>No classrooms yet.</p>
                ) : (
                    <div>
                        {classrooms.map((c) => (
                            <div key={c.id} style={{ padding: 16, marginBottom: 12, border: "1px solid #ccc", borderRadius: 8, cursor: "pointer" }} onClick={() => navigate(`/teacher/classroom/${c.id}`)}>
                                <h3 style={{ margin: 0 }}>{c.name}</h3>
                                <p style={{ margin: "4px 0 0", color: "#666" }}>Access Code: <strong>{c.access_code}</strong></p>
                            </div>
                        ))}
                    </div>
                )}
            </section>
        </div>
    );
}
