import pandas as pd
from collections import Counter


def build_report(history):
    df = pd.DataFrame(history)
    avg = df.groupby("topic")["score"].mean().round(2)
    strong = avg[avg >= 3.5].index.tolist()
    weak = avg[avg < 2.5].index.tolist()
    return avg, strong, weak


def top_missing(history, n=5):
    c = Counter(k for h in history for k in h.get("missing", []))
    return c.most_common(n)