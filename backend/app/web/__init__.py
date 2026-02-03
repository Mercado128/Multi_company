from flask import Flask
from .routes import bp as web_bp


def register_web(app: Flask) -> None:
    app.register_blueprint(web_bp)
