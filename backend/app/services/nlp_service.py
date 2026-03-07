import re
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer

class NLPService:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")

    def get_sentences(self, text: str) -> list[str]:
        doc = self.nlp(text)
        return [sent.text.strip() for sent in doc.sents if sent.text.strip()]

    def get_entities(self, text: str) -> list[dict]:
        doc = self.nlp(text)
        seen = set()
        entities = []
        for ent in doc.ents:
            key = (ent.text, ent.label_)
            if key not in seen:
                seen.add(key)
                entities.append({"text": ent.text, "label": ent.label_})
        return entities

    def get_noun_chunks(self, text: str) -> list[str]:
        doc = self.nlp(text)
        seen = set()
        chunks = []
        for chunk in doc.noun_chunks:
            cleaned = chunk.text.strip()
            if len(cleaned) > 2 and cleaned.lower() not in seen:
                seen.add(cleaned.lower())
                chunks.append(cleaned)
        return chunks

    def get_keywords(self, text: str, top_n: int = 10) -> list[str]:
        sentences = self.get_sentences(text)
        if not sentences:
            return []
        vectorizer = TfidfVectorizer(stop_words="english", max_features=top_n)
        tfidf_matrix = vectorizer.fit_transform(sentences)
        feature_names = vectorizer.get_feature_names_out()
        scores = tfidf_matrix.sum(axis=0).A1
        ranked = sorted(zip(feature_names, scores), key=lambda x: x[1], reverse=True)
        return [word for word, score in ranked[:top_n]]

    def find_definition_sentences(self, text: str) -> list[dict]:
        sentences = self.get_sentences(text)
        patterns = [
            r"(.+?)\s+is defined as\s+(.+)",
            r"(.+?)\s+refers to\s+(.+)",
            r"(.+?)\s+is a\s+(.+)",
            r"(.+?)\s+is the\s+(.+)",
            r"(.+?)\s+means\s+(.+)",
        ]
        results = []
        for sent in sentences:
            for pattern in patterns:
                match = re.match(pattern, sent, re.IGNORECASE)
                if match:
                    results.append({
                        "sentence": sent,
                        "term": match.group(1).strip(),
                        "definition": match.group(2).strip(),
                    })
                    break
        return results
