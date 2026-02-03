from app.web import register_web
import os
from flask import Flask, jsonify
from dotenv import load_dotenv

from app.config import Config
from app.extensions import db, migrate, jwt, cors
from app.errors import register_error_handlers
from app.api import register_blueprints


def create_app() -> Flask:
    load_dotenv()

    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    # Ensure instance folder exists (SQLite file can live there)
    try:
        os.makedirs(app.instance_path, exist_ok=True)
    except OSError:
        pass

    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/*": {"origins": app.config.get("CORS_ORIGINS", "*")}})

    # Errors
    register_error_handlers(app)

    # API
    register_blueprints(app)

    register_web(app)

    # Health
    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    return app
