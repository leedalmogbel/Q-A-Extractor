from app.services.nlp_service import NLPService

SAMPLE_TEXT = """
The French Revolution was a period of radical political and societal change in France.
It began with the Estates General of 1789 and ended with the formation of the French Consulate in November 1799.
The Revolution is defined as the overthrow of the monarchy and the establishment of a republic.
Napoleon Bonaparte rose to prominence during the later stages of the Revolution.
The Declaration of the Rights of Man and of the Citizen was adopted on 26 August 1789.
Democracy refers to a system of government where citizens exercise power by voting.
The Bastille was a fortress in Paris known as the Bastille Saint-Antoine.
"""

def test_get_sentences():
    nlp = NLPService()
    sentences = nlp.get_sentences(SAMPLE_TEXT)
    assert len(sentences) >= 5

def test_get_entities():
    nlp = NLPService()
    entities = nlp.get_entities(SAMPLE_TEXT)
    assert len(entities) > 0

def test_get_keywords():
    nlp = NLPService()
    keywords = nlp.get_keywords(SAMPLE_TEXT, top_n=5)
    assert len(keywords) == 5
    assert all(isinstance(k, str) for k in keywords)

def test_get_noun_chunks():
    nlp = NLPService()
    chunks = nlp.get_noun_chunks(SAMPLE_TEXT)
    assert len(chunks) > 0

def test_find_definition_sentences():
    nlp = NLPService()
    defs = nlp.find_definition_sentences(SAMPLE_TEXT)
    assert len(defs) >= 1
