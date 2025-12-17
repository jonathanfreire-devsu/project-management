from flask import Blueprint, request, jsonify, current_app
from flask.views import MethodView
from marshmallow import ValidationError as MarshmallowValidationError
from app.services.users_service import UserService
from app.utils.decorators import manager_required
from app.schemas.user_schema import UserCreateSchema, UserUpdateSchema
from app.extensions import cache

users_bp = Blueprint('users', __name__, url_prefix='/users')

def get_user_service():
    if not hasattr(current_app, 'user_service'):
        current_app.user_service = UserService()
    return current_app.user_service


class UserListView(MethodView):

    def get(self):
        user_service = get_user_service()

        page = request.args.get('page', type=int)
        per_page = request.args.get('per_page', default=50, type=int)

        cache_key = f'users_list_page_{page}_per_page_{per_page}'

        cached_data = cache.get(cache_key)
        if cached_data:
            return jsonify(cached_data), 200

        users_data = user_service.get_all_users(page=page, per_page=per_page)

        cache.set(cache_key, users_data, timeout=60)

        return jsonify(users_data), 200

    @manager_required
    def post(self):
        user_service = get_user_service()
        data = request.get_json()
        user_id = int(request.headers.get('X-User-ID'))

        schema = UserCreateSchema()
        try:
            validated_data = schema.load(data)
        except MarshmallowValidationError as err:
            return jsonify({'error': err.messages}), 400

        user, error, status = user_service.create_user(validated_data, user_id)

        if error:
            return jsonify({'error': error}), status

        cache.clear()

        return jsonify(user), status


class UserDetailView(MethodView):

    def get(self, user_id):
        user_service = get_user_service()

        cache_key = f'user_{user_id}'

        cached_data = cache.get(cache_key)
        if cached_data:
            return jsonify(cached_data), 200

        user, error = user_service.get_user_by_id(user_id)

        if error:
            return jsonify({'error': error}), 404

        cache.set(cache_key, user, timeout=60)

        return jsonify(user), 200

    @manager_required
    def put(self, user_id):
        user_service = get_user_service()
        data = request.get_json()
        updated_by = int(request.headers.get('X-User-ID'))

        schema = UserUpdateSchema()
        try:
            validated_data = schema.load(data)
        except MarshmallowValidationError as err:
            return jsonify({'error': err.messages}), 400

        user, error, status = user_service.update_user(user_id, validated_data, updated_by)

        if error:
            return jsonify({'error': error}), status

        cache.delete(f'user_{user_id}')
        cache.clear()

        return jsonify(user), status

    @manager_required
    def delete(self, user_id):
        user_service = get_user_service()
        message, error, status = user_service.delete_user(user_id)

        if error:
            return jsonify({'error': error}), status

        cache.delete(f'user_{user_id}')
        cache.clear()

        return jsonify({'message': message}), status


users_bp.add_url_rule('', view_func=UserListView.as_view('user_list'))
users_bp.add_url_rule('/<int:user_id>', view_func=UserDetailView.as_view('user_detail'))
