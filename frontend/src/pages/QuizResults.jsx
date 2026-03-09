import { useLocation, useNavigate } from "react-router-dom";

export default function QuizResults() {
    const location = useLocation();
    const navigate = useNavigate();
    const data = location.state;

    if (!data) return <div className="page"><p className="empty-state">No results available.</p></div>;

    const percentage = Math.round((data.score / data.total) * 100);
    const grade = percentage >= 90 ? "Legendary" : percentage >= 70 ? "Skilled" : percentage >= 50 ? "Apprentice" : "Novice";

    return (
        <div className="page">
            <div className="page-header">
                <h1>Quest Complete</h1>
            </div>

            <div className="card text-center" style={{ padding: 40 }}>
                <div className="score-ring" style={{
                    background: percentage >= 70
                        ? "linear-gradient(135deg, rgba(42,66,112,0.08), rgba(212,153,58,0.08))"
                        : percentage >= 50
                            ? "rgba(212,153,58,0.08)"
                            : "rgba(196,64,64,0.06)"
                }}>
                    <span className="score-value">{data.score}/{data.total}</span>
                    <span className="score-label">{percentage}%</span>
                </div>
                <p style={{
                    fontFamily: "var(--font-display)",
                    fontSize: "1.2rem",
                    fontWeight: 600,
                    color: percentage >= 70 ? "var(--green-600)" : percentage >= 50 ? "var(--gold-400)" : "var(--red-500)",
                }}>
                    {grade}
                </p>
            </div>

            <h2 className="mb-4">Answer Review</h2>
            {data.details.map((d, i) => (
                <div key={i} className={`card ${d.correct ? "result-correct" : "result-incorrect"}`}>
                    <div className="flex justify-between items-center" style={{ marginBottom: 8 }}>
                        <span style={{ fontFamily: "var(--font-display)", fontSize: "0.85rem", color: "var(--ink-muted)" }}>Question {i + 1}</span>
                        <span className={`badge ${d.correct ? "badge-easy" : "badge-hard"}`}>
                            {d.correct ? "Correct" : "Incorrect"}
                        </span>
                    </div>
                    <p className="text-sm" style={{ marginBottom: 4 }}>
                        <span className="text-muted">Your answer:</span> {d.your_answer || "(no answer)"}
                    </p>
                    {!d.correct && (
                        <p className="text-sm">
                            <span className="text-muted">Correct answer:</span> <strong>{d.correct_answer}</strong>
                        </p>
                    )}
                </div>
            ))}

            <div className="mt-6">
                <button className="btn-primary btn-lg btn-full" onClick={() => navigate("/student")}>Return to Hall</button>
            </div>
        </div>
    );
}
