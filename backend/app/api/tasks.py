from datetime import datetime
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from ..extensions import db
from ..models.company import CompanyMember
from ..models.project import Project
from ..models.task import Task

bp = Blueprint("tasks", __name__)


def _company_id():
    v = request.headers.get("X-Company-Id")
    if not v:
        return None
    try:
        return int(v)
    except (ValueError, TypeError):
        return None


def _json():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _is_member(company_id: int, user_id: int) -> bool:
    return (
        CompanyMember.query
        .filter_by(company_id=company_id, user_id=user_id)
        .first()
        is not None
    )


def _parse_due_date(value):
    if not value:
        return None
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return None
    return None


def _task_in_company(task: Task, company_id: int) -> bool:
    project = db.session.get(Project, task.project_id)
    return bool(project and project.company_id == company_id)


# =====================================================
# LIST TASKS
# =====================================================
@bp.get("/")
@jwt_required()
def list_tasks():
    user_id = int(get_jwt_identity())
    company_id = _company_id()

    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    project_id = request.args.get("project_id", type=int)

    query = (
        Task.query
        .join(Project, Task.project_id == Project.id)
        .filter(Project.company_id == company_id)
    )

    if project_id:
        query = query.filter(Task.project_id == project_id)

    tasks = query.order_by(Task.id.asc()).all()

    return jsonify({"tasks": [t.to_dict() for t in tasks]}), 200


# =====================================================
# CREATE TASK
# =====================================================
@bp.post("/")
@jwt_required()
def create_task():
    user_id = int(get_jwt_identity())
    company_id = _company_id()

    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    data = _json()

    project_id = data.get("project_id")
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    assigned_to = data.get("assigned_to")
    due_date = _parse_due_date(data.get("due_date"))

    if not isinstance(project_id, int):
        return jsonify({"error": "bad_request", "message": "project_id (int) requis"}), 400

    if not title:
        return jsonify({"error": "bad_request", "message": "title requis"}), 400

    project = db.session.get(Project, project_id)
    if not project or project.company_id != company_id:
        return jsonify({"error": "not_found", "message": "project introuvable"}), 404

    # Vérification sécurité : assigned_to doit être membre de la même company
    if assigned_to and not _is_member(company_id, assigned_to):
        return jsonify({"error": "bad_request", "message": "assigned_to invalide"}), 400

    task = Task(
        project_id=project_id,
        title=title,
        description=description,
        status="todo",
        due_date=due_date,
        created_by=user_id,
        assigned_to=assigned_to if isinstance(assigned_to, int) else None,
    )

    db.session.add(task)
    db.session.commit()

    return jsonify(task.to_dict()), 201


# =====================================================
# UPDATE TASK
# =====================================================
@bp.patch("/<int:task_id>")
@jwt_required()
def update_task(task_id: int):
    user_id = int(get_jwt_identity())
    company_id = _company_id()

    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    task = db.session.get(Task, task_id)
    if not task or not _task_in_company(task, company_id):
        return jsonify({"error": "not_found"}), 404

    data = _json()

    if "title" in data:
        title = (data.get("title") or "").strip()
        if not title:
            return jsonify({"error": "bad_request", "message": "title vide"}), 400
        task.title = title

    if "description" in data:
        task.description = (data.get("description") or "").strip()

    if "assigned_to" in data:
        assigned_to = data.get("assigned_to")
        if assigned_to and not _is_member(company_id, assigned_to):
            return jsonify({"error": "bad_request", "message": "assigned_to invalide"}), 400
        task.assigned_to = assigned_to if isinstance(assigned_to, int) else None

    if "due_date" in data:
        task.due_date = _parse_due_date(data.get("due_date"))

    if "status" in data:
        status = (data.get("status") or "").strip().lower()
        if status not in {"todo", "done"}:
            return jsonify({"error": "bad_request", "message": "status invalide"}), 400
        task.status = status

    db.session.commit()

    return jsonify(task.to_dict()), 200


# =====================================================
# DELETE TASK
# =====================================================
@bp.delete("/<int:task_id>")
@jwt_required()
def delete_task(task_id: int):
    user_id = int(get_jwt_identity())
    company_id = _company_id()

    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    task = db.session.get(Task, task_id)
    if not task or not _task_in_company(task, company_id):
        return jsonify({"error": "not_found"}), 404

    db.session.delete(task)
    db.session.commit()

    return jsonify({"message": "deleted"}), 200


# =====================================================
# COMPLETE TASK
# =====================================================
@bp.post("/<int:task_id>/complete")
@jwt_required()
def complete_task(task_id: int):
    user_id = int(get_jwt_identity())
    company_id = _company_id()

    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    task = db.session.get(Task, task_id)
    if not task or not _task_in_company(task, company_id):
        return jsonify({"error": "not_found"}), 404

    if task.status == "done":
        return jsonify({"error": "bad_request", "message": "Task déjà complétée"}), 400

    task.status = "done"
    db.session.commit()

    return jsonify({"message": "completed", "task": task.to_dict()}), 200
