"""Finds solved requests that look like the current one, so a known fix is not worked out twice."""
from collections import Counter
from math import log, sqrt

from .knowledge import tokens

MIN_SIMILARITY = 0.15


def past_fixes(ticket, solved, limit=3):
    """Ranks solved requests by shared words. Words that appear in fewer requests count for more."""
    others = [t for t in solved if t["id"] != ticket["id"]]
    words = {t["id"]: Counter(tokens(t["text"])) for t in [*others, ticket]}
    spread = Counter(word for counts in words.values() for word in counts)
    weight = {word: log(1 + len(words) / n) for word, n in spread.items()}

    def length(counts):
        return sqrt(sum((n * weight[w]) ** 2 for w, n in counts.items())) or 1

    mine = words[ticket["id"]]
    ranked = []
    for other in others:
        theirs = words[other["id"]]
        shared = sum(n * theirs[w] * weight[w] ** 2 for w, n in mine.items())
        score = shared / (length(mine) * length(theirs))
        if score >= MIN_SIMILARITY:
            ranked.append({"id": other["id"], "summary": other["summary"], "category": other["category"],
                           "fix": other["resolution_note"], "resolved_at": other["updated_at"], "score": round(score, 2)})
    return sorted(ranked, key=lambda fix: (-fix["score"], fix["id"]))[:limit]
