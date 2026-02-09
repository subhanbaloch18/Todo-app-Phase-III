from sqlmodel import Session, select
from typing import List, Optional
from uuid import UUID
from ..models.task import Task, TaskCreate, TaskUpdate

class TaskService:
    def __init__(self, session: Session):
        self.session = session

    def get_tasks_by_user(self, user_id: UUID) -> List[Task]:
        """Get all tasks for a specific user."""
        statement = select(Task).where(Task.user_id == user_id)
        tasks = self.session.exec(statement).all()
        return tasks

    def get_task_by_id(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """Get a specific task by ID for a specific user."""
        statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
        task = self.session.exec(statement).first()
        return task

    def create_task(self, task_create: TaskCreate, user_id: UUID) -> Task:
        """Create a new task for a specific user."""
        task_data = task_create.dict()
        task_data['user_id'] = user_id
        task = Task(**task_data)
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def update_task(self, task_id: UUID, task_update: TaskUpdate, user_id: UUID) -> Optional[Task]:
        """Update a specific task for a specific user."""
        task = self.get_task_by_id(task_id, user_id)
        if not task:
            return None

        # Update the task with the new values
        update_data = task_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)

        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task

    def delete_task(self, task_id: UUID, user_id: UUID) -> bool:
        """Delete a specific task for a specific user."""
        task = self.get_task_by_id(task_id, user_id)
        if not task:
            return False

        self.session.delete(task)
        self.session.commit()
        return True

    def toggle_task_completion(self, task_id: UUID, user_id: UUID) -> Optional[Task]:
        """Toggle the completion status of a specific task for a specific user."""
        task = self.get_task_by_id(task_id, user_id)
        if not task:
            return None

        task.completed = not task.completed
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        return task