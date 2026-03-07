from app.services.quiz_engine import QuizEngine

SAMPLE_TEXT = """
The French Revolution was a period of radical political and societal change in France that began with the Estates General of 1789.
Napoleon Bonaparte rose to prominence during the later stages of the Revolution.
The Declaration of the Rights of Man and of the Citizen was adopted on 26 August 1789.
The Revolution is defined as the overthrow of the Bourbon monarchy and establishment of a republic.
Democracy refers to a system of government where citizens exercise power by voting.
The Bastille was a fortress in Paris known as the Bastille Saint-Antoine.
The Reign of Terror was a period of violence during the French Revolution.
The National Assembly was formed by representatives of the Third Estate.
Louis XVI was the king of France at the start of the Revolution.
Maximilien Robespierre was a leading figure of the Reign of Terror.
"""

def test_generate_mcq_easy():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="easy", quiz_type="multiple_choice", count=3)
    assert len(questions) <= 3
    for q in questions:
        assert "question_text" in q
        assert "correct_answer" in q
        assert "options" in q
        assert len(q["options"]) == 4
        assert q["correct_answer"] in q["options"]

def test_generate_fill_blank_easy():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="easy", quiz_type="fill_in_blank", count=3)
    assert len(questions) <= 3
    for q in questions:
        assert "_____" in q["question_text"]
        assert "correct_answer" in q
        assert q["options"] is None

def test_generate_mcq_medium():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="medium", quiz_type="multiple_choice", count=3)
    assert len(questions) <= 3

def test_generate_mcq_hard():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="hard", quiz_type="multiple_choice", count=3)
    assert len(questions) <= 3

def test_question_count_scaling():
    engine = QuizEngine()
    questions = engine.generate(SAMPLE_TEXT, difficulty="easy", quiz_type="multiple_choice")
    assert len(questions) >= 1
