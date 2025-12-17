from marshmallow import Schema, fields, validate, validates, ValidationError, validates_schema
import re

EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
USERNAME_REGEX = re.compile(r'^[a-zA-Z0-9_-]+$')


class UserCreateSchema(Schema):
    username = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=50),
        error_messages={'required': 'Username is required'}
    )
    email = fields.Email(
        required=True,
        validate=validate.Length(max=120),
        error_messages={'required': 'Email is required'}
    )
    name = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=100),
        error_messages={'required': 'Name is required'}
    )
    age = fields.Int(
        required=True,
        validate=validate.Range(min=18, max=120),
        error_messages={'required': 'Age is required'}
    )
    user_type = fields.Str(
        required=True,
        validate=validate.OneOf(['manager', 'employee']),
        error_messages={'required': 'User type is required'}
    )

    @validates('username')
    def validate_username(self, value):
        value = value.strip()
        if not USERNAME_REGEX.match(value):
            raise ValidationError('Username can only contain letters, numbers, underscores, and hyphens')
        return value

    @validates('email')
    def validate_email_format(self, value):
        value = value.strip().lower()
        if not EMAIL_REGEX.match(value):
            raise ValidationError('Invalid email format')
        return value

    @validates('name')
    def validate_name(self, value):
        value = value.strip()
        if not value:
            raise ValidationError('Name must be a non-empty string')
        return value


class UserUpdateSchema(Schema):
    username = fields.Str(
        validate=validate.Length(min=3, max=50),
        allow_none=False
    )
    email = fields.Email(
        validate=validate.Length(max=120),
        allow_none=False
    )
    name = fields.Str(
        validate=validate.Length(min=1, max=100),
        allow_none=False
    )
    age = fields.Int(
        validate=validate.Range(min=18, max=120),
        allow_none=False
    )
    user_type = fields.Str(
        validate=validate.OneOf(['manager', 'employee']),
        allow_none=False
    )

    @validates('username')
    def validate_username(self, value):
        if value is not None:
            value = value.strip()
            if not USERNAME_REGEX.match(value):
                raise ValidationError('Username can only contain letters, numbers, underscores, and hyphens')
        return value

    @validates('email')
    def validate_email_format(self, value):
        if value is not None:
            value = value.strip().lower()
            if not EMAIL_REGEX.match(value):
                raise ValidationError('Invalid email format')
        return value

    @validates('name')
    def validate_name(self, value):
        if value is not None:
            value = value.strip()
            if not value:
                raise ValidationError('Name must be a non-empty string')
        return value
