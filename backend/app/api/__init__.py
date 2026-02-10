from flask import Blueprint

from .auth import bp as auth_bp
from .users import bp as users_bp
from .companies import bp as companies_bp
from .projects import bp as projects_bp
from .tasks import bp as tasks_bp
from .dashboard import bp as dashboard_bp
from .notifications import bp as notifications_bp
from .exports import bp as exports_bp

api_bp = Blueprint("api", __name__, url_prefix="/api")


def register_blueprints(app):
    api_bp.register_blueprint(auth_bp, url_prefix="/auth")              # /api/auth/login, /api/auth/register, ...
    api_bp.register_blueprint(users_bp, url_prefix="/users")            # /api/users/me
    api_bp.register_blueprint(companies_bp, url_prefix="/companies")    # /api/companies/...
    api_bp.register_blueprint(projects_bp, url_prefix="/projects")      # /api/projects/...
    api_bp.register_blueprint(tasks_bp, url_prefix="/tasks")            # /api/tasks/...
    api_bp.register_blueprint(dashboard_bp, url_prefix="/dashboard")    # /api/dashboard/...
    api_bp.register_blueprint(notifications_bp, url_prefix="/notifications")  # /api/notifications/...
    api_bp.register_blueprint(exports_bp, url_prefix="/exports")        # /api/exports/...

    app.register_blueprint(api_bp)