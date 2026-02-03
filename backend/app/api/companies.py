from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.company import Company, CompanyMember
from app.models.user import User

bp = Blueprint("companies", __name__)


def _json():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _membership(company_id: int, user_id: int):
    return CompanyMember.query.filter_by(company_id=company_id, user_id=user_id).first()


def _require_role(company_id: int, user_id: int, allowed_roles: set[str]):
    m = _membership(company_id, user_id)
    if not m:
        return None, (jsonify({"error": "forbidden", "message": "pas membre de l'entreprise"}), 403)
    if m.role not in allowed_roles:
        return None, (jsonify({"error": "forbidden", "message": f"rôle insuffisant ({m.role})"}), 403)
    return m, None


@bp.get("")
@jwt_required()
def list_my_companies():
    user_id = get_jwt_identity()
    memberships = CompanyMember.query.filter_by(user_id=user_id).all()
    out = []
    for m in memberships:
        c = db.session.get(Company, m.company_id)
        if c:
            out.append({"id": c.id, "name": c.name, "role": m.role})
    return jsonify({"companies": out}), 200


@bp.post("")
@jwt_required()
def create_company():
    user_id = get_jwt_identity()
    data = _json()
    name = (data.get("name") or "").strip()

    if len(name) < 2:
        return jsonify({"error": "bad_request", "message": "nom d'entreprise trop court"}), 400

    company = Company(name=name)
    db.session.add(company)
    db.session.flush()

    # créateur = admin
    db.session.add(CompanyMember(company_id=company.id, user_id=user_id, role="admin"))
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "conflict", "message": "entreprise déjà existante"}), 409

    return jsonify({"id": company.id, "name": company.name}), 201


@bp.patch("/<int:company_id>")
@jwt_required()
def update_company(company_id: int):
    user_id = get_jwt_identity()
    _, err = _require_role(company_id, user_id, {"admin"})
    if err:
        return err

    data = _json()
    name = (data.get("name") or "").strip()
    if len(name) < 2:
        return jsonify({"error": "bad_request", "message": "nom invalide"}), 400

    company = db.session.get(Company, company_id)
    if not company:
        return jsonify({"error": "not_found"}), 404

    company.name = name
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "conflict", "message": "nom déjà utilisé"}), 409

    return jsonify({"id": company.id, "name": company.name}), 200


@bp.delete("/<int:company_id>")
@jwt_required()
def delete_company(company_id: int):
    user_id = get_jwt_identity()
    _, err = _require_role(company_id, user_id, {"admin"})
    if err:
        return err

    company = db.session.get(Company, company_id)
    if not company:
        return jsonify({"error": "not_found"}), 404

    db.session.delete(company)
    db.session.commit()
    return jsonify({"message": "deleted"}), 200


@bp.get("/<int:company_id>/members")
@jwt_required()
def list_members(company_id: int):
    user_id = get_jwt_identity()
    _, err = _require_role(company_id, user_id, {"admin", "manager"})
    if err:
        return err

    members = CompanyMember.query.filter_by(company_id=company_id).all()
    out = []
    for m in members:
        u = db.session.get(User, m.user_id)
        out.append({"user_id": m.user_id, "email": u.email if u else None, "role": m.role})
    return jsonify({"members": out}), 200


@bp.post("/<int:company_id>/members")
@jwt_required()
def add_member(company_id: int):
    user_id = get_jwt_identity()
    _, err = _require_role(company_id, user_id, {"admin"})
    if err:
        return err

    data = _json()
    email = (data.get("email") or "").strip().lower()
    role = (data.get("role") or "user").strip().lower()

    if role not in {"admin", "manager", "user"}:
        return jsonify({"error": "bad_request", "message": "role invalide"}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "not_found", "message": "utilisateur introuvable"}), 404

    existing = CompanyMember.query.filter_by(company_id=company_id, user_id=user.id).first()
    if existing:
        existing.role = role
        db.session.commit()
        return jsonify({"message": "updated", "user_id": user.id, "role": role}), 200

    db.session.add(CompanyMember(company_id=company_id, user_id=user.id, role=role))
    db.session.commit()
    return jsonify({"message": "added", "user_id": user.id, "role": role}), 201


@bp.delete("/<int:company_id>/members/<int:member_user_id>")
@jwt_required()
def remove_member(company_id: int, member_user_id: int):
    user_id = get_jwt_identity()
    _, err = _require_role(company_id, user_id, {"admin"})
    if err:
        return err

    m = CompanyMember.query.filter_by(company_id=company_id, user_id=member_user_id).first()
    if not m:
        return jsonify({"error": "not_found"}), 404

    db.session.delete(m)
    db.session.commit()
    return jsonify({"message": "removed"}), 200
