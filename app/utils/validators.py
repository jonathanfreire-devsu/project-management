from typing import Optional
from datetime import datetime
import re


class ValidationError(Exception):
    pass


EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
USERNAME_REGEX = re.compile(r'^[a-zA-Z0-9_-]+$')

def validate_required_fields(data: dict, required_fields: list) -> None:
    if not data:
        raise ValidationError('No data provided')

    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        raise ValidationError(f"Missing required fields: {', '.join(missing_fields)}")


def validate_string_field(
    value: any,
    field_name: str,
    min_length: int = 1,
    max_length: Optional[int] = None,
    allow_empty: bool = False
) -> str:
    if not isinstance(value, str):
        raise ValidationError(f'{field_name} must be a string')

    stripped_value = value.strip()

    if not allow_empty and not stripped_value:
        raise ValidationError(f'{field_name} must be a non-empty string')

    if len(stripped_value) < min_length:
        raise ValidationError(f'{field_name} must be at least {min_length} characters')

    if max_length and len(stripped_value) > max_length:
        raise ValidationError(f'{field_name} must not exceed {max_length} characters')

    return stripped_value


def validate_optional_string_field(
    value: any,
    field_name: str,
    max_length: Optional[int] = None
) -> Optional[str]:
    if value is None:
        return None

    if not isinstance(value, str):
        raise ValidationError(f'{field_name} must be a string')

    if max_length and len(value) > max_length:
        raise ValidationError(f'{field_name} must not exceed {max_length} characters')

    return value


def validate_integer_field(
    value: any,
    field_name: str,
    min_value: Optional[int] = None,
    max_value: Optional[int] = None
) -> int:
    if not isinstance(value, int):
        raise ValidationError(f'{field_name} must be an integer')

    if min_value is not None and value < min_value:
        raise ValidationError(f'{field_name} must be at least {min_value}')

    if max_value is not None and value > max_value:
        raise ValidationError(f'{field_name} must not exceed {max_value}')

    return value


def validate_boolean_field(value: any, field_name: str) -> bool:
    if not isinstance(value, bool):
        raise ValidationError(f'{field_name} must be a boolean')

    return value


def validate_datetime_field(value: any, field_name: str) -> datetime:
    if not value:
        raise ValidationError(f'{field_name} cannot be empty')

    try:
        return datetime.fromisoformat(value.replace('Z', '+00:00'))
    except (ValueError, AttributeError):
        raise ValidationError(f'Invalid {field_name} format. Use ISO 8601 format')


def validate_entity_exists(
    entity: any,
    entity_name: str,
    entity_id: Optional[int] = None
) -> None:
    if entity is None:
        if entity_id is not None:
            raise ValidationError(f'{entity_name} with ID {entity_id} not found')
        else:
            raise ValidationError(f'{entity_name} not found')


def validate_email(email: str) -> str:
    if not isinstance(email, str) or not email.strip():
        raise ValidationError('Email must be a non-empty string')

    email = email.strip().lower()

    if len(email) > 120:
        raise ValidationError('Email must not exceed 120 characters')

    if not EMAIL_REGEX.match(email):
        raise ValidationError('Invalid email format')

    return email


def validate_username(username: str) -> str:
    if not isinstance(username, str) or not username.strip():
        raise ValidationError('Username must be a non-empty string')

    username = username.strip()

    if len(username) < 3:
        raise ValidationError('Username must be at least 3 characters')

    if len(username) > 50:
        raise ValidationError('Username must not exceed 50 characters')

    if not USERNAME_REGEX.match(username):
        raise ValidationError('Username can only contain letters, numbers, underscores, and hyphens')

    return username
