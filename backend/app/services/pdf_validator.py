import logging
from app.services.nlp_service import NLPService

logger = logging.getLogger(__name__)

MIN_WORD_COUNT = 50
MIN_SENTENCE_COUNT = 3
MIN_SENTENCE_WORDS = 5
MAX_SYMBOL_RATIO = 0.15
MIN_ENTITIES = 2
MIN_KEYWORDS = 3


class PDFValidator:
    def __init__(self):
        self.nlp = NLPService()

    def validate(self, text: str, filename: str = "") -> dict:
        logs = []
        is_valid = True

        # 1. Empty / too short — likely scanned or image-based PDF
        word_count = len(text.split())
        logs.append(f"Word count: {word_count}")
        if word_count < MIN_WORD_COUNT:
            logs.append(
                f"REJECTED — fewer than {MIN_WORD_COUNT} words. "
                "PDF may be scanned/image-based or contain no selectable text."
            )
            logger.warning("[%s] PDF rejected: insufficient text (%d words)", filename, word_count)
            return {"valid": False, "logs": logs}
        logs.append(f"PASSED — word count ({word_count}) meets minimum threshold")

        # 2. Sentence quality — need actual sentences, not fragments or bare bullets
        sentences = self.nlp.get_sentences(text)
        long_sentences = [s for s in sentences if len(s.split()) >= MIN_SENTENCE_WORDS]
        logs.append(f"Total sentences detected: {len(sentences)}")
        logs.append(f"Sentences with {MIN_SENTENCE_WORDS}+ words: {len(long_sentences)}")
        if len(long_sentences) < MIN_SENTENCE_COUNT:
            logs.append(
                f"REJECTED — fewer than {MIN_SENTENCE_COUNT} complete sentences. "
                "Content may be bullet points, fragments, or a list without explanations."
            )
            logger.warning("[%s] PDF rejected: too few sentences (%d)", filename, len(long_sentences))
            return {"valid": False, "logs": logs}
        logs.append(f"PASSED — sentence count ({len(long_sentences)}) meets minimum threshold")

        # 3. Code / formula density — high symbol-to-alpha ratio
        symbol_chars = sum(1 for c in text if c in '{}[]();=<>|&^~')
        alpha_chars = sum(1 for c in text if c.isalpha())
        ratio = symbol_chars / alpha_chars if alpha_chars > 0 else 1.0
        logs.append(f"Symbol-to-alpha ratio: {ratio:.3f} (threshold: {MAX_SYMBOL_RATIO})")
        if ratio > MAX_SYMBOL_RATIO:
            logs.append(
                "REJECTED — content appears to be mostly code, formulas, or symbols. "
                "The algorithm cannot distinguish terms from definitions in this type of content."
            )
            logger.warning("[%s] PDF rejected: high symbol ratio (%.3f)", filename, ratio)
            return {"valid": False, "logs": logs}
        logs.append("PASSED — symbol density is within acceptable range")

        # 4. Quiz-generation potential — enough entities and keywords for Q&A pairs
        entities = self.nlp.get_entities(text)
        keywords = self.nlp.get_keywords(text, top_n=10)
        logs.append(f"Named entities found: {len(entities)}")
        logs.append(f"Keywords extracted: {len(keywords)}")
        if len(entities) < MIN_ENTITIES and len(keywords) < MIN_KEYWORDS:
            logs.append(
                f"REJECTED — fewer than {MIN_ENTITIES} named entities and {MIN_KEYWORDS} keywords. "
                "Not enough identifiable terms to form question-answer pairs."
            )
            logger.warning("[%s] PDF rejected: insufficient entities/keywords", filename)
            return {"valid": False, "logs": logs}
        logs.append("PASSED — enough entities/keywords for quiz generation")

        # 5. Definition sentence check — can we find definition patterns?
        defs = self.nlp.find_definition_sentences(text)
        logs.append(f"Definition-style sentences found: {len(defs)}")
        if defs:
            logs.append(f"Example: \"{defs[0]['term']}\" → \"{defs[0]['definition'][:80]}...\"")
        else:
            logs.append(
                "WARNING — no definition patterns detected (e.g. 'X is a...', 'X refers to...'). "
                "Fill-in-the-blank easy mode may produce fewer questions."
            )

        logs.append("ACCEPTED — PDF content is suitable for reviewer and quiz generation")
        logger.info("[%s] PDF accepted: %d words, %d sentences, %d entities", filename, word_count, len(long_sentences), len(entities))

        return {
            "valid": True,
            "logs": logs,
            "stats": {
                "word_count": word_count,
                "sentence_count": len(long_sentences),
                "entity_count": len(entities),
                "keyword_count": len(keywords),
                "definition_count": len(defs),
                "symbol_ratio": round(ratio, 3),
            },
        }
