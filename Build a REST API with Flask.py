"""
User Management REST API
=========================
A simple Flask REST API demonstrating CRUD operations (GET/POST/PUT/DELETE)
on an in-memory collection of users.

Run:
    pip install flask
    python app.py

The server starts at http://127.0.0.1:5000
"""

from flask import Flask, jsonify, request
from itertools import count

app = Flask(__name__)

# ---------------------------------------------------------------------------
# In-memory "database"
# ---------------------------------------------------------------------------
users = {
    1: {"id": 1, "name": "Alice Johnson", "email": "alice@example.com", "age": 28},
    2: {"id": 2, "name": "Bob Smith", "email": "bob@example.com", "age": 34},
}

# Counter to generate the next available id (continues after seed data)
_id_counter = count(max(users.keys(), default=0) + 1)


def next_id():
    return next(_id_counter)


def user_exists(user_id):
    return user_id in users


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/", methods=["GET"])
def index():
    """Simple health-check / welcome route."""
    return jsonify({
        "message": "User Management API",
        "endpoints": {
            "GET /users": "List all users",
            "GET /users/<id>": "Get a single user",
            "POST /users": "Create a new user",
            "PUT /users/<id>": "Update an existing user",
            "DELETE /users/<id>": "Delete a user",
        }
    })


@app.route("/users", methods=["GET"])
def get_users():
    """Return the full list of users."""
    return jsonify({"count": len(users), "users": list(users.values())}), 200


@app.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    """Return a single user by id."""
    user = users.get(user_id)
    if user is None:
        return jsonify({"error": f"User with id {user_id} not found"}), 404
    return jsonify(user), 200


@app.route("/users", methods=["POST"])
def create_user():
    """Create a new user.

    Expected JSON body:
        {"name": "Jane Doe", "email": "jane@example.com", "age": 30}
    """
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    name = data.get("name")
    email = data.get("email")

    if not name or not email:
        return jsonify({"error": "Fields 'name' and 'email' are required"}), 400

    new_id = next_id()
    new_user = {
        "id": new_id,
        "name": name,
        "email": email,
        "age": data.get("age"),
    }
    users[new_id] = new_user

    return jsonify(new_user), 201


@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    """Update an existing user. Only fields present in the body are updated."""
    if not user_exists(user_id):
        return jsonify({"error": f"User with id {user_id} not found"}), 404

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON"}), 400

    user = users[user_id]
    for field in ("name", "email", "age"):
        if field in data:
            user[field] = data[field]

    return jsonify(user), 200


@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    """Delete a user by id."""
    if not user_exists(user_id):
        return jsonify({"error": f"User with id {user_id} not found"}), 404

    deleted_user = users.pop(user_id)
    return jsonify({"message": "User deleted", "user": deleted_user}), 200


# ---------------------------------------------------------------------------
# Error handlers
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(_e):
    return jsonify({"error": "Resource not found"}), 404


@app.errorhandler(405)
def method_not_allowed(_e):
    return jsonify({"error": "Method not allowed"}), 405


if __name__ == "__main__":
    app.run(debug=True, port=5000)
