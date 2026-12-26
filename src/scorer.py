import os
import numpy as np
import joblib
from sentence_transformers import SentenceTransformer

MODEL_PATH = "models/scorer.pkl"
_emb = None
_model = None


def get_embedder():
    global _emb
    if _emb is None:
        _emb = SentenceTransformer("all-MiniLM-L6-v2")
    return _emb


def split_kw(kw):
    return [k.strip().lower() for k in str(kw).split(";") if k.strip()]


def missing_keywords(answer, keywords):
    a = str(answer).lower()
    return [k for k in split_kw(keywords) if k not in a]


def build_features(answers, refs, keywords):
    emb = get_embedder()
    A = emb.encode([str(x) for x in answers], normalize_embeddings=True)
    R = emb.encode([str(x) for x in refs], normalize_embeddings=True)
    sim = (A * R).sum(axis=1)
    length = np.array([len(str(x).split()) for x in answers])
    cov = []
    for ans, kw in zip(answers, keywords):
        kws = split_kw(kw)
        cov.append(0.0 if not kws else 1 - len(missing_keywords(ans, kw)) / len(kws))
    return np.column_stack([sim, length, np.array(cov)])


def score_answer(answer, ref, keywords):
    global _model
    if not str(answer).strip():
        return 1.0
    X = build_features([answer], [ref], [keywords])
    if os.path.exists(MODEL_PATH):
        if _model is None:
            _model = joblib.load(MODEL_PATH)
        s = float(_model.predict(X)[0])
    else:  # fallback until you train the real model
        sim, _, cov = X[0]
        s = 1 + 4 * (0.6 * max(sim, 0) + 0.4 * cov)
    return round(min(5.0, max(1.0, s)), 1)