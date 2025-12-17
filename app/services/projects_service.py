from typing import List, Dict, Optional, Tuple
from app.models.project import Project
from app.repositories.projects_repo import ProjectRepository
from app.repositories.users_repo import UserRepository
from app.utils.validators import (
    validate_required_fields,
    validate_string_field,
    validate_optional_string_field,
    validate_integer_field,
    validate_boolean_field,
    validate_entity_exists,
    ValidationError
)


class ProjectService:

    def __init__(self):
        self.repo = ProjectRepository()
        self.user_repo = UserRepository()

    def get_all_projects(self, include_inactive: bool = True, page: Optional[int] = None, per_page: Optional[int] = None) -> Dict:
        if page is not None and per_page is not None:
            paginated_data = self.repo.get_all_paginated(page=page, per_page=per_page)
            projects = paginated_data['items']
            if not include_inactive:
                projects = [p for p in projects if p.is_active]
            return {
                'projects': [project.to_dict() for project in projects],
                'total': paginated_data['total'],
                'page': paginated_data['page'],
                'per_page': paginated_data['per_page'],
                'pages': paginated_data['pages'],
                'has_next': paginated_data['has_next'],
                'has_prev': paginated_data['has_prev']
            }
        else:
            projects = self.repo.get_all()
            if not include_inactive:
                projects = [p for p in projects if p.is_active]
            return {'projects': [project.to_dict() for project in projects]}

    def get_project_by_id(self, project_id: int) -> Tuple[Optional[Dict], Optional[str]]:
        project = self.repo.get_by_id(project_id)
        if not project:
            return None, 'Project not found'
        return project.to_dict(), None

    def create_project(self, data: Dict, created_by: int) -> Tuple[Optional[Dict], Optional[str], int]:
        try:
            name = data['name'].strip()
            description = data.get('description')
            manager_id = data['manager_id']

            manager = self.user_repo.get_by_id(manager_id)
            if not manager:
                return None, 'Manager not found', 404

            project = self.repo.create(
                name=name,
                manager_id=manager_id,
                created_by=created_by,
                description=description
            )
            return project.to_dict(), None, 201

        except Exception as e:
            return None, str(e), 400

    def update_project(self, project_id: int, data: Dict, updated_by: int) -> Tuple[Optional[Dict], Optional[str], int]:
        try:
            project = self.repo.get_by_id(project_id)
            if not project:
                return None, 'Project not found', 404

            name = None
            if 'name' in data:
                name = data['name'].strip()

            description = None
            if 'description' in data:
                description = data['description']

            manager_id = None
            if 'manager_id' in data:
                manager_id = data['manager_id']
                manager = self.user_repo.get_by_id(manager_id)
                if not manager:
                    return None, 'Manager not found', 404

            is_active = None
            if 'is_active' in data:
                is_active = data['is_active']

            updated_project = self.repo.update(
                project=project,
                name=name,
                description=description,
                manager_id=manager_id,
                is_active=is_active,
                updated_by=updated_by
            )
            return updated_project.to_dict(), None, 200

        except Exception as e:
            return None, str(e), 400

    def delete_project(self, project_id: int) -> Tuple[Optional[str], Optional[str], int]:
        project = self.repo.get_by_id(project_id)
        if not project:
            return None, 'Project not found', 404

        self.repo.delete(project)
        return 'Project deleted successfully', None, 200

    def validate_project_exists(self, project_id: int) -> bool:
        return self.repo.get_by_id(project_id) is not None
