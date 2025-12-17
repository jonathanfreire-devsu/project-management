from flask import Blueprint, request, jsonify, current_app
from flask.views import MethodView
from marshmallow import ValidationError as MarshmallowValidationError
from app.services.tasks_service import TaskService
from app.utils.decorators import manager_required
from app.schemas.task_schema import TaskCreateSchema, TaskUpdateSchema
from app.extensions import cache

tasks_bp = Blueprint('tasks', __name__)

def get_task_service():
    if not hasattr(current_app, 'task_service'):
        current_app.task_service = TaskService()
    return current_app.task_service


class TaskListView(MethodView):

    def get(self, project_id):
        task_service = get_task_service()

        page = request.args.get('page', type=int)
        per_page = request.args.get('per_page', default=50, type=int)

        cache_key = f'tasks_project_{project_id}_page_{page}_per_page_{per_page}'

        cached_data = cache.get(cache_key)
        if cached_data:
            return jsonify(cached_data), 200

        tasks_data, error, status = task_service.get_tasks_by_project(
            project_id,
            page=page,
            per_page=per_page
        )

        if error:
            return jsonify({'error': error}), status

        cache.set(cache_key, tasks_data, timeout=60)
        return jsonify(tasks_data), status

    @manager_required
    def post(self, project_id):
        task_service = get_task_service()
        data = request.get_json()
        user_id = int(request.headers.get('X-User-ID'))

        schema = TaskCreateSchema()
        try:
            validated_data = schema.load(data)
        except MarshmallowValidationError as err:
            return jsonify({'error': err.messages}), 400

        task, error, status = task_service.create_task(project_id, validated_data, user_id)

        if error:
            return jsonify({'error': error}), status

        cache.clear()
        return jsonify(task), status


class TaskDetailView(MethodView):

    def get(self, project_id, task_id):
        task_service = get_task_service()

        cache_key = f'task_{task_id}_project_{project_id}'

        cached_data = cache.get(cache_key)
        if cached_data:
            return jsonify(cached_data), 200

        task, error, status = task_service.get_task_by_id(project_id, task_id)

        if error:
            return jsonify({'error': error}), status

        cache.set(cache_key, task, timeout=60)

        return jsonify(task), status

    @manager_required
    def put(self, project_id, task_id):
        task_service = get_task_service()
        data = request.get_json()
        user_id = int(request.headers.get('X-User-ID'))

        schema = TaskUpdateSchema()
        try:
            validated_data = schema.load(data)
        except MarshmallowValidationError as err:
            return jsonify({'error': err.messages}), 400

        task, error, status = task_service.update_task(task_id, validated_data, user_id)

        if error:
            return jsonify({'error': error}), status

        cache.delete(f'task_{task_id}_project_{project_id}')
        cache.clear()
        return jsonify(task), status

    @manager_required
    def delete(self, project_id, task_id):
        task_service = get_task_service()
        message, error, status = task_service.delete_task(task_id)

        if error:
            return jsonify({'error': error}), status

        cache.delete(f'task_{task_id}_project_{project_id}')
        cache.clear()
        return jsonify({'message': message}), status


tasks_bp.add_url_rule('/projects/<int:project_id>/tasks', view_func=TaskListView.as_view('task_list'))
tasks_bp.add_url_rule('/projects/<int:project_id>/tasks/<int:task_id>', view_func=TaskDetailView.as_view('task_detail'))
