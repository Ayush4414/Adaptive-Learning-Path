from flask import Flask, request, jsonify
from flask_cors import CORS
from auth import auth, SECRET_KEY
from microtest import load_questions, evaluate_answers
from recommender import recommend_learning_path
from weekly_quiz import load_quiz
from database import get_db, init_db
import jwt
from functools import wraps

app = Flask(__name__)
CORS(app)
app.register_blueprint(auth, url_prefix="/auth")

init_db()

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if "Authorization" in request.headers:
            auth_header = request.headers["Authorization"]
            if auth_header.startswith("Bearer "):
                token = auth_header.split(" ")[1]
        if not token:
            return jsonify({"status": "error", "message": "Token missing"}), 401
        try:
            data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            user_id = data["id"]
        except Exception:
            return jsonify({"status": "error", "message": "Token invalid"}), 401
        return f(user_id, *args, **kwargs)
    return decorated

@app.route("/")
def root():
    return jsonify({"message": "Adaptive Learning Path API running"})

# -------- Microtest --------
@app.route("/api/microtest/questions", methods=["GET"])
@require_auth
def get_questions(user_id):
    return jsonify(load_questions())

@app.route("/api/microtest/submit", methods=["POST"])
@require_auth
def submit_test(user_id):
    data = request.get_json()
    user_answers = data.get("answers", {})
    strong_modules, score = evaluate_answers(user_answers)

    return jsonify({
        "strong_modules": strong_modules,
        "microtest_score": score
    })

# -------- Learning Path --------
@app.route("/api/generate-path", methods=["POST"])
@require_auth
def generate_path(user_id):
    data = request.get_json()
    goal_track = data.get("goal_track", "Data")
    known_modules = data.get("known_modules", [])
    microtest_score = int(data.get("microtest_score", 60))
    max_weeks = int(data.get("max_weeks", 6))
    hours_per_week = int(data.get("hours_per_week", 10))

    result = recommend_learning_path(
        goal_track=goal_track,
        known_modules=known_modules,
        microtest_score=microtest_score,
        max_weeks=max_weeks,
        hours_per_week=hours_per_week
    )
    return jsonify(result)

# -------- Save / List Paths --------
@app.route("/api/paths/save", methods=["POST"])
@require_auth
def save_path(user_id):
    data = request.get_json()
    path_json = data.get("path_json")
    goal_track = data.get("goal_track", "Data")

    db = get_db()
    db.execute(
        "INSERT INTO learning_paths (student_id, goal_track, path_json) VALUES (?, ?, ?)",
        (user_id, goal_track, path_json)
    )
    db.commit()
    return jsonify({"status": "ok", "message": "Path saved"})

@app.route("/api/paths/list", methods=["GET"])
@require_auth
def list_paths(user_id):
    db = get_db()
    rows = db.execute(
        "SELECT id, goal_track, path_json, created_at FROM learning_paths WHERE student_id = ? ORDER BY created_at DESC",
        (user_id,)
    ).fetchall()
    paths = []
    for r in rows:
        paths.append({
            "id": r["id"],
            "goal_track": r["goal_track"],
            "path_json": r["path_json"],
            "created_at": r["created_at"]
        })
    return jsonify(paths)

# -------- Weekly Quiz --------
@app.route("/api/quiz/<int:week>", methods=["GET"])
@require_auth
def get_quiz(user_id, week):
    return jsonify(load_quiz(week))

@app.route("/api/quiz/<int:week>/submit", methods=["POST"])
@require_auth
def submit_quiz(user_id, week):
    data = request.get_json()
    score = int(data.get("score", 0))
    db = get_db()
    db.execute(
        "INSERT INTO quiz_results (student_id, week, score) VALUES (?, ?, ?)",
        (user_id, week, score)
    )
    db.commit()
    return jsonify({"status": "ok", "message": "Quiz recorded"})

if __name__ == "__main__":
    app.run(debug=True)
