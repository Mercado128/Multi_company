from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.user import User
from app.utils.security import hash_password, verify_password

bp = Blueprint("auth", __name__)


def _json():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@bp.post("/register")
def register():
    data = _json()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    full_name = (data.get("full_name") or "").strip()

    if not email or "@" not in email:
        return jsonify({"error": "bad_request", "message": "email invalide"}), 400
    if len(password) < 6:
        return jsonify({"error": "bad_request", "message": "mot de passe trop court (>= 6)"}), 400

    user = User(email=email, full_name=full_name, password_hash=hash_password(password))
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "conflict", "message": "email déjà utilisé"}), 409

    return jsonify({"message": "registered", "user_id": user.id}), 201


@bp.post("/login")
def login():
    data = _json()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "bad_request", "message": "email et mot de passe requis"}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not verify_password(password, user.password_hash):
        return jsonify({"error": "unauthorized", "message": "identifiants invalides"}), 401

    token = create_access_token(identity=user.id)
    return jsonify({"access_token": token}), 200


@bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, get_jwt_identity())
    if not user:
        return jsonify({"error": "not_found"}), 404
    return jsonify({"id": user.id, "email": user.email, "full_name": user.full_name}), 200


@bp.post("/logout")
@jwt_required()
def logout():
    # Option simple: on révoque le token courant (dev). Si tu ne veux pas gérer ça, tu peux juste renvoyer 200.
    try:
        from app.extensions import REVOKED_JTIS  # si tu l'as défini
        jti = get_jwt().get("jti")
        if jti:
            REVOKED_JTIS.add(jti)
    except Exception:
        pass

    return jsonify({"message": "logged_out"}), 200
