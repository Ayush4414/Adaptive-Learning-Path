import pandas as pd
from sklearn.linear_model import LogisticRegression
import pickle
import os

DATA_PATH = "data/difficulty_training_data.csv"
MODEL_PATH = "difficulty_model.pkl"

def train_model():
    df = pd.read_csv(DATA_PATH)
    X = df[["microtest_score", "learning_speed", "confidence"]]
    y = df["difficulty_level"]
    model = LogisticRegression()
    model.fit(X, y)
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(model, f)

def predict_difficulty(score: int, speed: int = 2, confidence: int = 2) -> int:
    if not os.path.exists(MODEL_PATH):
        train_model()
    with open(MODEL_PATH, "rb") as f:
        model = pickle.load(f)
    pred = model.predict([[score, speed, confidence]])[0]
    return int(pred)
