import os
from flask import Flask

from .config import Config
from .extensions import db, migrate, jwt, cors
from .api import register_blueprints
from .web import register_web
from .errors import register_error_handlers


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    # Dossier instance (SQLite) : backend/instance
    instance_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "instance"))
    os.makedirs(instance_dir, exist_ok=True)

    db.init_app(app)
    if migrate is not None:
        migrate.init_app(app, db)

    jwt.init_app(app)
    cors.init_app(app)

    register_error_handlers(app)
    register_blueprints(app)
    register_web(app)

    with app.app_context():
        from . import models
        db.create_all()

    return app