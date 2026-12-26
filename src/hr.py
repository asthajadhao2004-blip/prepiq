import re

STAR = {
    "Situation": ["when", "while", "during", "once", "project", "team", "college", "internship", "last year"],
    "Task": ["responsible", "my role", "my task", "goal", "needed to", "had to", "objective", "assigned"],
    "Action": ["i decided", "i created", "i built", "i organized", "i talked", "i led", "i started",
               "i worked", "i solved", "i planned", "i asked", "i took", "i implemented", "i listened"],
    "Result": ["result", "outcome", "achieved", "improved", "increased", "reduced",
               "successfully", "learned", "completed", "%"],
}


def star_check(text):
    t = str(text).lower()
    found = {part: any(w in t for w in words) for part, words in STAR.items()}
    n_words = max(len(t.split()), 1)
    i_ratio = round(len(re.findall(r"\bi\b", t)) / n_words, 2)
    return {"found": found, "i_ratio": i_ratio, "words": len(t.split())}