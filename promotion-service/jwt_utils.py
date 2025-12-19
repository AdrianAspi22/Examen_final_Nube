import jwt
from flask import request, jsonify
from functools import wraps
from config import SECRET_KEY

def jwt_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return jsonify({"error": "Token requerido"}), 401

        try:
            token = auth_header.split(" ")[1]
            decoded = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        except Exception:
            return jsonify({"error": "Token invalido"}), 401

        request.user = decoded
        return f(*args, **kwargs)

    return decorated
