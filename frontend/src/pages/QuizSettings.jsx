import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../services/api";

export default function QuizSettings() {
    const { id } = useParams();
    const navigate = useNavigate();
    const [difficulty, setDifficulty] = useState("easy");
    const [quizType, setQuizType] = useState("multiple_choice");

    const handleStart = async () => {
        const { data } = await api.post("/student/generate-quiz", {
            pdf_id: parseInt(id),
            difficulty,
            quiz_type: quizType,
        });
        navigate(`/quiz/${data.quiz_id}`, { state: { questions: data.questions, quizType } });
    };

    return (
        <div className="page-narrow">
            <div className="card" style={{ padding: 32 }}>
                <h1 style={{ textAlign: "center", marginBottom: 8 }}>Configure Your Quest</h1>
                <p className="text-sm text-muted text-center mb-6">Choose your challenge level before entering the arena</p>

                <div className="form-group">
                    <label>Difficulty</label>
                    <div className="difficulty-group">
                        {["easy", "medium", "hard"].map((d) => (
                            <button
                                key={d}
                                type="button"
                                className={`difficulty-btn ${difficulty === d ? "active" : ""}`}
                                onClick={() => setDifficulty(d)}
                            >
                                {d}
                            </button>
                        ))}
                    </div>
                </div>

                <div className="form-group">
                    <label>Quiz Type</label>
                    <select value={quizType} onChange={(e) => setQuizType(e.target.value)}>
                        <option value="multiple_choice">Multiple Choice</option>
                        <option value="fill_in_blank">Fill in the Blanks</option>
                    </select>
                </div>

                <button className="btn-gold btn-lg btn-full mt-6" onClick={handleStart}>Begin Quest</button>
            </div>
        </div>
    );
}
