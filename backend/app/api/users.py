from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash

from ..extensions import db
from ..models.user import User

bp = Blueprint("users", __name__)


def _json():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


# =====================================================
# GET MY PROFILE
# =====================================================
@bp.get("/me")
@jwt_required()
def my_profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)

    if not user:
        return jsonify({"error": "not_found"}), 404

    return jsonify(
        {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "created_at": user.created_at,
        }
    ), 200


# =====================================================
# UPDATE PROFILE
# =====================================================
@bp.patch("/me")
@jwt_required()
def update_profile():
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)

    if not user:
        return jsonify({"error": "not_found"}), 404

    data = _json()
    updated = False

    # Update full name
    if "full_name" in data:
        full_name = (data.get("full_name") or "").strip()
        if not full_name:
            return jsonify({"error": "bad_request", "message": "full_name vide"}), 400
        user.full_name = full_name
        updated = True

    # Update email
    if "email" in data:
        email = (data.get("email") or "").strip().lower()
        if not email:
            return jsonify({"error": "bad_request", "message": "email vide"}), 400

        # Vérifier unicité
        existing = User.query.filter(User.email == email, User.id != user.id).first()
        if existing:
            return jsonify({"error": "bad_request", "message": "email déjà utilisé"}), 400

        user.email = email
        updated = True

    # Change password
    if "current_password" in data and "new_password" in data:
        current_password = data.get("current_password")
        new_password = data.get("new_password")

        if not check_password_hash(user.password, current_password):
            return jsonify({"error": "bad_request", "message": "mot de passe incorrect"}), 400

        if not new_password or len(new_password) < 6:
            return jsonify({"error": "bad_request", "message": "nouveau mot de passe trop court"}), 400

        user.password = generate_password_hash(new_password)
        updated = True

    if not updated:
        return jsonify({"error": "bad_request", "message": "aucune donnée valide"}), 400

    db.session.commit()

    return jsonify({"message": "updated"}), 200
