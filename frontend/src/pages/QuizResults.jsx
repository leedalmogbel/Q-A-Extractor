import { useLocation, useNavigate } from "react-router-dom";

export default function QuizResults() {
    const location = useLocation();
    const navigate = useNavigate();
    const data = location.state;

    if (!data) return <p style={{ textAlign: "center", marginTop: 40 }}>No results available.</p>;

    const percentage = Math.round((data.score / data.total) * 100);

    return (
        <div style={{ maxWidth: 700, margin: "40px auto", padding: 24 }}>
            <h1>Quiz Results</h1>
            <div style={{ textAlign: "center", marginBottom: 32, padding: 24, border: "2px solid #ccc", borderRadius: 8 }}>
                <p style={{ fontSize: 48, fontWeight: "bold", margin: 0 }}>{data.score}/{data.total}</p>
                <p style={{ fontSize: 24, color: percentage >= 70 ? "green" : percentage >= 50 ? "orange" : "red" }}>{percentage}%</p>
            </div>

            <h2>Answer Review</h2>
            {data.details.map((d, i) => (
                <div key={i} style={{ marginBottom: 16, padding: 12, border: `1px solid ${d.correct ? "green" : "red"}`, borderRadius: 8, backgroundColor: d.correct ? "#f0fff0" : "#fff0f0" }}>
                    <p><strong>Q{i + 1}:</strong> {d.correct ? "Correct" : "Incorrect"}</p>
                    <p>Your answer: {d.your_answer || "(no answer)"}</p>
                    {!d.correct && <p>Correct answer: {d.correct_answer}</p>}
                </div>
            ))}

            <button onClick={() => navigate("/student")} style={{ marginTop: 24, padding: "12px 24px", fontSize: 16 }}>Back to Dashboard</button>
        </div>
    );
}
