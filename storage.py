import os
from datetime import datetime

import pandas as pd


HISTORY_PATH = "data/history.csv"


def save_result(candidate_name: str, vacancy: str, model_name: str, result: dict) -> None:
    os.makedirs("data", exist_ok=True)

    row = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "candidate_name": candidate_name,
        "vacancy": vacancy[:120],
        "model": model_name,
        "score": result.get("score"),
        "hard_skills_score": result.get("hard_skills_score"),
        "experience_score": result.get("experience_score"),
        "soft_skills_score": result.get("soft_skills_score"),
        "summary": result.get("summary"),
    }

    df_new = pd.DataFrame([row])

    if os.path.exists(HISTORY_PATH):
        df_old = pd.read_csv(HISTORY_PATH)
        df = pd.concat([df_old, df_new], ignore_index=True)
    else:
        df = df_new

    df.to_csv(HISTORY_PATH, index=False)


def load_history() -> pd.DataFrame:
    if os.path.exists(HISTORY_PATH):
        return pd.read_csv(HISTORY_PATH)

    return pd.DataFrame()