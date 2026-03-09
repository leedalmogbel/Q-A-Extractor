import random
from app.services.nlp_service import NLPService


def _is_good_option(text: str) -> bool:
    """Check if text makes a reasonable MCQ option."""
    words = text.split()
    if len(words) < 3:
        return False
    if text.isupper():
        return False
    if text.rstrip().endswith(":"):
        return False
    return True


class QuizEngine:
    def __init__(self):
        self.nlp = NLPService()

    def generate(self, text: str, difficulty: str, quiz_type: str, count: int = None) -> list[dict]:
        if count is None:
            word_count = len(text.split())
            count = max(1, min(20, word_count // 200))
        if quiz_type == "multiple_choice":
            return self._generate_mcq(text, difficulty, count)
        else:
            return self._generate_fill_blank(text, difficulty, count)

    def _generate_mcq(self, text: str, difficulty: str, count: int) -> list[dict]:
        sentences = self.nlp.get_sentences(text)
        entities = self.nlp.get_entities(text)
        noun_chunks = self.nlp.get_noun_chunks(text)
        questions = []

        if difficulty == "easy":
            questions = self._mcq_easy(sentences, entities, noun_chunks)
        elif difficulty == "medium":
            questions = self._mcq_medium(sentences, entities, noun_chunks)
        else:
            questions = self._mcq_hard(sentences, entities, noun_chunks)

        random.shuffle(questions)
        return questions[:count]

    def _mcq_easy(self, sentences, entities, noun_chunks) -> list[dict]:
        questions = []
        entity_by_label = {}
        for e in entities:
            entity_by_label.setdefault(e["label"], []).append(e["text"])

        used_sentences = set()
        for sent in sentences:
            if sent in used_sentences:
                continue
            for entity in entities:
                if entity["text"] in sent and len(entity["text"]) > 2:
                    label = entity["label"]
                    prompt_word = self._label_to_question_word(label)
                    q_text = f"{prompt_word} {sent.replace(entity['text'], '_____')}?"
                    distractors = self._get_distractors(entity["text"], label, entity_by_label, noun_chunks)
                    if len(distractors) >= 3:
                        options = [entity["text"]] + distractors[:3]
                        random.shuffle(options)
                        questions.append({
                            "question_text": q_text,
                            "correct_answer": entity["text"],
                            "options": options,
                        })
                        used_sentences.add(sent)
                        break
        return questions

    def _mcq_medium(self, sentences, entities, noun_chunks) -> list[dict]:
        questions = []
        keywords = self.nlp.get_keywords("\n".join(sentences), top_n=10)
        # Filter noun chunks to only good options
        good_chunks = [c for c in noun_chunks if _is_good_option(c)]

        used_keywords = set()
        for sent in sentences:
            for kw in keywords:
                if kw in used_keywords:
                    continue
                if kw.lower() in sent.lower():
                    q_text = f"Which of the following best describes the concept related to '{kw}'?"
                    distractors = [c for c in good_chunks if kw.lower() not in c.lower()]
                    if len(distractors) >= 3:
                        distractors = random.sample(distractors, 3)
                        correct = sent[:100] + ("..." if len(sent) > 100 else "")
                        options = [correct] + distractors
                        random.shuffle(options)
                        questions.append({
                            "question_text": q_text,
                            "correct_answer": correct,
                            "options": options,
                        })
                        used_keywords.add(kw)
                        break
        return questions

    def _mcq_hard(self, sentences, entities, noun_chunks) -> list[dict]:
        questions = []
        keywords = self.nlp.get_keywords("\n".join(sentences), top_n=10)

        # Only use content-quality sentences as options
        good_sentences = [s for s in sentences if _is_good_option(s)]
        if len(good_sentences) < 4:
            return []

        used_keywords = set()
        for kw in keywords:
            if kw in used_keywords:
                continue
            related = [s for s in good_sentences if kw.lower() in s.lower()]
            unrelated = [s for s in good_sentences if kw.lower() not in s.lower()]
            if len(related) >= 1 and len(unrelated) >= 3:
                q_text = f"Based on the text, which statement about '{kw}' is most accurate?"
                correct_sent = related[0]
                correct = correct_sent[:100] + ("..." if len(correct_sent) > 100 else "")
                distractor_sents = random.sample(unrelated, 3)
                distractors = [s[:100] + ("..." if len(s) > 100 else "") for s in distractor_sents]
                options = [correct] + distractors
                random.shuffle(options)
                questions.append({
                    "question_text": q_text,
                    "correct_answer": correct,
                    "options": options,
                })
                used_keywords.add(kw)
        return questions

    def _generate_fill_blank(self, text: str, difficulty: str, count: int) -> list[dict]:
        sentences = self.nlp.get_sentences(text)
        entities = self.nlp.get_entities(text)
        keywords = self.nlp.get_keywords(text, top_n=15)
        defs = self.nlp.find_definition_sentences(text)
        questions = []

        if difficulty == "easy":
            for d in defs:
                q_text = d["sentence"].replace(d["term"], "_____")
                questions.append({
                    "question_text": q_text,
                    "correct_answer": d["term"],
                    "options": None,
                })
        elif difficulty == "medium":
            used = set()
            for sent in sentences:
                for kw in keywords:
                    if kw in used:
                        continue
                    if kw.lower() in sent.lower():
                        q_text = sent.replace(kw, "_____", 1)
                        if q_text != sent:
                            questions.append({
                                "question_text": q_text,
                                "correct_answer": kw,
                                "options": None,
                            })
                            used.add(kw)
                            break
        else:
            used_sents = set()
            for sent in sentences:
                if sent in used_sents:
                    continue
                for ent in entities:
                    if ent["text"] in sent and len(sent.split()) > 10:
                        q_text = sent.replace(ent["text"], "_____", 1)
                        questions.append({
                            "question_text": q_text,
                            "correct_answer": ent["text"],
                            "options": None,
                        })
                        used_sents.add(sent)
                        break

        random.shuffle(questions)
        return questions[:count]

    def _label_to_question_word(self, label: str) -> str:
        mapping = {
            "PERSON": "Who is mentioned in:",
            "GPE": "What place is referenced in:",
            "LOC": "What location is described in:",
            "DATE": "What date appears in:",
            "ORG": "What organization is mentioned in:",
            "EVENT": "What event is described in:",
        }
        return mapping.get(label, "What is referenced in:")

    def _get_distractors(self, correct: str, label: str, entity_by_label: dict, noun_chunks: list) -> list[str]:
        same_type = [e for e in entity_by_label.get(label, []) if e != correct]
        if len(same_type) >= 3:
            return random.sample(same_type, 3)
        good_chunks = [c for c in noun_chunks if c != correct and c not in same_type and _is_good_option(c)]
        combined = same_type + good_chunks
        if len(combined) >= 3:
            return random.sample(combined, 3)
        return combined
