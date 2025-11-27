from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db
import jwt, datetime

auth = Blueprint("auth", __name__)
SECRET_KEY = "SUPER_SECRET_KEY_CHANGE_ME"

@auth.route("/signup", methods=["POST"])
def signup():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    name = data.get("name")

    if not email or not password or not name:
        return jsonify({"status": "error", "message": "Missing fields"}), 400

    db = get_db()
    try:
        db.execute(
            "INSERT INTO students (email, password, name) VALUES (?, ?, ?)",
            (email, generate_password_hash(password), name)
        )
        db.commit()
    except Exception:
        return jsonify({"status": "error", "message": "Email already exists"}), 400

    return jsonify({"status": "ok", "message": "Account created"})

@auth.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"status": "error", "message": "Missing fields"}), 400

    db = get_db()
    user = db.execute(
        "SELECT * FROM students WHERE email = ?", (email,)
    ).fetchone()

    if user and check_password_hash(user["password"], password):
        token = jwt.encode(
            {
                "id": user["id"],
                "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=24)
            },
            SECRET_KEY,
            algorithm="HS256"
        )
        return jsonify({"status": "ok", "token": token, "name": user["name"]})

    return jsonify({"status": "error", "message": "Invalid credentials"}), 401
