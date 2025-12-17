from flask import Blueprint, request, jsonify, current_app
from flask.views import MethodView
from marshmallow import ValidationError as MarshmallowValidationError
from app.services.projects_service import ProjectService
from app.utils.decorators import manager_required
from app.schemas.project_schema import ProjectCreateSchema, ProjectUpdateSchema
from app.extensions import cache

projects_bp = Blueprint('projects', __name__, url_prefix='/projects')

def get_project_service():
    if not hasattr(current_app, 'project_service'):
        current_app.project_service = ProjectService()
    return current_app.project_service


class ProjectListView(MethodView):
    def get(self):
        project_service = get_project_service()

        include_inactive = request.args.get('include_inactive', 'true').lower() == 'true'
        page = request.args.get('page', type=int)
        per_page = request.args.get('per_page', default=50, type=int)

        cache_key = f'projects_list_inactive_{include_inactive}_page_{page}_per_page_{per_page}'

        cached_data = cache.get(cache_key)
        if cached_data:
            return jsonify(cached_data), 200

        projects_data = project_service.get_all_projects(
            include_inactive=include_inactive,
            page=page,
            per_page=per_page
        )

        cache.set(cache_key, projects_data, timeout=60)

        return jsonify(projects_data), 200

    @manager_required
    def post(self):
        project_service = get_project_service()
        data = request.get_json()
        user_id = int(request.headers.get('X-User-ID'))

        schema = ProjectCreateSchema()
        try:
            validated_data = schema.load(data)
        except MarshmallowValidationError as err:
            return jsonify({'error': err.messages}), 400

        project, error, status = project_service.create_project(validated_data, user_id)

        if error:
            return jsonify({'error': error}), status

        cache.clear()

        return jsonify(project), status


class ProjectDetailView(MethodView):

    def get(self, project_id):
        project_service = get_project_service()

        cache_key = f'project_{project_id}'

        cached_data = cache.get(cache_key)
        if cached_data:
            return jsonify(cached_data), 200

        project, error = project_service.get_project_by_id(project_id)

        if error:
            return jsonify({'error': error}), 404

        cache.set(cache_key, project, timeout=60)

        return jsonify(project), 200

    @manager_required
    def put(self, project_id):
        project_service = get_project_service()
        data = request.get_json()
        updated_by = int(request.headers.get('X-User-ID'))

        schema = ProjectUpdateSchema()
        try:
            validated_data = schema.load(data)
        except MarshmallowValidationError as err:
            return jsonify({'error': err.messages}), 400

        project, error, status = project_service.update_project(project_id, validated_data, updated_by)

        if error:
            return jsonify({'error': error}), status

        cache.delete(f'project_{project_id}')
        cache.clear()

        return jsonify(project), status

    @manager_required
    def delete(self, project_id):
        project_service = get_project_service()
        message, error, status = project_service.delete_project(project_id)

        if error:
            return jsonify({'error': error}), status

        cache.delete(f'project_{project_id}')
        cache.clear()

        return jsonify({'message': message}), status

projects_bp.add_url_rule('', view_func=ProjectListView.as_view('project_list'))
projects_bp.add_url_rule('/<int:project_id>', view_func=ProjectDetailView.as_view('project_detail'))
