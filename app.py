from flask import Flask, request, jsonify, g
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
DATABASE = "recipes.db"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.post("/register")
def register():
    data = request.get_json()

    # Now require username, email, and password
    if (
        not isinstance(data, dict)
        or "username" not in data
        or "email" not in data
        or "password" not in data
        or not isinstance(data["username"], str)
        or not isinstance(data["email"], str)
        or not isinstance(data["password"], str)
    ):
        return jsonify(
            {"error": "username, email, and password are required"}
        ), 400

    username = data["username"]
    email = data["email"]
    password = data["password"]

    db = get_db()

    # Check if username already exists
    existing = db.execute(
        "SELECT id FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    if existing is not None:
        # Duplicate username should be a conflict
        return jsonify({"error": "username already taken"}), 409

    # (Optional) you *could* also enforce unique email here if you want:
    # existing_email = db.execute(
    #     "SELECT id FROM users WHERE email = ?",
    #     (email,),
    # ).fetchone()
    # if existing_email is not None:
    #     return jsonify({"error": "email already taken"}), 409

    # Store hash
    password_hash = generate_password_hash(password)

    cursor = db.execute(
        # include email in the insert
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        (username, email, password_hash),
    )
    db.commit()

    new_id = cursor.lastrowid

    return jsonify({"id": new_id, "username": username}), 201


@app.post("/login")
def login():
    data = request.get_json()

    # 1) Validate body – malformed → 400
    if (
        not isinstance(data, dict)
        or "username" not in data
        or "password" not in data
        or not isinstance(data["username"], str)
        or not isinstance(data["password"], str)
    ):
        return jsonify({"error": "username and password are required"}), 400

    username = data["username"]
    password = data["password"]

    db = get_db()

    # 2) Look up user by username
    user_row = db.execute(
        "SELECT id, username, password_hash FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    # Optional: dummy hash for timing uniformity
    dummy_hash = generate_password_hash("not_the_real_password")

    if user_row is None:
        # Username not found: check against dummy hash so timing looks similar
        check_password_hash(dummy_hash, password)
        return jsonify({"error": "Invalid credentials"}), 401

    # 3) Verify password against stored hash
    stored_hash = user_row["password_hash"]

    if not check_password_hash(stored_hash, password):
        # Wrong password: same generic 401
        return jsonify({"error": "Invalid credentials"}), 401

    # 4) Success: return authenticated identity only
    return jsonify(
        {
            "id": user_row["id"],
            "username": user_row["username"],
        }
    ), 200


if __name__ == "__main__":
    app.run(debug=True)