from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime

from config import SECRET_KEY, JWT_EXP_SECONDS
from database import get_auth_connection, create_dojo_database

app = Flask(__name__)

# -------------------------------
# Registro de dojo + admin
# -------------------------------
@app.route("/auth/register", methods=["POST"])
def register():
    data = request.json

    dojo_name = data["dojo_name"]
    email = data["email"]
    password = data["password"]

    conn = get_auth_connection()
    cur = conn.cursor()

    # Crear dojo
    db_name = f"dojo_{dojo_name.lower().replace(' ', '_')}_db"
    cur.execute(
        "INSERT INTO dojos (name, db_name) VALUES (%s, %s) RETURNING id",
        (dojo_name, db_name)
    )
    dojo_id = cur.fetchone()[0]

    # Crear usuario admin
    password_hash = generate_password_hash(password)
    cur.execute(
        "INSERT INTO users (email, password, role, dojo_id) VALUES (%s, %s, %s, %s)",
        (email, password_hash, "ADMIN", dojo_id)
    )

    conn.commit()
    cur.close()
    conn.close()

    # Crear BD del dojo
    create_dojo_database(db_name)

    return jsonify({"message": "Dojo creado correctamente"}), 201


# -------------------------------
# Crear cuenta de estudiante

@app.route("/auth/students", methods=["POST"])
def create_student_user():
    if request.user["role"] not in ["ADMIN", "INSTRUCTOR"]:
        return jsonify({"error": "No autorizado"}), 403

    data = request.json

    conn = get_auth_connection()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO users (email, password, role, dojo_id, student_id)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (
            data["email"],
            generate_password_hash(data["password"]),
            "STUDENT",
            request.user["dojo_id"],
            data["student_id"]
        )
    )

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({"message": "Cuenta de estudiante creada"}), 201
# -------------------------------
# Login
# -------------------------------
@app.route("/auth/login", methods=["POST"])
def login():
    data = request.json
    email = data["email"]
    password = data["password"]

    conn = get_auth_connection()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT u.id, u.password, u.role, d.id, d.db_name
        FROM users u
        JOIN dojos d ON u.dojo_id = d.id
        WHERE u.email = %s
        """,
        (email,)
    )
    user = cur.fetchone()

    cur.close()
    conn.close()

    if not user or not check_password_hash(user[1], password):
        return jsonify({"error": "Credenciales invalidas"}), 401

    token = jwt.encode(
        {
            "user_id": user[0],
            "role": user[2],
            "dojo_id": user[3],
            "db_name": user[4],
            "exp": datetime.datetime.utcnow() + datetime.timedelta(seconds=JWT_EXP_SECONDS)
        },
        SECRET_KEY,
        algorithm="HS256"
    )

    return jsonify({"token": token})
    
if __name__ == "__main__":
    app.run(port=5000, debug=True)
