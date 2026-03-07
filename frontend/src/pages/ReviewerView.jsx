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

    if (!reviewer) return <p style={{ textAlign: "center", marginTop: 40 }}>Loading reviewer...</p>;

    return (
        <div style={{ maxWidth: 700, margin: "40px auto", padding: 24 }}>
            <h1>Study Reviewer</h1>

            <section style={{ marginBottom: 24 }}>
                <h2>Overview</h2>
                <p>{reviewer.overview}</p>
            </section>

            <section style={{ marginBottom: 24 }}>
                <h2>Key Terminologies</h2>
                <dl>
                    {reviewer.key_terminologies.map((t, i) => (
                        <div key={i} style={{ marginBottom: 12 }}>
                            <dt style={{ fontWeight: "bold" }}>{t.term}</dt>
                            <dd style={{ marginLeft: 16 }}>{t.definition}</dd>
                        </div>
                    ))}
                </dl>
            </section>

            <section style={{ marginBottom: 24 }}>
                <h2>Main Study Points</h2>
                <ul>
                    {reviewer.main_study_points.map((point, i) => (
                        <li key={i} style={{ marginBottom: 8 }}>{point}</li>
                    ))}
                </ul>
            </section>

            <button onClick={() => navigate(`/student/quiz-settings/${id}`)} style={{ padding: "12px 24px", fontSize: 16, cursor: "pointer" }}>
                Proceed to Quiz
            </button>
        </div>
    );
}
