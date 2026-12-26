import pandas as pd

LEVEL = {"Easy": 1, "Medium": 2, "Hard": 3}


def recommend(questions, history):
    done = {h["qid"] for h in history}
    pool = questions[~questions["qid"].isin(done)]
    if pool.empty:
        return None
    if not history:
        return pool.sample(1).iloc[0]

    avg = pd.DataFrame(history).groupby("topic")["score"].mean()
    topics = list(pool["topic"].unique())
    weak = min(topics, key=lambda t: avg.get(t, 0))  # untried topics count as 0
    s = avg.get(weak, 0)
    target = 1 if s < 2.5 else 2 if s < 3.5 else 3

    cand = pool[pool["topic"] == weak].copy()
    cand["gap"] = (cand["difficulty"].map(LEVEL) - target).abs()
    cand = cand[cand["gap"] == cand["gap"].min()]
    return cand.sample(1).iloc[0]