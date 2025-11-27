import json

TEST_PATH = "data/microtest.json"

def load_questions():
    with open(TEST_PATH, "r") as f:
        return json.load(f)

def evaluate_answers(user_answers: dict):
    """
    user_answers = { "0": "answerText", "1": "answerText"... }
    Returns (strong_modules, score_percent)
    """
    questions = load_questions()
    correct = 0
    strong_modules = []

    for idx_str, selected_option in user_answers.items():
        idx = int(idx_str)
        if 0 <= idx < len(questions):
            q = questions[idx]
            if selected_option == q["answer"]:
                correct += 1
                strong_modules.append(q["module_id"])

    total = len(questions)
    score_percent = int((correct / total) * 100) if total > 0 else 0
    return strong_modules, score_percent
