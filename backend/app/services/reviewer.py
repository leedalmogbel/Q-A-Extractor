from app.services.nlp_service import NLPService

class ReviewerService:
    def __init__(self):
        self.nlp = NLPService()

    def generate(self, text: str) -> dict:
        return {
            "overview": self._generate_overview(text),
            "key_terminologies": self._generate_terminologies(text),
            "main_study_points": self._generate_study_points(text),
        }

    def _generate_overview(self, text: str) -> str:
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        overview_parts = []
        if paragraphs:
            overview_parts.append(paragraphs[0])
        for para in paragraphs[1:]:
            para_sents = self.nlp.get_sentences(para)
            if para_sents:
                overview_parts.append(para_sents[0])
        return " ".join(overview_parts)

    def _generate_terminologies(self, text: str) -> list[dict]:
        defs = self.nlp.find_definition_sentences(text)
        terms = [{"term": d["term"], "definition": d["definition"]} for d in defs]
        if len(terms) < 5:
            keywords = self.nlp.get_keywords(text, top_n=10)
            sentences = self.nlp.get_sentences(text)
            existing_terms = {t["term"].lower() for t in terms}
            for kw in keywords:
                if kw.lower() in existing_terms:
                    continue
                for sent in sentences:
                    if kw.lower() in sent.lower():
                        terms.append({"term": kw, "definition": sent})
                        existing_terms.add(kw.lower())
                        break
                if len(terms) >= 10:
                    break
        return terms

    def _generate_study_points(self, text: str) -> list[str]:
        sentences = self.nlp.get_sentences(text)
        keywords = self.nlp.get_keywords(text, top_n=10)
        entities = self.nlp.get_entities(text)
        entity_texts = {e["text"].lower() for e in entities}
        scored = []
        for sent in sentences:
            score = 0
            sent_lower = sent.lower()
            for kw in keywords:
                if kw in sent_lower:
                    score += 1
            for et in entity_texts:
                if et in sent_lower:
                    score += 1
            if score > 0:
                scored.append((sent, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return [s for s, _ in scored[:10]]
