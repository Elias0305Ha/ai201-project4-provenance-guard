LLM_WEIGHT = 0.65
STYLO_WEIGHT = 0.35

# Thresholds on the combined AI-probability score.
AI_THRESHOLD = 0.65        # >= this -> likely AI
HUMAN_THRESHOLD = 0.40     # <  this -> likely human
# between the two -> uncertain


def score(llm_prob, stylo_prob):
    """Combine the two signal probabilities into a final result.
    Returns {"confidence": float, "ai_prob": float, "attribution": str}."""
    # Weighted blend of the two AI-probabilities.
    combined = LLM_WEIGHT * llm_prob + STYLO_WEIGHT * stylo_prob

    # Disagreement penalty: if signals diverge a lot, pull toward 0.5.
    disagreement = abs(llm_prob - stylo_prob)
    if disagreement > 0.4:
        combined = combined + (0.5 - combined) * 0.5  # halve the distance to 0.5

    combined = max(0.0, min(1.0, combined))

    # Decide the category.
    if combined >= AI_THRESHOLD:
        attribution = "likely_ai"
    elif combined < HUMAN_THRESHOLD:
        attribution = "likely_human"
    else:
        attribution = "uncertain"

    # "confidence" = how confident we are in the *stated attribution*.
    # For AI/human verdicts, confidence scales with distance from the uncertain zone.
    # For uncertain, confidence is intentionally modest.
    if attribution == "likely_ai":
        confidence = combined                      # high ai_prob = high confidence it's AI
    elif attribution == "likely_human":
        confidence = 1.0 - combined                # low ai_prob = high confidence it's human
    else:
        confidence = 1.0 - abs(combined - 0.5) * 2  # peaks near 0.5

    return {
        "ai_prob": round(combined, 3),
        "attribution": attribution,
        "confidence": round(confidence, 3),
    }


if __name__ == "__main__":
    print("AI-ish:    ", score(0.8, 0.65))
    print("Human-ish: ", score(0.2, 0.4))
    print("Disagree:  ", score(0.9, 0.2))
    print("Borderline:", score(0.6, 0.5))