from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models.notification import Notification

bp = Blueprint("notifications", __name__)


@bp.get("")
@jwt_required()
def list_notifications():
    user_id = get_jwt_identity()
    notifs = Notification.query.filter_by(user_id=user_id).order_by(Notification.id.desc()).all()
    return jsonify({"notifications": [n.to_dict() for n in notifs]}), 200


@bp.post("/<int:notif_id>/read")
@jwt_required()
def mark_read(notif_id: int):
    user_id = get_jwt_identity()
    n = db.session.get(Notification, notif_id)
    if not n or n.user_id != user_id:
        return jsonify({"error": "not_found"}), 404

    n.mark_read()
    db.session.commit()
    return jsonify({"message": "read"}), 200
