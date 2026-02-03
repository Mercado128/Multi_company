from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models.company import CompanyMember
from app.models.project import Project, ProjectMember

bp = Blueprint("projects", __name__)



def _company_id():
    v = request.headers.get("X-Company-Id")
    if not v:
        return None
    try:
        return int(v)
    except ValueError:
        return None


def _json():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _require_member(company_id: int, user_id: int):
    return CompanyMember.query.filter_by(company_id=company_id, user_id=user_id).first()


def _require_role(company_id: int, user_id: int, allowed_roles: set[str]):
    m = _require_member(company_id, user_id)
    if not m:
        return None, (jsonify({"error": "forbidden", "message": "pas membre de l'entreprise"}), 403)
    if m.role not in allowed_roles:
        return None, (jsonify({"error": "forbidden", "message": f"rôle insuffisant ({m.role})"}), 403)
    return m, None


@bp.get("")
@jwt_required()
def list_projects():
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    m = _require_member(company_id, user_id)
    if not m:
        return jsonify({"error": "forbidden"}), 403

    projects = Project.query.filter_by(company_id=company_id).order_by(Project.id.asc()).all()
    return jsonify({"projects": [p.to_dict() for p in projects]}), 200


@bp.post("")
@jwt_required()
def create_project():
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    _, err = _require_role(company_id, user_id, {"admin", "manager"})
    if err:
        return err

    data = _json()
    name = (data.get("name") or "").strip()
    description = (data.get("description") or "").strip()
    if len(name) < 2:
        return jsonify({"error": "bad_request", "message": "nom de projet invalide"}), 400

    p = Project(company_id=company_id, name=name, description=description, created_by=user_id)
    db.session.add(p)
    db.session.flush()

    # créateur membre du projet (optionnel)
    db.session.add(ProjectMember(project_id=p.id, user_id=user_id))
    db.session.commit()
    return jsonify(p.to_dict()), 201


@bp.patch("/<int:project_id>")
@jwt_required()
def update_project(project_id: int):
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    _, err = _require_role(company_id, user_id, {"admin", "manager"})
    if err:
        return err

    p = db.session.get(Project, project_id)
    if not p or p.company_id != company_id:
        return jsonify({"error": "not_found"}), 404

    data = _json()
    if "name" in data:
        p.name = (data.get("name") or "").strip()
    if "description" in data:
        p.description = (data.get("description") or "").strip()

    db.session.commit()
    return jsonify(p.to_dict()), 200


@bp.delete("/<int:project_id>")
@jwt_required()
def delete_project(project_id: int):
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    _, err = _require_role(company_id, user_id, {"admin", "manager"})
    if err:
        return err

    p = db.session.get(Project, project_id)
    if not p or p.company_id != company_id:
        return jsonify({"error": "not_found"}), 404

    db.session.delete(p)
    db.session.commit()
    return jsonify({"message": "deleted"}), 200


@bp.post("/<int:project_id>/members")
@jwt_required()
def add_project_member(project_id: int):
    user_id = get_jwt_identity()
    company_id = _company_id()
    if not company_id:
        return jsonify({"error": "bad_request", "message": "Header X-Company-Id requis"}), 400

    _, err = _require_role(company_id, user_id, {"admin", "manager"})
    if err:
        return err

    p = db.session.get(Project, project_id)
    if not p or p.company_id != company_id:
        return jsonify({"error": "not_found"}), 404

    data = _json()
    member_user_id = data.get("user_id")
    if not isinstance(member_user_id, int):
        return jsonify({"error": "bad_request", "message": "user_id (int) requis"}), 400

    # doit être membre de l'entreprise
    cm = CompanyMember.query.filter_by(company_id=company_id, user_id=member_user_id).first()
    if not cm:
        return jsonify({"error": "bad_request", "message": "user_id pas dans l'entreprise"}), 400

    existing = ProjectMember.query.filter_by(project_id=project_id, user_id=member_user_id).first()
    if existing:
        return jsonify({"message": "already_member"}), 200

    db.session.add(ProjectMember(project_id=project_id, user_id=member_user_id))
    db.session.commit()
    return jsonify({"message": "added"}), 201
