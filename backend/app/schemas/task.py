from datetime import datetime
from marshmallow import Schema, fields, validate, pre_load


class TaskCreateSchema(Schema):
    project_id = fields.Integer(required=True, strict=True)
    title = fields.String(required=True, validate=validate.Length(min=1, max=160))
    description = fields.String(required=False, allow_none=True)
    assigned_to = fields.Integer(required=False, allow_none=True)
    due_date = fields.DateTime(required=False, allow_none=True)  # ISO format


class TaskUpdateSchema(Schema):
    title = fields.String(required=False, validate=validate.Length(min=1, max=160))
    description = fields.String(required=False, allow_none=True)
    assigned_to = fields.Integer(required=False, allow_none=True)
    due_date = fields.DateTime(required=False, allow_none=True)
    status = fields.String(required=False, validate=validate.OneOf(["todo", "done"]))
