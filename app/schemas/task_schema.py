from marshmallow import Schema, fields, validate, validates, ValidationError
from datetime import datetime


class TaskCreateSchema(Schema):
    responsible_id = fields.Int(
        required=True,
        validate=validate.Range(min=1),
        error_messages={'required': 'Responsible ID is required'}
    )
    title = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=200),
        error_messages={'required': 'Title is required'}
    )
    description = fields.Str(
        validate=validate.Length(max=5000),
        allow_none=True
    )
    due_date = fields.DateTime(
        allow_none=True,
        format='iso'
    )
    status = fields.Str(
        validate=validate.OneOf(['pending', 'in_progress', 'solved']),
        allow_none=True
    )

    @validates('title')
    def validate_title(self, value):
        value = value.strip()
        if not value:
            raise ValidationError('Title must be a non-empty string')
        return value

    @validates('due_date')
    def validate_due_date(self, value):
        if value is not None:
            if not isinstance(value, datetime):
                try:
                    datetime.fromisoformat(str(value).replace('Z', '+00:00'))
                except (ValueError, AttributeError):
                    raise ValidationError('Invalid due_date format. Use ISO 8601 format')
        return value


class TaskUpdateSchema(Schema):
    responsible_id = fields.Int(
        validate=validate.Range(min=1),
        allow_none=False
    )
    title = fields.Str(
        validate=validate.Length(min=1, max=200),
        allow_none=False
    )
    description = fields.Str(
        validate=validate.Length(max=5000),
        allow_none=True
    )
    due_date = fields.DateTime(
        allow_none=True,
        format='iso'
    )
    status = fields.Str(
        validate=validate.OneOf(['pending', 'in_progress', 'solved']),
        allow_none=False
    )

    @validates('title')
    def validate_title(self, value):
        if value is not None:
            value = value.strip()
            if not value:
                raise ValidationError('Title must be a non-empty string')
        return value

    @validates('due_date')
    def validate_due_date(self, value):
        if value is not None:
            if not isinstance(value, datetime):
                try:
                    datetime.fromisoformat(str(value).replace('Z', '+00:00'))
                except (ValueError, AttributeError):
                    raise ValidationError('Invalid due_date format. Use ISO 8601 format')
        return value
