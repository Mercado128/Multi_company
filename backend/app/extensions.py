from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS

db = SQLAlchemy()
jwt = JWTManager()
cors = CORS()

try:
    from flask_migrate import Migrate
    migrate = Migrate()
except ModuleNotFoundError:
    migrate = None

REVOKED_JTIS = set()


@jwt.token_in_blocklist_loader
def is_token_revoked(jwt_header, jwt_payload):
    jti = jwt_payload.get("jti")
    return jti in REVOKED_JTIS