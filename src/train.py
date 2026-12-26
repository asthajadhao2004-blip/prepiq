import pandas as pd, numpy as np, joblib
from sentence_transformers import SentenceTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from scipy.stats import spearmanr

emb = SentenceTransformer("all-MiniLM-L6-v2")
q = pd.read_csv("data/questions.csv")
a = pd.read_csv("data/answers.csv").merge(q, on="qid")

def features(answers, refs):
    A = emb.encode(list(answers), normalize_embeddings=True)
    R = emb.encode(list(refs), normalize_embeddings=True)
    sim = (A * R).sum(axis=1)
    length = np.array([len(str(x).split()) for x in answers])
    ref_words = [set(str(r).lower().split()) for r in refs]
    overlap = np.array([len(set(str(x).lower().split()) & rw) / max(len(rw), 1)
                        for x, rw in zip(answers, ref_words)])
    return np.column_stack([sim, length, overlap])

X = features(a["answer"], a["reference_answer"])
y = a["score"].values
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42)

model = GradientBoostingRegressor(random_state=42).fit(Xtr, ytr)
pred = model.predict(Xte)
print("MAE:", mean_absolute_error(yte, pred))
print("Spearman:", spearmanr(yte, pred)[0])
joblib.dump(model, "models/scorer.pkl")
