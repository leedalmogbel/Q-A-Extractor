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
        <div style={{ maxWidth: 400, margin: "80px auto", padding: 24 }}>
            <h1>Quiz Settings</h1>

            <div style={{ marginBottom: 16 }}>
                <label style={{ display: "block", marginBottom: 4, fontWeight: "bold" }}>Difficulty</label>
                <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} style={{ width: "100%", padding: 8 }}>
                    <option value="easy">Easy</option>
                    <option value="medium">Medium</option>
                    <option value="hard">Hard</option>
                </select>
            </div>

            <div style={{ marginBottom: 24 }}>
                <label style={{ display: "block", marginBottom: 4, fontWeight: "bold" }}>Quiz Type</label>
                <select value={quizType} onChange={(e) => setQuizType(e.target.value)} style={{ width: "100%", padding: 8 }}>
                    <option value="multiple_choice">Multiple Choice</option>
                    <option value="fill_in_blank">Fill in the Blanks</option>
                </select>
            </div>

            <button onClick={handleStart} style={{ width: "100%", padding: 12, fontSize: 16 }}>Start Quiz</button>
        </div>
    );
}
