from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException
from marshmallow import ValidationError


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(ValidationError)
    def handle_validation_error(err: ValidationError):
        return jsonify({"error": "validation_error", "messages": err.messages}), 400

    @app.errorhandler(HTTPException)
    def handle_http_exception(err: HTTPException):
        return jsonify({"error": "http_error", "message": err.description}), err.code

    @app.errorhandler(Exception)
    def handle_exception(err: Exception):
        # TODO: log properly
        return jsonify({"error": "internal_server_error", "message": "Une erreur interne est survenue."}), 500