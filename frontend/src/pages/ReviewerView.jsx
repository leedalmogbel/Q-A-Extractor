import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../services/api";

export default function ReviewerView() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [reviewer, setReviewer] = useState(null);

    useEffect(() => {
        api.get(`/student/reviewer/${id}`).then((r) => setReviewer(r.data));
    }, [id]);

    if (!reviewer) return <div className="page"><p className="empty-state">Preparing your study reviewer...</p></div>;

    return (
        <div className="page">
            <button className="btn-ghost" onClick={() => navigate("/student")}>&larr; Back to Dashboard</button>

            <div className="page-header" style={{ marginTop: 12 }}>
                <h1>Study Grimoire</h1>
            </div>

            <div className="card">
                <h2>Overview</h2>
                <p style={{ lineHeight: 1.7 }}>{reviewer.overview}</p>
            </div>

            <div className="card">
                <h2>Key Terminologies</h2>
                {reviewer.key_terminologies.map((t, i) => (
                    <div key={i} style={{ marginBottom: 16, paddingBottom: 16, borderBottom: i < reviewer.key_terminologies.length - 1 ? "1px solid rgba(27,43,74,0.08)" : "none" }}>
                        <strong style={{ color: "var(--green-700)", fontFamily: "var(--font-display)", fontSize: "0.95rem" }}>{t.term}</strong>
                        <p className="text-sm" style={{ marginTop: 4 }}>{t.definition}</p>
                    </div>
                ))}
            </div>

            <div className="card">
                <h2>Main Study Points</h2>
                <ul style={{ paddingLeft: 20 }}>
                    {reviewer.main_study_points.map((point, i) => (
                        <li key={i} style={{ marginBottom: 10, lineHeight: 1.6 }}>{point}</li>
                    ))}
                </ul>
            </div>

            <div className="mt-6">
                <button className="btn-gold btn-lg btn-full" onClick={() => navigate(`/student/quiz-settings/${id}`)}>
                    Proceed to Quiz
                </button>
            </div>
        </div>
    );
}
