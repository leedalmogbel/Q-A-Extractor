import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { ToastProvider } from "./components/Toast";
import Login from "./pages/Login";
import Register from "./pages/Register";
import StudentDashboard from "./pages/StudentDashboard";
import TeacherDashboard from "./pages/TeacherDashboard";
import ReviewerView from "./pages/ReviewerView";
import QuizSettings from "./pages/QuizSettings";
import TakeQuiz from "./pages/TakeQuiz";
import QuizResults from "./pages/QuizResults";
import ClassroomView from "./pages/ClassroomView";
import StudentClassroom from "./pages/StudentClassroom";

function App() {
    return (
        <BrowserRouter>
        <ToastProvider>
            <Routes>
                <Route path="/login" element={<Login />} />
                <Route path="/register" element={<Register />} />
                <Route path="/student" element={<StudentDashboard />} />
                <Route path="/teacher" element={<TeacherDashboard />} />
                <Route path="/student/reviewer/:id" element={<ReviewerView />} />
                <Route path="/student/quiz-settings/:id" element={<QuizSettings />} />
                <Route path="/student/classroom/:id" element={<StudentClassroom />} />
                <Route path="/quiz/:id" element={<TakeQuiz />} />
                <Route path="/quiz/:id/results" element={<QuizResults />} />
                <Route path="/teacher/classroom/:id" element={<ClassroomView />} />
                <Route path="/" element={<Navigate to="/login" />} />
            </Routes>
        </ToastProvider>
        </BrowserRouter>
    );
}

export default App;
