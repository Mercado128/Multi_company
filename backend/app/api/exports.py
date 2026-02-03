from io import BytesIO
from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from openpyxl import Workbook

from app.extensions import db
from app.models.company import CompanyMember
from app.models.project import Project
from app.models.task import Task

bp = Blueprint("exports", __name__)


def _company_id():
    v = request.headers.get("X-Company-Id")
    if not v:
        return None
    try:
        return int(v)
    except ValueError:
        return None


def _is_member(company_id: int, user_id: int) -> bool:
    return CompanyMember.query.filter_by(company_id=company_id, user_id=user_id).first() is not None


@bp.get("/projects.xlsx")
@jwt_required()
def export_projects_xlsx():
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400
    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    wb = Workbook()
    ws = wb.active
    ws.title = "Projects"
    ws.append(["id", "name", "description"])

    projects = Project.query.filter_by(company_id=company_id).order_by(Project.id.asc()).all()
    for p in projects:
        ws.append([p.id, p.name, p.description])

    bio = BytesIO()
    wb.save(bio)
    bio.seek(0)

    return send_file(
        bio,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="projects.xlsx",
    )


@bp.get("/tasks.xlsx")
@jwt_required()
def export_tasks_xlsx():
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400
    if not _is_member(company_id, user_id):
        return jsonify({"error": "forbidden"}), 403

    wb = Workbook()
    ws = wb.active
    ws.title = "Tasks"
    ws.append(["id", "project_id", "title", "status", "assigned_to", "due_date"])

    tasks = (
        db.session.query(Task)
        .join(Project, Task.project_id == Project.id)
        .filter(Project.company_id == company_id)
        .order_by(Task.id.asc())
        .all()
    )
    for t in tasks:
        ws.append([t.id, t.project_id, t.title, t.status, t.assigned_to, t.due_date.isoformat() if t.due_date else None])

    bio = BytesIO()
    wb.save(bio)
    bio.seek(0)

    return send_file(
        bio,
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        as_attachment=True,
        download_name="tasks.xlsx",
    )
