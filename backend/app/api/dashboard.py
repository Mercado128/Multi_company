from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from ..extensions import db
from ..models.company import CompanyMember
from ..models.project import Project
from ..models.task import Task

bp = Blueprint("dashboard", __name__)


def _company_id():
    v = request.headers.get("X-Company-Id")
    if not v:
        return None
    try:
        return int(v)
    except ValueError:
        return None


def _is_member(company_id: int, user_id: int) -> bool:
    return (
        CompanyMember.query.filter_by(company_id=company_id, user_id=user_id).first()
        is not None
    )


@bp.get("/summary")
@jwt_required()
def summary():
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400
    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    projects_count = (
        db.session.query(func.count(Project.id))
        .filter(Project.company_id == company_id)
        .scalar()
        or 0
    )

    tasks_total = (
        db.session.query(func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .filter(Project.company_id == company_id)
        .scalar()
        or 0
    )

    tasks_done = (
        db.session.query(func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .filter(Project.company_id == company_id, Task.status == "done")
        .scalar()
        or 0
    )

    return jsonify(
        {
            "company_id": company_id,
            "projects": projects_count,
            "tasks_total": tasks_total,
            "tasks_done": tasks_done,
        }
    ), 200


@bp.get("/tasks-by-user")
@jwt_required()
def tasks_by_user():
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400
    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    rows = (
        db.session.query(Task.assigned_to, func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .filter(Project.company_id == company_id, Task.assigned_to.isnot(None))
        .group_by(Task.assigned_to)
        .all()
    )

    return jsonify(
        {"tasks_by_user": [{"user_id": uid, "count": cnt} for uid, cnt in rows]}
    ), 200