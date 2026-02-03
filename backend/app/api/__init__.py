from flask import Flask

from app.api.auth import bp as auth_bp
from app.api.companies import bp as companies_bp
from app.api.users import bp as users_bp
from app.api.projects import bp as projects_bp
from app.api.tasks import bp as tasks_bp
from app.api.dashboard import bp as dashboard_bp
from app.api.exports import bp as exports_bp
from app.api.notifications import bp as notifications_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(companies_bp, url_prefix="/companies")
    app.register_blueprint(users_bp, url_prefix="/users")
    app.register_blueprint(projects_bp, url_prefix="/projects")
    app.register_blueprint(tasks_bp, url_prefix="/tasks")
    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
    app.register_blueprint(exports_bp, url_prefix="/exports")
    app.register_blueprint(notifications_bp, url_prefix="/notifications")
