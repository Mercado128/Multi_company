from datetime import datetime
import json
from app.extensions import db


class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False)

    type = db.Column(db.String(50), nullable=False)
    payload = db.Column(db.Text, nullable=False, default="{}")

    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    read_at = db.Column(db.DateTime, nullable=True)

    def mark_read(self):
        if not self.read_at:
            self.read_at = datetime.utcnow()

    def to_dict(self) -> dict:
        try:
            payload = json.loads(self.payload or "{}")
        except json.JSONDecodeError:
            payload = {}
        return {
            "id": self.id,
            "type": self.type,
            "payload": payload,
            "created_at": self.created_at.isoformat(),
            "read_at": self.read_at.isoformat() if self.read_at else None,
        }
