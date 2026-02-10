from io import BytesIO

from openpyxl import Workbook

from ..extensions import db
from ..models.project import Project
from ..models.task import Task


def build_projects_xlsx(company_id: int) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "Projects"
    ws.append(["id", "name", "description"])

    projects = Project.query.filter_by(company_id=company_id).order_by(Project.id.asc()).all()
    for p in projects:
        ws.append([p.id, p.name, p.description])

    bio = BytesIO()
    wb.save(bio)
    return bio.getvalue()


def build_tasks_xlsx(company_id: int) -> bytes:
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
        ws.append(
            [
                t.id,
                t.project_id,
                t.title,
                t.status,
                t.assigned_to,
                t.due_date.isoformat() if t.due_date else None,
            ]
        )

    bio = BytesIO()
    wb.save(bio)
    return bio.getvalue()