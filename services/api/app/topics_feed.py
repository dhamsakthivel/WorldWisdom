from __future__ import annotations

INTEREST_CHAPTERS = {
    "interest.calm": {13, 16, 17, 29, 30, 31},
    "interest.work": {60, 61, 62, 63, 76},
    "interest.love": {5, 8, 9, 11, 79, 80, 81},
    "interest.courage": {60, 61, 62, 63},
    "interest.learning": {40, 41, 42, 43},
    "interest.purpose": {2, 4, 21, 23, 100},
}

INTEREST_PILOT = {
    "interest.calm": {"tk.0156", "tk.0161", "tk.0291", "tk.0311", "tk.0034"},
    "interest.work": {"tk.0501", "tk.0595", "tk.0701", "tk.0391"},
    "interest.love": {"tk.0072", "tk.0081", "tk.0101", "tk.0221", "tk.0801"},
    "interest.courage": {"tk.0156", "tk.0311", "tk.0131", "tk.0595"},
    "interest.learning": {"tk.0391", "tk.0396", "tk.0701", "tk.0034"},
    "interest.purpose": {"tk.0011", "tk.0017", "tk.0221", "tk.1001", "tk.0595"},
}


def interest_keys(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def rank_passages(passages: list, interests: list[str], chapter_number) -> list:
    if not interests:
        return passages
    pilot = set().union(*(INTEREST_PILOT.get(key, set()) for key in interests))
    chapters = set().union(*(INTEREST_CHAPTERS.get(key, set()) for key in interests))

    def score(passage) -> tuple[int, int]:
        if passage.id in pilot:
            rank = 3
        elif chapter_number(passage) in chapters:
            rank = 2
        else:
            rank = 1
        return (-rank, passage.ordinal)

    return sorted(passages, key=score)
