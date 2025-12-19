from flask import Flask, request, jsonify
import datetime
import requests

from database import get_dojo_connection
from jwt_utils import jwt_required

app = Flask(__name__)

# -------------------------------------------------
# Inicializacion automatica de la BD del dojo
# -------------------------------------------------
def init_dojo_schema(conn):
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            current_belt VARCHAR(50) NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS promotions (
            id SERIAL PRIMARY KEY,
            student_id INTEGER REFERENCES students(id),
            new_belt VARCHAR(50) NOT NULL,
            promotion_date DATE NOT NULL
        )
    """)

    conn.commit()
    cur.close()

# -------------------------------------------------
# Crear alumno
# -------------------------------------------------
@app.route("/students", methods=["POST"])
@jwt_required
def create_student():
    data = request.json

    if "name" not in data or "belt" not in data:
        return jsonify({"error": "Datos incompletos"}), 400

    db_name = request.user["db_name"]
    conn = get_dojo_connection(db_name)

    # Verificar/crear tablas
    init_dojo_schema(conn)

    cur = conn.cursor()
    cur.execute(
        "INSERT INTO students (name, current_belt) VALUES (%s, %s) RETURNING id",
        (data["name"], data["belt"])
    )
    student_id = cur.fetchone()[0]

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({
        "message": "Alumno creado correctamente",
        "student_id": student_id
    }), 201

# -------------------------------------------------
# Registrar ascenso de cinturon
# -------------------------------------------------
@app.route("/promotions", methods=["POST"])
@jwt_required
def promote_student():
    data = request.json

    if "student_id" not in data or "new_belt" not in data:
        return jsonify({"error": "Datos incompletos"}), 400

    db_name = request.user["db_name"]
    conn = get_dojo_connection(db_name)

    # Verificar/crear tablas
    init_dojo_schema(conn)

    cur = conn.cursor()

    # Verificar que el alumno exista
    cur.execute(
        "SELECT id FROM students WHERE id = %s",
        (data["student_id"],)
    )
    if not cur.fetchone():
        cur.close()
        conn.close()
        return jsonify({"error": "Alumno no encontrado"}), 404

    # Actualizar cinturon
    cur.execute(
        "UPDATE students SET current_belt = %s WHERE id = %s",
        (data["new_belt"], data["student_id"])
    )

    # Registrar historial
    cur.execute(
        """
        INSERT INTO promotions (student_id, new_belt, promotion_date)
        VALUES (%s, %s, %s)
        """,
        (data["student_id"], data["new_belt"], datetime.date.today())
    )

    conn.commit()
    cur.close()
    conn.close()

    return jsonify({
        "message": "Ascenso registrado correctamente"
    }), 200

# -------------------------------------------------
# Health check (opcional pero util)
# -------------------------------------------------
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "Promotion Service OK"})

# -------------------------------------------------
if __name__ == "__main__":
    app.run(port=5001, debug=True)
