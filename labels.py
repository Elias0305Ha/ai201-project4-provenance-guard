# Transparency label text for each attribution category.
# Wording is deliberately asymmetric: the AI label hedges ("likely", "suggests")
# rather than accusing, because a false positive on a writing platform is the
# costliest error. The uncertain label explicitly defends the creator's attribution.

LABELS = {
    "likely_ai": (
        "\u26a0\ufe0f This content shows strong signals of AI generation. "
        "Our analysis suggests it was likely produced with AI assistance. "
        "(Confidence: high)"
    ),
    "likely_human": (
        "\u2713 This content shows characteristics consistent with human "
        "authorship. (Confidence: high)"
    ),
    "uncertain": (
        "\u25cf Our analysis was inconclusive for this content. We could not "
        "confidently determine whether it was human- or AI-written. "
        "The creator's attribution stands."
    ),
}


def make_label(attribution):
    """Return the transparency label text for a given attribution category."""
    return LABELS.get(attribution, LABELS["uncertain"])


if __name__ == "__main__":
    for key in ("likely_ai", "likely_human", "uncertain"):
        print(f"[{key}]")
        print(make_label(key))
        print()