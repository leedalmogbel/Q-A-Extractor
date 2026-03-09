import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

export default function TeacherDashboard() {
    const [classrooms, setClassrooms] = useState([]);
    const [name, setName] = useState("");
    const navigate = useNavigate();
    const user = JSON.parse(localStorage.getItem("user") || "{}");

    const fetchClassrooms = async () => {
        try {
            const { data } = await api.get("/teacher/classrooms");
            setClassrooms(data);
        } catch {}
    };

    useEffect(() => { fetchClassrooms(); }, []);

    const handleCreate = async (e) => {
        e.preventDefault();
        await api.post("/teacher/classroom", { name });
        await fetchClassrooms();
        setName("");
    };

    const logout = () => {
        localStorage.removeItem("token");
        localStorage.removeItem("user");
        navigate("/login");
    };

    return (
        <div className="page">
            <div className="page-header">
                <div>
                    <h1>Forge Master</h1>
                    <p className="text-sm text-muted">Welcome, {user.username || "teacher"}</p>
                </div>
                <button className="btn-ghost" onClick={logout}>Sign Out</button>
            </div>

            <div className="card">
                <h2>Create Classroom</h2>
                <p className="text-sm text-muted mb-4">Set up a new classroom for your students</p>
                <form onSubmit={handleCreate} className="form-row">
                    <input type="text" placeholder="e.g. Biology 101" value={name} onChange={(e) => setName(e.target.value)} required className="flex-1" />
                    <button type="submit" className="btn-primary">Create</button>
                </form>
            </div>

            <h2>My Classrooms</h2>
            {classrooms.length === 0 ? (
                <div className="card">
                    <p className="empty-state">No classrooms yet. Create one above to get started.</p>
                </div>
            ) : (
                classrooms.map((c) => (
                    <div key={c.id} className="card card-clickable" onClick={() => navigate(`/teacher/classroom/${c.id}`)}>
                        <div className="flex justify-between items-center">
                            <div>
                                <div className="card-header">{c.name}</div>
                                <p className="card-subtitle">Access Code: <strong className="text-gold">{c.access_code}</strong></p>
                            </div>
                            <span className="text-muted">&rarr;</span>
                        </div>
                    </div>
                ))
            )}
        </div>
    );
}
