from app.services.reviewer import ReviewerService

SAMPLE_TEXT = """
The French Revolution was a period of radical political and societal change in France that began with the Estates General of 1789 and ended with the formation of the French Consulate in November 1799.

The causes of the Revolution are complex. Financial crisis gripped the nation. The monarchy faced bankruptcy due to costly wars and extravagant spending. Social inequality was rampant between the three estates.

The Revolution is defined as the overthrow of the Bourbon monarchy and the establishment of a republic based on democratic principles. Liberty refers to the freedom of individuals from oppressive restrictions imposed by authority.

Key events include the Storming of the Bastille on 14 July 1789. The Declaration of the Rights of Man and of the Citizen was adopted. The Reign of Terror saw mass executions. Napoleon Bonaparte eventually seized power in a coup.

The Revolution had lasting impact on modern political thought. It inspired democratic movements worldwide. The concepts of citizenship and inalienable rights were established.
"""

def test_generate_overview():
    svc = ReviewerService()
    result = svc.generate(SAMPLE_TEXT)
    assert "overview" in result
    assert len(result["overview"]) > 50

def test_generate_key_terminologies():
    svc = ReviewerService()
    result = svc.generate(SAMPLE_TEXT)
    assert "key_terminologies" in result
    assert len(result["key_terminologies"]) >= 1
    assert "term" in result["key_terminologies"][0]

def test_generate_main_study_points():
    svc = ReviewerService()
    result = svc.generate(SAMPLE_TEXT)
    assert "main_study_points" in result
    assert len(result["main_study_points"]) >= 1
