import json
from app.extensions import db
from app.models.notification import Notification


def create_notification(user_id: int, notif_type: str, payload: dict) -> Notification:
    n = Notification(user_id=user_id, type=notif_type, payload=json.dumps(payload))
    db.session.add(n)
    db.session.commit()
    return n
