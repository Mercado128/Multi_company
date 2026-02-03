from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models.user import User

bp = Blueprint("users", __name__)


def _json():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@bp.get("/me")
@jwt_required()
def my_profile():
    user = db.session.get(User, get_jwt_identity())
    if not user:
        return jsonify({"error": "not_found"}), 404
    return jsonify({"id": user.id, "email": user.email, "full_name": user.full_name}), 200


@bp.patch("/me")
@jwt_required()
def update_profile():
    user = db.session.get(User, get_jwt_identity())
    if not user:
        return jsonify({"error": "not_found"}), 404

    data = _json()
    if "full_name" in data:
        user.full_name = (data.get("full_name") or "").strip()

    db.session.commit()
    return jsonify({"message": "updated"}), 200
