import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../services/api";

export default function StudentClassroom() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [classroom, setClassroom] = useState(null);
    const [error, setError] = useState("");

    useEffect(() => {
        api.get(`/student/classroom/${id}`)
            .then((r) => setClassroom(r.data))
            .catch(() => setError("Failed to load classroom"));
    }, [id]);

    const handleTakeQuiz = async (quiz) => {
        const { data } = await api.get(`/classroom/${id}/quiz`);
        navigate(`/quiz/${quiz.id}`, {
            state: {
                questions: data.questions,
                quizType: data.quiz_type,
                timeLimit: data.time_limit,
            },
        });
    };

    const difficultyBadge = (d) => {
        const cls = d === "easy" ? "badge-easy" : d === "medium" ? "badge-medium" : "badge-hard";
        return <span className={`badge ${cls}`}>{d}</span>;
    };

    if (error) return <div className="page"><div className="alert alert-error">{error}</div></div>;
    if (!classroom) return <div className="page"><p className="empty-state">Loading classroom...</p></div>;

    return (
        <div className="page">
            <button className="btn-ghost" onClick={() => navigate("/student")}>&larr; Back to Dashboard</button>

            <div className="page-header" style={{ marginTop: 12 }}>
                <div>
                    <h1>{classroom.name}</h1>
                    <p className="text-sm text-muted">Taught by {classroom.teacher}</p>
                </div>
            </div>

            <h2>Available Quests</h2>
            {classroom.quizzes.length === 0 ? (
                <div className="card">
                    <p className="empty-state">No quests available yet. Your teacher hasn't forged any quizzes for this classroom.</p>
                </div>
            ) : (
                classroom.quizzes.map((q) => (
                    <div key={q.id} className="card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                        <div>
                            <div className="card-header">Quest #{q.id}</div>
                            <div className="flex gap-2 items-center" style={{ marginTop: 6 }}>
                                {difficultyBadge(q.difficulty)}
                                <span className="text-sm text-muted">{q.quiz_type.replace("_", " ")}</span>
                                {q.time_limit && <span className="text-sm text-muted">· {Math.floor(q.time_limit / 60)} min</span>}
                            </div>
                        </div>
                        <button className="btn-gold" onClick={() => handleTakeQuiz(q)}>Begin Quest</button>
                    </div>
                ))
            )}
        </div>
    );
}
