from marshmallow import Schema, fields, validate


class CompanyCreateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=120))


class CompanyUpdateSchema(Schema):
    name = fields.String(required=True, validate=validate.Length(min=2, max=120))


class AddMemberSchema(Schema):
    email = fields.Email(required=True)
    role = fields.String(required=True, validate=validate.OneOf(["admin", "manager", "user"]))
