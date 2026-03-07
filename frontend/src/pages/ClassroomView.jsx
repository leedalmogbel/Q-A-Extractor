import { useState, useEffect } from "react";
import { useParams } from "react-router-dom";
import api from "../services/api";

export default function ClassroomView() {
    const { id } = useParams();
    const [classroom, setClassroom] = useState(null);
    const [file, setFile] = useState(null);
    const [pdfId, setPdfId] = useState(null);
    const [difficulty, setDifficulty] = useState("easy");
    const [quizType, setQuizType] = useState("multiple_choice");
    const [timeLimit, setTimeLimit] = useState("");
    const [timerEnabled, setTimerEnabled] = useState(false);
    const [quizMessage, setQuizMessage] = useState("");
    const [results, setResults] = useState(null);

    useEffect(() => {
        api.get(`/teacher/classroom/${id}`).then((r) => setClassroom(r.data));
    }, [id]);

    const handleUpload = async (e) => {
        e.preventDefault();
        if (!file) return;
        const formData = new FormData();
        formData.append("file", file);
        const { data } = await api.post(`/teacher/upload-pdf?classroom_id=${id}`, formData);
        setPdfId(data.pdf_id);
    };

    const handleCreateQuiz = async (e) => {
        e.preventDefault();
        if (!pdfId) return;
        const { data } = await api.post("/teacher/create-quiz", {
            classroom_id: parseInt(id),
            pdf_id: pdfId,
            difficulty,
            quiz_type: quizType,
            time_limit: timerEnabled && timeLimit ? parseInt(timeLimit) * 60 : null,
        });
        setQuizMessage(`Quiz created! ${data.question_count} questions generated. Quiz ID: ${data.quiz_id}`);
    };

    const viewResults = async (quizId) => {
        const { data } = await api.get(`/teacher/quiz/${quizId}/results`);
        setResults(data);
    };

    if (!classroom) return <p style={{ textAlign: "center", marginTop: 40 }}>Loading...</p>;

    return (
        <div style={{ maxWidth: 700, margin: "40px auto", padding: 24 }}>
            <h1>{classroom.name}</h1>
            <p>Access Code: <strong>{classroom.access_code}</strong></p>

            <section style={{ marginBottom: 32, padding: 16, border: "1px solid #ccc", borderRadius: 8 }}>
                <h2>Students ({classroom.students.length})</h2>
                {classroom.students.length === 0 ? (
                    <p>No students have joined yet.</p>
                ) : (
                    <ul>
                        {classroom.students.map((s) => (
                            <li key={s.id}>{s.username} ({s.email})</li>
                        ))}
                    </ul>
                )}
            </section>

            <section style={{ marginBottom: 32, padding: 16, border: "1px solid #ccc", borderRadius: 8 }}>
                <h2>Upload PDF for Class</h2>
                <form onSubmit={handleUpload}>
                    <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files[0])} style={{ marginBottom: 8 }} />
                    <button type="submit" disabled={!file}>Upload</button>
                </form>
                {pdfId && <p style={{ color: "green", marginTop: 8 }}>PDF uploaded! (ID: {pdfId})</p>}
            </section>

            {pdfId && (
                <section style={{ marginBottom: 32, padding: 16, border: "1px solid #ccc", borderRadius: 8 }}>
                    <h2>Create Quiz</h2>
                    <form onSubmit={handleCreateQuiz}>
                        <div style={{ marginBottom: 12 }}>
                            <label style={{ display: "block", marginBottom: 4, fontWeight: "bold" }}>Difficulty</label>
                            <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} style={{ width: "100%", padding: 8 }}>
                                <option value="easy">Easy</option>
                                <option value="medium">Medium</option>
                                <option value="hard">Hard</option>
                            </select>
                        </div>
                        <div style={{ marginBottom: 12 }}>
                            <label style={{ display: "block", marginBottom: 4, fontWeight: "bold" }}>Quiz Type</label>
                            <select value={quizType} onChange={(e) => setQuizType(e.target.value)} style={{ width: "100%", padding: 8 }}>
                                <option value="multiple_choice">Multiple Choice</option>
                                <option value="fill_in_blank">Fill in the Blanks</option>
                            </select>
                        </div>
                        <div style={{ marginBottom: 12 }}>
                            <label style={{ display: "flex", alignItems: "center", gap: 8 }}>
                                <input type="checkbox" checked={timerEnabled} onChange={(e) => setTimerEnabled(e.target.checked)} />
                                <strong>Enable Timer</strong>
                            </label>
                            {timerEnabled && (
                                <input type="number" placeholder="Minutes" value={timeLimit} onChange={(e) => setTimeLimit(e.target.value)} min="1" style={{ marginTop: 8, padding: 8, width: "100%" }} />
                            )}
                        </div>
                        <button type="submit" style={{ padding: "10px 20px" }}>Create Quiz</button>
                    </form>
                    {quizMessage && <p style={{ color: "green", marginTop: 8 }}>{quizMessage}</p>}
                </section>
            )}
        </div>
    );
}
