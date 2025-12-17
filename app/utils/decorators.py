from functools import wraps
from flask import request, jsonify
from app.models.user import UserType

def manager_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        from app.services.users_service import UserService

        user_id = request.headers.get('X-User-ID')

        if not user_id:
            return jsonify({'error': 'User ID is required in headers (X-User-ID)'}), 401

        try:
            user_id = int(user_id)
        except ValueError:
            return jsonify({'error': 'Invalid User ID format'}), 400

        user_service = UserService()
        user_type = user_service.get_user_type(user_id)

        if not user_type:
            return jsonify({'error': 'User not found'}), 404

        if user_type != UserType.MANAGER:
            return jsonify({'error': 'Access denied. Manager role required'}), 403

        return f(*args, **kwargs)

    return decorated_function
