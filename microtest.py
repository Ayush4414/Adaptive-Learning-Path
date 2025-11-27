import json

TEST_PATH = "data/microtest.json"

def load_questions():
    with open(TEST_PATH, "r") as f:
        return json.load(f)

def evaluate_answers(user_answers: dict):
    """
    user_answers = { "question_index": "selected_option" }
    Returns list of modules the user is strong in.
    """
    questions = load_questions()
    strong_modules = []

    for idx, selected_option in user_answers.items():
        idx = int(idx)
        if idx < 0 or idx >= len(questions):
            continue

        q = questions[idx]
        if selected_option == q["answer"]:
            strong_modules.append(q["module_id"])

    return strong_modules
