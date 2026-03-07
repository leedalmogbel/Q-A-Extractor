import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

export default function StudentDashboard() {
    const [file, setFile] = useState(null);
    const [results, setResults] = useState([]);
    const [accessCode, setAccessCode] = useState("");
    const [message, setMessage] = useState("");
    const navigate = useNavigate();

    useEffect(() => {
        api.get("/student/results").then((r) => setResults(r.data)).catch(() => {});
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
            await api.post("/classroom/join", { access_code: accessCode });
            setMessage("Joined successfully!");
            setAccessCode("");
        } catch (err) {
            setMessage(err.response?.data?.detail || "Failed to join");
        }
    };

    const logout = () => {
        localStorage.clear();
        navigate("/login");
    };

    return (
        <div style={{ maxWidth: 700, margin: "40px auto", padding: 24 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <h1>Student Dashboard</h1>
                <button onClick={logout}>Logout</button>
            </div>

            <section style={{ marginBottom: 32, padding: 16, border: "1px solid #ccc", borderRadius: 8 }}>
                <h2>Upload PDF</h2>
                <form onSubmit={handleUpload}>
                    <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files[0])} style={{ marginBottom: 12 }} />
                    <button type="submit" disabled={!file}>Upload & Generate Reviewer</button>
                </form>
            </section>

            <section style={{ marginBottom: 32, padding: 16, border: "1px solid #ccc", borderRadius: 8 }}>
                <h2>Join Classroom</h2>
                <form onSubmit={handleJoin} style={{ display: "flex", gap: 8 }}>
                    <input placeholder="Access Code" value={accessCode} onChange={(e) => setAccessCode(e.target.value)} style={{ padding: 8 }} />
                    <button type="submit">Join</button>
                </form>
                {message && <p style={{ marginTop: 8 }}>{message}</p>}
            </section>

            <section>
                <h2>Past Results</h2>
                {results.length === 0 ? (
                    <p>No quiz attempts yet.</p>
                ) : (
                    <table style={{ width: "100%", borderCollapse: "collapse" }}>
                        <thead>
                            <tr style={{ borderBottom: "2px solid #ccc" }}>
                                <th style={{ textAlign: "left", padding: 8 }}>Quiz ID</th>
                                <th style={{ textAlign: "left", padding: 8 }}>Score</th>
                                <th style={{ textAlign: "left", padding: 8 }}>Date</th>
                            </tr>
                        </thead>
                        <tbody>
                            {results.map((r, i) => (
                                <tr key={i} style={{ borderBottom: "1px solid #eee" }}>
                                    <td style={{ padding: 8 }}>{r.quiz_id}</td>
                                    <td style={{ padding: 8 }}>{r.score}/{r.total}</td>
                                    <td style={{ padding: 8 }}>{r.submitted_at}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </section>
        </div>
    );
}
