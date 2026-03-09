import { useState, useEffect } from "react";
import { useParams, useLocation, useNavigate } from "react-router-dom";
import api from "../services/api";

export default function TakeQuiz() {
    const { id } = useParams();
    const location = useLocation();
    const navigate = useNavigate();
    const questions = location.state?.questions || [];
    const quizType = location.state?.quizType || "multiple_choice";
    const timeLimit = location.state?.timeLimit;
    const [answers, setAnswers] = useState({});
    const [timeLeft, setTimeLeft] = useState(timeLimit || null);

    useEffect(() => {
        if (timeLeft === null || timeLeft <= 0) return;
        const timer = setInterval(() => {
            setTimeLeft((prev) => {
                if (prev <= 1) {
                    clearInterval(timer);
                    handleSubmit();
                    return 0;
                }
                return prev - 1;
            });
        }, 1000);
        return () => clearInterval(timer);
    }, [timeLeft]);

    const handleSubmit = async () => {
        const { data } = await api.post("/student/submit-quiz", {
            quiz_id: parseInt(id),
            answers,
        });
        navigate(`/quiz/${id}/results`, { state: data });
    };

    const answered = Object.keys(answers).length;
    const total = questions.length;

    return (
        <div className="page">
            <div className="page-header">
                <div>
                    <h1>The Arena</h1>
                    <p className="text-sm text-muted">{answered} of {total} answered</p>
                </div>
                {timeLeft !== null && (
                    <span className={`timer ${timeLeft < 30 ? "timer-urgent" : ""}`}>
                        {Math.floor(timeLeft / 60)}:{String(timeLeft % 60).padStart(2, "0")}
                    </span>
                )}
            </div>

            {questions.length === 0 ? (
                <div className="card"><p className="empty-state">No questions available.</p></div>
            ) : (
                <form onSubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
                    {questions.map((q, i) => (
                        <div key={q.id} className="card">
                            <p style={{ fontFamily: "var(--font-display)", fontSize: "0.9rem", color: "var(--ink-muted)", marginBottom: 6 }}>
                                Question {i + 1} of {total}
                            </p>
                            <p style={{ fontWeight: 500, fontSize: "1.05rem", lineHeight: 1.6, marginBottom: 16 }}>{q.question_text}</p>

                            {quizType === "multiple_choice" && q.options ? (
                                <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                                    {q.options.map((opt, j) => {
                                        const selected = answers[String(q.id)] === opt;
                                        return (
                                            <label
                                                key={j}
                                                style={{
                                                    display: "flex",
                                                    alignItems: "center",
                                                    gap: 10,
                                                    padding: "10px 14px",
                                                    borderRadius: "var(--radius-sm)",
                                                    border: selected ? "1.5px solid var(--green-600)" : "1.5px solid rgba(27,43,74,0.1)",
                                                    background: selected ? "rgba(42,66,112,0.05)" : "white",
                                                    cursor: "pointer",
                                                    transition: "all 0.15s ease",
                                                }}
                                            >
                                                <input
                                                    type="radio"
                                                    name={`q-${q.id}`}
                                                    value={opt}
                                                    checked={selected}
                                                    onChange={() => setAnswers({ ...answers, [String(q.id)]: opt })}
                                                />
                                                <span style={{ fontSize: "0.9rem" }}>{opt}</span>
                                            </label>
                                        );
                                    })}
                                </div>
                            ) : (
                                <input
                                    type="text"
                                    placeholder="Type your answer..."
                                    value={answers[String(q.id)] || ""}
                                    onChange={(e) => setAnswers({ ...answers, [String(q.id)]: e.target.value })}
                                />
                            )}
                        </div>
                    ))}

                    <button type="submit" className="btn-gold btn-lg btn-full">Submit Answers</button>
                </form>
            )}
        </div>
    );
}
