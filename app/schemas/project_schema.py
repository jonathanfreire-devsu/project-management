from marshmallow import Schema, fields, validate, validates, ValidationError


class ProjectCreateSchema(Schema):
    name = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=200),
        error_messages={'required': 'Name is required'}
    )
    description = fields.Str(
        validate=validate.Length(max=5000),
        allow_none=True
    )
    manager_id = fields.Int(
        required=True,
        validate=validate.Range(min=1),
        error_messages={'required': 'Manager ID is required'}
    )

    @validates('name')
    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise ValidationError('Name must be a non-empty string')
        return value


class ProjectUpdateSchema(Schema):
    name = fields.Str(
        validate=validate.Length(min=1, max=200),
        allow_none=False
    )
    description = fields.Str(
        validate=validate.Length(max=5000),
        allow_none=True
    )
    manager_id = fields.Int(
        validate=validate.Range(min=1),
        allow_none=False
    )
    is_active = fields.Bool(
        allow_none=False
    )

    @validates('name')
    def validate_name(self, value):
        if value is not None:
            value = value.strip()
            if not value:
                raise ValidationError('Name must be a non-empty string')
        return value
