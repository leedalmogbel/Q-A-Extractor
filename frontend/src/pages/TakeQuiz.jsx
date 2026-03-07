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

    return (
        <div style={{ maxWidth: 700, margin: "40px auto", padding: 24 }}>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <h1>Quiz</h1>
                {timeLeft !== null && <span style={{ fontSize: 20, fontWeight: "bold", color: timeLeft < 30 ? "red" : "inherit" }}>Time: {Math.floor(timeLeft / 60)}:{String(timeLeft % 60).padStart(2, "0")}</span>}
            </div>

            {questions.length === 0 ? (
                <p>No questions available.</p>
            ) : (
                <form onSubmit={(e) => { e.preventDefault(); handleSubmit(); }}>
                    {questions.map((q, i) => (
                        <div key={q.id} style={{ marginBottom: 24, padding: 16, border: "1px solid #ccc", borderRadius: 8 }}>
                            <p style={{ fontWeight: "bold" }}>{i + 1}. {q.question_text}</p>
                            {quizType === "multiple_choice" && q.options ? (
                                <div>
                                    {q.options.map((opt, j) => (
                                        <label key={j} style={{ display: "block", marginBottom: 4, cursor: "pointer" }}>
                                            <input type="radio" name={`q-${q.id}`} value={opt} checked={answers[String(q.id)] === opt} onChange={() => setAnswers({ ...answers, [String(q.id)]: opt })} />
                                            {" "}{opt}
                                        </label>
                                    ))}
                                </div>
                            ) : (
                                <input type="text" placeholder="Your answer" value={answers[String(q.id)] || ""} onChange={(e) => setAnswers({ ...answers, [String(q.id)]: e.target.value })} style={{ width: "100%", padding: 8, marginTop: 8 }} />
                            )}
                        </div>
                    ))}
                    <button type="submit" style={{ padding: "12px 24px", fontSize: 16 }}>Submit Quiz</button>
                </form>
            )}
        </div>
    );
}
