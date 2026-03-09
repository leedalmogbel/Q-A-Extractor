import { useState, useEffect } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../services/api";
import { useToast } from "../components/Toast";

export default function ClassroomView() {
    const { id } = useParams();
    const navigate = useNavigate();
    const toast = useToast();
    const [classroom, setClassroom] = useState(null);
    const [file, setFile] = useState(null);
    const [pdfId, setPdfId] = useState(null);
    const [validationLogs, setValidationLogs] = useState(null);
    const [difficulty, setDifficulty] = useState("easy");
    const [quizType, setQuizType] = useState("multiple_choice");
    const [timeLimit, setTimeLimit] = useState("");
    const [timerEnabled, setTimerEnabled] = useState(false);
    const [uploading, setUploading] = useState(false);
    const [forging, setForging] = useState(false);
    const [quizzes, setQuizzes] = useState([]);
    const [logsOpen, setLogsOpen] = useState(false);

    useEffect(() => {
        api.get(`/teacher/classroom/${id}`).then((r) => setClassroom(r.data));
    }, [id]);

    const handleUpload = async (e) => {
        e.preventDefault();
        if (!file || uploading) return;
        setUploading(true);
        setValidationLogs(null);
        setLogsOpen(false);
        try {
            const formData = new FormData();
            formData.append("file", file);
            const { data } = await api.post(`/teacher/upload-pdf?classroom_id=${id}`, formData);
            setPdfId(data.pdf_id);
            setValidationLogs(data.validation_logs);
            toast.success("PDF uploaded and validated successfully");
        } catch (err) {
            const detail = err.response?.data?.detail;
            if (detail?.validation_logs) {
                setValidationLogs(detail.validation_logs);
                setLogsOpen(true);
                toast.error(detail.message || "PDF rejected");
            } else {
                toast.error(typeof detail === "string" ? detail : "Failed to upload PDF");
            }
        } finally {
            setUploading(false);
        }
    };

    const handleCreateQuiz = async (e) => {
        e.preventDefault();
        if (!pdfId || forging) return;
        setForging(true);
        try {
            const { data } = await api.post("/teacher/create-quiz", {
                classroom_id: parseInt(id),
                pdf_id: pdfId,
                difficulty,
                quiz_type: quizType,
                time_limit: timerEnabled && timeLimit ? parseInt(timeLimit) * 60 : null,
            });
            if (data.question_count === 0) {
                toast.warning("No questions generated. Try a different difficulty or quiz type.");
            } else {
                toast.success(`Quiz forged! ${data.question_count} questions generated.`);
                setQuizzes((prev) => [
                    {
                        id: data.quiz_id,
                        difficulty,
                        quiz_type: quizType,
                        question_count: data.question_count,
                        time_limit: timerEnabled && timeLimit ? parseInt(timeLimit) * 60 : null,
                    },
                    ...prev,
                ]);
            }
        } catch (err) {
            const detail = err.response?.data?.detail;
            toast.error(typeof detail === "string" ? detail : "Failed to create quiz");
        } finally {
            setForging(false);
        }
    };

    if (!classroom) return <div className="page"><p className="empty-state">Loading...</p></div>;

    return (
        <div className="page">
            <button className="btn-ghost" onClick={() => navigate("/teacher")}>&larr; Back to Dashboard</button>

            <div className="page-header" style={{ marginTop: 12 }}>
                <div>
                    <h1>{classroom.name}</h1>
                    <p className="text-sm">Access Code: <strong className="text-gold">{classroom.access_code}</strong></p>
                </div>
            </div>

            <div className="card">
                <h2>Students ({classroom.students.length})</h2>
                {classroom.students.length === 0 ? (
                    <p className="empty-state">No students have joined yet. Share your access code to invite them.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Name</th>
                                <th>Email</th>
                            </tr>
                        </thead>
                        <tbody>
                            {classroom.students.map((s) => (
                                <tr key={s.id}>
                                    <td><strong>{s.username}</strong></td>
                                    <td className="text-muted">{s.email}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

            <div className="card">
                <h2>Upload Source Material</h2>
                <p className="text-sm text-muted mb-4">Upload a PDF to use as the basis for quiz questions</p>
                <form onSubmit={handleUpload}>
                    <div className="form-group">
                        <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files[0])} />
                    </div>
                    <button type="submit" className="btn-primary" disabled={!file || uploading}>
                        {uploading && <span className="btn-spinner" />}
                        {uploading ? "Analyzing PDF..." : "Upload PDF"}
                    </button>
                </form>
                {pdfId && <div className="alert alert-success mt-4">PDF validated and ready for quiz generation</div>}

                {validationLogs && (
                    <div className="mt-4">
                        <button
                            type="button"
                            className="btn-ghost text-sm"
                            onClick={() => setLogsOpen(!logsOpen)}
                        >
                            {pdfId ? "View analysis details" : "View rejection details"} {logsOpen ? "▴" : "▾"}
                        </button>
                        {logsOpen && (
                            <div className="log-entries mt-4">
                                {validationLogs.map((log, i) => (
                                    <div
                                        key={i}
                                        className={`log-entry ${
                                            log.includes("PASSED") || log.includes("ACCEPTED")
                                                ? "log-pass"
                                                : log.includes("REJECTED")
                                                ? "log-fail"
                                                : log.includes("WARNING")
                                                ? "log-warn"
                                                : "log-info"
                                        }`}
                                    >
                                        {log}
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                )}
            </div>

            {pdfId && (
                <div className="card">
                    <h2>Forge a Quiz</h2>
                    <p className="text-sm text-muted mb-4">Configure and generate a quiz from the uploaded material</p>
                    <form onSubmit={handleCreateQuiz}>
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

                        <div className="form-group">
                            <label style={{ display: "flex", alignItems: "center", gap: 8, textTransform: "none", fontSize: "0.9rem" }}>
                                <input type="checkbox" checked={timerEnabled} onChange={(e) => setTimerEnabled(e.target.checked)} />
                                Enable Timer
                            </label>
                            {timerEnabled && (
                                <input type="number" placeholder="Duration in minutes" value={timeLimit} onChange={(e) => setTimeLimit(e.target.value)} min="1" style={{ marginTop: 8 }} />
                            )}
                        </div>

                        <button type="submit" className="btn-gold btn-lg" disabled={forging}>
                            {forging && <span className="btn-spinner" />}
                            {forging ? "Forging..." : "Forge Quiz"}
                        </button>
                    </form>
                </div>
            )}

            {quizzes.length > 0 && (
                <div className="card">
                    <h2>Forged Quizzes</h2>
                    <p className="text-sm text-muted mb-4">Quizzes ready for students in this classroom</p>
                    {quizzes.map((q) => (
                        <div
                            key={q.id}
                            className="card card-clickable"
                            style={{ marginBottom: 12 }}
                            onClick={() => navigate(`/teacher/quiz/${q.id}/results`)}
                        >
                            <div className="flex justify-between items-center">
                                <div>
                                    <div className="card-header" style={{ fontSize: "1rem" }}>
                                        Quiz #{q.id}
                                    </div>
                                    <p className="card-subtitle">
                                        <span className={`badge badge-${q.difficulty}`}>{q.difficulty}</span>
                                        {" "}{q.quiz_type === "multiple_choice" ? "Multiple Choice" : "Fill in the Blanks"}
                                        {" · "}{q.question_count} questions
                                        {q.time_limit && ` · ${Math.round(q.time_limit / 60)} min`}
                                    </p>
                                </div>
                                <span className="text-muted">View Results &rarr;</span>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
