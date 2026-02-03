from marshmallow import Schema, fields, validate


class ProjectCreateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=120))
    description = fields.String(required=False, allow_none=True)


class ProjectUpdateSchema(Schema):
    name = fields.String(required=False, validate=validate.Length(min=2, max=120))
    description = fields.String(required=False, allow_none=True)


class AddProjectMemberSchema(Schema):
    user_id = fields.Integer(required=True, strict=True)
