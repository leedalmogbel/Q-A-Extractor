import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

export default function StudentDashboard() {
    const [file, setFile] = useState(null);
    const [results, setResults] = useState([]);
    const [classrooms, setClassrooms] = useState([]);
    const [accessCode, setAccessCode] = useState("");
    const [message, setMessage] = useState("");
    const navigate = useNavigate();
    const user = JSON.parse(localStorage.getItem("user") || "{}");

    useEffect(() => {
        api.get("/student/results").then((r) => setResults(r.data)).catch(() => {});
        api.get("/student/classrooms").then((r) => setClassrooms(r.data)).catch(() => {});
    }, []);

    const handleUpload = async (e) => {
        e.preventDefault();
        if (!file) return;
        const formData = new FormData();
        formData.append("file", file);
        const { data } = await api.post("/student/upload-pdf", formData);
        navigate(`/student/reviewer/${data.pdf_id}`);
    };

    const handleJoin = async (e) => {
        e.preventDefault();
        try {
            const { data } = await api.post("/classroom/join", { access_code: accessCode });
            navigate(`/student/classroom/${data.classroom_id}`);
        } catch (err) {
            setMessage(err.response?.data?.detail || "Failed to join");
        }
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
                    <h1>Scholar's Hall</h1>
                    <p className="text-sm text-muted">Welcome back, {user.username || "student"}</p>
                </div>
                <button className="btn-ghost" onClick={logout}>Sign Out</button>
            </div>

            <div className="card">
                <h2>Upload Study Material</h2>
                <p className="text-sm text-muted mb-4">Upload a PDF to generate a study reviewer and quiz</p>
                <form onSubmit={handleUpload}>
                    <div className="form-group">
                        <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files[0])} />
                    </div>
                    <button type="submit" className="btn-primary" disabled={!file}>Upload & Generate Reviewer</button>
                </form>
            </div>

            <div className="card">
                <h2>Join a Classroom</h2>
                <p className="text-sm text-muted mb-4">Enter the access code from your teacher</p>
                <form onSubmit={handleJoin} className="form-row">
                    <input type="text" placeholder="e.g. ABC123" value={accessCode} onChange={(e) => setAccessCode(e.target.value)} className="flex-1" style={{ textTransform: "uppercase", letterSpacing: "0.1em", fontWeight: 600 }} />
                    <button type="submit" className="btn-gold">Join</button>
                </form>
                {message && <div className="alert alert-error mt-4">{message}</div>}
            </div>

            {classrooms.length > 0 && (
                <>
                    <h2>My Classrooms</h2>
                    {classrooms.map((c) => (
                        <div key={c.id} className="card card-clickable" onClick={() => navigate(`/student/classroom/${c.id}`)}>
                            <div className="flex justify-between items-center">
                                <div>
                                    <div className="card-header">{c.name}</div>
                                    <p className="card-subtitle">Teacher: {c.teacher}</p>
                                </div>
                                <span className="text-muted">&rarr;</span>
                            </div>
                        </div>
                    ))}
                </>
            )}

            <div className="card">
                <h2>Quest Log</h2>
                {results.length === 0 ? (
                    <p className="empty-state">No quests completed yet. Upload a PDF or join a classroom to begin.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Quest</th>
                                <th>Score</th>
                                <th>Date</th>
                            </tr>
                        </thead>
                        <tbody>
                            {results.map((r, i) => (
                                <tr key={i}>
                                    <td>Quiz #{r.quiz_id}</td>
                                    <td><strong>{r.score}/{r.total}</strong></td>
                                    <td className="text-muted text-sm">{r.submitted_at}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>
        </div>
    );
}
