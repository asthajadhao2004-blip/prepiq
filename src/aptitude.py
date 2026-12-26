import pandas as pd


def load_aptitude():
    df = pd.read_csv("data/aptitude.csv", dtype=str).fillna("")
    df["qid"] = df["qid"].astype(int)
    df["answer"] = df["answer"].str.strip().str.lower()
    return df