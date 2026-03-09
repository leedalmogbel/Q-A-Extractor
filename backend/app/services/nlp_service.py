import re
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer

# Patterns that indicate structural/non-content text from PDFs
_JUNK_PATTERNS = [
    r"^page\s*\d+",                        # Page 1, page 2
    r"^\d+\s*$",                            # Standalone page numbers
    r"^(module|week|unit|chapter)\s+\d+",   # Module 1, Week 7
    r"^(i+|iv|v|vi+|ix|x)\s+",             # Roman numeral prefixes
    r"learning\s+outcomes?\s*:?$",          # "Learning Outcomes:"
    r"^(prepared|submitted|compiled)\s+by", # "Prepared by Prof X"
    r"^\w+\.\s*\w+\.\s*\w+\s+(learning|module|chapter)",  # "A. M. Aquino Learning..."
    r"^(references?|bibliography|table of contents)\s*:?\s*$",
    r"^(figure|table|fig\.?)\s+\d+",       # Figure 1, Table 2
    r"students?\s+shall\s+be\s+able\s+to",  # Outcome boilerplate
]
_JUNK_RE = [re.compile(p, re.IGNORECASE) for p in _JUNK_PATTERNS]


def _clean_text(text: str) -> str:
    """Remove common PDF artifacts before NLP processing."""
    # Collapse multiple whitespace/newlines
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Remove standalone lines that are just numbers or very short caps headers
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        stripped = line.strip()
        # Skip empty lines
        if not stripped:
            cleaned.append("")
            continue
        # Skip pure numbers (page numbers)
        if re.match(r"^\d+$", stripped):
            continue
        # Skip lines that are ALL CAPS and under 60 chars (section headers)
        if stripped.isupper() and len(stripped) < 60:
            continue
        # Skip lines matching junk patterns
        if any(p.search(stripped) for p in _JUNK_RE):
            continue
        cleaned.append(line)
    return "\n".join(cleaned)


def _is_content_sentence(sent: str) -> bool:
    """Filter out non-content sentences that would make bad quiz material."""
    words = sent.split()
    # Too short to be meaningful
    if len(words) < 6:
        return False
    # Too long (likely a run-on from bad PDF parsing)
    if len(words) > 80:
        return False
    # Mostly uppercase = header/title, not content
    alpha_chars = [c for c in sent if c.isalpha()]
    if alpha_chars and sum(1 for c in alpha_chars if c.isupper()) / len(alpha_chars) > 0.6:
        return False
    # Contains a verb indicator (basic SVO check) — must have at least one lowercase word
    has_lowercase_word = any(w[0].islower() for w in words if w and w[0].isalpha())
    if not has_lowercase_word:
        return False
    # Ends with structural markers
    if sent.rstrip().endswith(":"):
        return False
    # Numbered list prefix without body ("1. Java, 2. PHP")
    if re.match(r"^\d+[\.\)]\s*\w+[\s,]*$", sent):
        return False
    return True


class NLPService:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")

    def clean_pdf_text(self, text: str) -> str:
        """Public method to clean PDF text before any processing."""
        return _clean_text(text)

    def get_sentences(self, text: str) -> list[str]:
        cleaned = _clean_text(text)
        doc = self.nlp(cleaned)
        sentences = []
        for sent in doc.sents:
            s = sent.text.strip()
            # Normalize whitespace within sentence
            s = re.sub(r"\s+", " ", s)
            if s and _is_content_sentence(s):
                sentences.append(s)
        return sentences

    def get_entities(self, text: str) -> list[dict]:
        cleaned = _clean_text(text)
        doc = self.nlp(cleaned)
        seen = set()
        entities = []
        for ent in doc.ents:
            t = ent.text.strip()
            # Skip short, numeric-only, or all-caps structural entities
            if len(t) < 3:
                continue
            if re.match(r"^[\d\s\.\-/]+$", t):
                continue
            if t.isupper() and len(t.split()) <= 2:
                continue
            key = (t, ent.label_)
            if key not in seen:
                seen.add(key)
                entities.append({"text": t, "label": ent.label_})
        return entities

    def get_noun_chunks(self, text: str) -> list[str]:
        cleaned = _clean_text(text)
        doc = self.nlp(cleaned)
        seen = set()
        chunks = []
        for chunk in doc.noun_chunks:
            c = chunk.text.strip()
            c = re.sub(r"\s+", " ", c)
            # Skip short, all-caps, or structural chunks
            if len(c) < 3:
                continue
            if c.isupper():
                continue
            if c.lower() not in seen:
                seen.add(c.lower())
                chunks.append(c)
        return chunks

    def get_keywords(self, text: str, top_n: int = 10) -> list[str]:
        sentences = self.get_sentences(text)
        if not sentences:
            return []
        vectorizer = TfidfVectorizer(
            stop_words="english",
            max_features=top_n * 2,  # get more candidates to filter
            token_pattern=r"(?u)\b[a-zA-Z]{3,}\b",  # only alpha tokens, 3+ chars
        )
        tfidf_matrix = vectorizer.fit_transform(sentences)
        feature_names = vectorizer.get_feature_names_out()
        scores = tfidf_matrix.sum(axis=0).A1
        ranked = sorted(zip(feature_names, scores), key=lambda x: x[1], reverse=True)
        # Filter out structural/non-content keywords
        junk_keywords = {
            "page", "module", "week", "chapter", "unit", "student", "students",
            "learning", "outcomes", "able", "shall", "prepared", "submitted",
            "references", "figure", "table", "dr", "prof", "mrs", "mr",
        }
        results = []
        for word, score in ranked:
            if word.lower() not in junk_keywords:
                results.append(word)
            if len(results) >= top_n:
                break
        return results

    def find_definition_sentences(self, text: str) -> list[dict]:
        sentences = self.get_sentences(text)
        patterns = [
            r"(.+?)\s+is defined as\s+(.+)",
            r"(.+?)\s+refers to\s+(.+)",
            r"(.+?)\s+is a\s+(.+)",
            r"(.+?)\s+is the\s+(.+)",
            r"(.+?)\s+means\s+(.+)",
            r"(.+?)\s+describes?\s+(.+)",
            r"(.+?)\s+involves?\s+(.+)",
            r"(.+?)\s+(?:is|are)\s+(?:used|known|considered)\s+(.+)",
        ]
        results = []
        for sent in sentences:
            for pattern in patterns:
                match = re.match(pattern, sent, re.IGNORECASE)
                if match:
                    term = match.group(1).strip()
                    definition = match.group(2).strip()
                    # Skip if term is too long (probably not a real term)
                    if len(term.split()) > 5:
                        continue
                    # Skip if definition is too short
                    if len(definition.split()) < 3:
                        continue
                    results.append({
                        "sentence": sent,
                        "term": term,
                        "definition": definition,
                    })
                    break
        return results
