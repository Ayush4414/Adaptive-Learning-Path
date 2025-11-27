from flask import Flask, request, jsonify
from recommender import recommend_learning_path
from microtest import load_questions, evaluate_answers

app = Flask(__name__)

# -------------------- MICROTEST ENDPOINTS --------------------

@app.route("/api/microtest/questions", methods=["GET"])
def get_questions():
    return jsonify(load_questions())

@app.route("/api/microtest/submit", methods=["POST"])
def submit_test():
    data = request.get_json()
    user_answers = data.get("answers", {})
    strong_modules = evaluate_answers(user_answers)

    return jsonify({
        "strong_modules": strong_modules,
        "message": "Micro-test evaluated successfully"
    })

# -------------------- LEARNING PATH GENERATOR --------------------

@app.route("/api/generate-path", methods=["POST"])
def generate_path():
    data = request.get_json()

    goal_track = data.get("goal_track", "Data")
    known_modules = data.get("known_modules", [])
    max_weeks = int(data.get("max_weeks", 6))
    hours_per_week = int(data.get("hours_per_week", 10))

    result = recommend_learning_path(
        goal_track=goal_track,
        known_modules=known_modules,
        max_weeks=max_weeks,
        hours_per_week=hours_per_week
    )
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
