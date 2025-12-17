from typing import List, Dict, Optional, Tuple
from datetime import datetime
from app.models.task import Task
from app.models.user import UserType
from app.repositories.tasks_repo import TaskRepository
from app.repositories.projects_repo import ProjectRepository
from app.repositories.users_repo import UserRepository
from app.services.users_service import UserService
from app.utils.validators import (
    validate_required_fields,
    validate_string_field,
    validate_optional_string_field,
    validate_integer_field,
    validate_datetime_field,
    validate_entity_exists,
    ValidationError
)


class TaskService:

    def __init__(self):
        self.repo = TaskRepository()
        self.project_repo = ProjectRepository()
        self.user_repo = UserRepository()
        self.user_service = UserService()

    def get_tasks_by_project(self, project_id: int, page: Optional[int] = None, per_page: Optional[int] = None) -> Tuple[Optional[Dict], Optional[str], int]:
        project = self.project_repo.get_by_id(project_id)
        if not project:
            return None, 'Project not found', 404

        if page is not None and per_page is not None:
            paginated_data = self.repo.get_all_by_project_paginated(project_id, page=page, per_page=per_page)
            return {
                'tasks': [task.to_dict() for task in paginated_data['items']],
                'total': paginated_data['total'],
                'page': paginated_data['page'],
                'per_page': paginated_data['per_page'],
                'pages': paginated_data['pages'],
                'has_next': paginated_data['has_next'],
                'has_prev': paginated_data['has_prev']
            }, None, 200
        else:
            tasks = self.repo.get_all_by_project(project_id)
            return {'tasks': [task.to_dict() for task in tasks]}, None, 200

    def get_task_by_id(self, project_id: int, task_id: int) -> Tuple[Optional[Dict], Optional[str], int]:
        project = self.project_repo.get_by_id(project_id)
        if not project:
            return None, 'Project not found', 404

        task = self.repo.get_by_id(task_id)
        if not task:
            return None, 'Task not found', 404

        if task.project_id != project_id:
            return None, 'Task does not belong to this project', 404

        return task.to_dict(), None, 200

    def create_task(self, project_id: int, data: Dict, created_by: int) -> Tuple[Optional[Dict], Optional[str], int]:
        try:
            project = self.project_repo.get_by_id(project_id)
            if not project:
                return None, 'Project not found', 404

            title = data['title'].strip()
            responsible_id = data['responsible_id']
            description = data.get('description')
            due_date = data.get('due_date')

            responsible = self.user_repo.get_by_id(responsible_id)
            if not responsible:
                return None, 'Responsible user not found', 404

            responsible_type = self.user_service.get_user_type(responsible_id)
            if responsible_type != UserType.MANAGER:
                return None, 'Responsible user must be a manager', 400

            task = self.repo.create(
                project_id=project_id,
                responsible_id=responsible_id,
                title=title,
                description=description,
                due_date=due_date,
                created_by=created_by
            )
            return task.to_dict(), None, 201

        except Exception as e:
            return None, str(e), 400

    def update_task(self, task_id: int, data: Dict, updated_by: int) -> Tuple[Optional[Dict], Optional[str], int]:
        try:
            task = self.repo.get_by_id(task_id)
            if not task:
                return None, 'Task not found', 404

            title = None
            if 'title' in data:
                title = data['title'].strip()

            description = None
            if 'description' in data:
                description = data['description']

            responsible_id = None
            if 'responsible_id' in data:
                responsible_id = data['responsible_id']
                responsible = self.user_repo.get_by_id(responsible_id)
                if not responsible:
                    return None, 'Responsible user not found', 404

            due_date = None
            if 'due_date' in data:
                due_date = data['due_date']

            status = None
            if 'status' in data:
                from app.models.task import TaskStatus
                try:
                    status = TaskStatus(data['status'])
                except ValueError:
                    return None, 'Invalid status. Must be "pending", "in_progress", or "solved"', 400

            updated_task = self.repo.update(
                task=task,
                title=title,
                description=description,
                due_date=due_date,
                responsible_id=responsible_id,
                status=status,
                updated_by=updated_by
            )
            return updated_task.to_dict(), None, 200

        except Exception as e:
            return None, str(e), 400

    def delete_task(self, task_id: int) -> Tuple[Optional[str], Optional[str], int]:
        task = self.repo.get_by_id(task_id)
        if not task:
            return None, 'Task not found', 404

        self.repo.delete(task)
        return 'Task deleted successfully', None, 200
