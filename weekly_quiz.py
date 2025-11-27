import json

QUIZ_PATH = "data/weekly_quizzes.json"

def load_quiz(week: int):
    with open(QUIZ_PATH, "r") as f:
        quizzes = json.load(f)
    return quizzes.get(str(week), [])
