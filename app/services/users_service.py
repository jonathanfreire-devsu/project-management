from typing import List, Dict, Optional, Tuple
from app.models.user import User, UserType
from app.repositories.users_repo import UserRepository
from app.utils.validators import (
    validate_required_fields,
    validate_string_field,
    validate_integer_field,
    validate_email,
    validate_username,
    validate_entity_exists,
    ValidationError
)


class UserService:

    def __init__(self):
        self.repo = UserRepository()

    def get_all_users(self, page: Optional[int] = None, per_page: Optional[int] = None) -> Dict:
        if page is not None and per_page is not None:
            paginated_data = self.repo.get_all_paginated(page=page, per_page=per_page)
            return {
                'users': [user.to_dict() for user in paginated_data['items']],
                'total': paginated_data['total'],
                'page': paginated_data['page'],
                'per_page': paginated_data['per_page'],
                'pages': paginated_data['pages'],
                'has_next': paginated_data['has_next'],
                'has_prev': paginated_data['has_prev']
            }
        else:
            users = self.repo.get_all()
            return {'users': [user.to_dict() for user in users]}

    def get_user_by_id(self, user_id: int) -> Tuple[Optional[Dict], Optional[str]]:
        user = self.repo.get_by_id(user_id)
        if not user:
            return None, 'User not found'
        return user.to_dict(), None

    def create_user(self, data: Dict, created_by: int) -> Tuple[Optional[Dict], Optional[str], int]:
        try:
            # Extract validated data (already validated by Marshmallow)
            username = data['username'].strip()
            email = data['email'].strip().lower()
            name = data['name'].strip()
            age = data['age']
            user_type = UserType(data['user_type'])

            existing_user = self.repo.get_by_username(username)
            if existing_user:
                return None, 'Username already exists', 400

            existing_email = self.repo.get_by_email(email)
            if existing_email:
                return None, 'Email already exists', 400

            # Create user
            user = self.repo.create(
                username=username,
                email=email,
                name=name,
                age=age,
                user_type=user_type,
                created_by=created_by
            )
            return user.to_dict(), None, 201

        except Exception as e:
            return None, str(e), 400

    def update_user(self, user_id: int, data: Dict, updated_by: int) -> Tuple[Optional[Dict], Optional[str], int]:
        try:
            user = self.repo.get_by_id(user_id)
            if not user:
                return None, 'User not found', 404

            # Extract validated data (already validated by Marshmallow)
            username = None
            if 'username' in data:
                username = data['username'].strip()
                existing_user = self.repo.get_by_username(username)
                if existing_user and existing_user.id != user_id:
                    return None, 'Username already exists', 400

            email = None
            if 'email' in data:
                email = data['email'].strip().lower()
                existing_email = self.repo.get_by_email(email)
                if existing_email and existing_email.id != user_id:
                    return None, 'Email already exists', 400

            name = None
            if 'name' in data:
                name = data['name'].strip()

            age = None
            if 'age' in data:
                age = data['age']

            user_type = None
            if 'user_type' in data:
                user_type = UserType(data['user_type'])

            # Update user
            updated_user = self.repo.update(
                user=user,
                username=username,
                email=email,
                name=name,
                age=age,
                user_type=user_type,
                updated_by=updated_by
            )
            return updated_user.to_dict(), None, 200

        except Exception as e:
            return None, str(e), 400

    def delete_user(self, user_id: int) -> Tuple[Optional[str], Optional[str], int]:
        user = self.repo.get_by_id(user_id)
        if not user:
            return None, 'User not found', 404

        self.repo.delete(user)
        return 'User deleted successfully', None, 200

    def validate_user_exists(self, user_id: int) -> bool:
        return self.repo.get_by_id(user_id) is not None

    def get_user_type(self, user_id: int) -> Optional[UserType]:
        user = self.repo.get_by_id(user_id)
        return user.user_type if user else None
