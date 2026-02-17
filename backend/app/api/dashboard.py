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
    except (ValueError, TypeError):
        return None


def _is_member(company_id: int, user_id: int) -> bool:
    return (
        CompanyMember.query
        .filter_by(company_id=company_id, user_id=user_id)
        .first()
        is not None
    )


# =====================================================
# GLOBAL SUMMARY
# =====================================================
@bp.get("/summary")
@jwt_required()
def summary():
    user_id = int(get_jwt_identity())
    company_id = _company_id()

    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    # Projects count
    projects_count = (
        db.session.query(func.count(Project.id))
        .filter(Project.company_id == company_id)
        .scalar()
        or 0
    )

    # Total tasks
    tasks_total = (
        db.session.query(func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .filter(Project.company_id == company_id)
        .scalar()
        or 0
    )

    # Completed tasks
    tasks_done = (
        db.session.query(func.count(Task.id))
        .join(Project, Task.project_id == Project.id)
        .filter(
            Project.company_id == company_id,
            Task.status == "done"
        )
        .scalar()
        or 0
    )

    # Pending tasks
    tasks_todo = tasks_total - tasks_done

    # Completion rate
    completion_rate = 0
    if tasks_total > 0:
        completion_rate = round((tasks_done / tasks_total) * 100, 2)

    return jsonify(
        {
            "company_id": company_id,
            "projects": projects_count,
            "tasks_total": tasks_total,
            "tasks_done": tasks_done,
            "tasks_todo": tasks_todo,
            "completion_rate": completion_rate,
        }
    ), 200


# =====================================================
# TASKS BY USER
# =====================================================
@bp.get("/tasks-by-user")
@jwt_required()
def tasks_by_user():
    user_id = int(get_jwt_identity())
    company_id = _company_id()

    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    rows = (
        db.session.query(
            Task.assigned_to,
            func.count(Task.id).label("total"),
            func.sum(func.case((Task.status == "done", 1), else_=0)).label("done")
        )
        .join(Project, Task.project_id == Project.id)
        .filter(
            Project.company_id == company_id,
            Task.assigned_to.isnot(None)
        )
        .group_by(Task.assigned_to)
        .all()
    )

    result = []

    for uid, total, done in rows:
        total = total or 0
        done = done or 0
        todo = total - done

        completion_rate = 0
        if total > 0:
            completion_rate = round((done / total) * 100, 2)

        result.append(
            {
                "user_id": uid,
                "tasks_total": total,
                "tasks_done": done,
                "tasks_todo": todo,
                "completion_rate": completion_rate,
            }
        )

    return jsonify({"tasks_by_user": result}), 200
