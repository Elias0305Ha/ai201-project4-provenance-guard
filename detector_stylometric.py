import re
import statistics


def _split_sentences(text):
    parts = re.split(r"[.!?]+", text)
    return [p.strip() for p in parts if p.strip()]


def _words(text):
    return re.findall(r"\b\w+\b", text.lower())


def detect_stylometric(text):
    """Estimate AI-likeness from structural features.
    Returns {"ai_prob": float 0-1, "metrics": {...}}."""
    sentences = _split_sentences(text)
    words = _words(text)

    # Guard: too little text to judge reliably -> return pure uncertainty
    if len(words) < 15 or len(sentences) < 2:
        return {
            "ai_prob": 0.5,
            "metrics": {"note": "too short for reliable stylometry"},
        }

    # 1. Sentence-length variance (burstiness). Low variance -> more AI-like.
    sent_lengths = [len(_words(s)) for s in sentences]
    length_stdev = statistics.pstdev(sent_lengths)

    # 2. Type-token ratio (vocabulary diversity). Very high uniformity reads AI-ish.
    ttr = len(set(words)) / len(words)

    # 3. Punctuation density (variety of punctuation per char).
    punct_count = len(re.findall(r"[,;:\-—()\"']", text))
    punct_density = punct_count / max(len(text), 1)

    # --- Convert each metric to an "AI-likeness" sub-score in 0-1 ---
    # Lower sentence-length variation -> more AI-like.
    # stdev ~0 = very uniform (AI); stdev >=8 = very bursty (human).
    burstiness_ai = max(0.0, min(1.0, 1.0 - (length_stdev / 8.0)))

    # Mid-range TTR is typical human; extreme uniformity isn't captured well,
    # so we treat very low diversity (repetitive) as slightly AI-leaning.
    # TTR ~0.4 human-ish; lower -> a bit more AI-leaning.
    ttr_ai = max(0.0, min(1.0, (0.55 - ttr) / 0.35))

    # Sparse punctuation variety -> more AI-like (AI prose is often plainer).
    punct_ai = max(0.0, min(1.0, 1.0 - (punct_density / 0.04)))

    # Weighted blend; burstiness is the strongest stylometric signal.
    ai_prob = 0.5 * burstiness_ai + 0.25 * ttr_ai + 0.25 * punct_ai
    ai_prob = max(0.0, min(1.0, ai_prob))

    return {
        "ai_prob": round(ai_prob, 3),
        "metrics": {
            "sentence_length_stdev": round(length_stdev, 2),
            "type_token_ratio": round(ttr, 3),
            "punctuation_density": round(punct_density, 4),
        },
    }


if __name__ == "__main__":
    ai_sample = ("Artificial intelligence represents a transformative paradigm shift. "
                 "It is important to note that stakeholders must collaborate. "
                 "Furthermore, responsible deployment is essential across sectors. "
                 "Moreover, ethical considerations remain paramount for all parties.")
    human_sample = ("ok so i tried that ramen place. underwhelming honestly. "
                    "the broth was fine but way too salty and i was thirsty for hours after! "
                    "my friend got the spicy one — said it was better. "
                    "dunno. probably won't go back unless someone drags me.")
    print("AI sample:   ", detect_stylometric(ai_sample))
    print("Human sample:", detect_stylometric(human_sample))