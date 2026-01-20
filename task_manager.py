from datetime import datetime
from typing import Optional, List, Dict, Any
from dataclasses import dataclass, field
from enum import Enum


class TaskStatus(Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    DONE = "done"


@dataclass
class Task:
    id: int
    title: str
    description: str = ""
    status: TaskStatus = TaskStatus.TODO
    assigned_user: Optional[str] = None
    deadline: Optional[datetime] = None
    project_id: int = 0


class TaskCommand:
    def execute(self, task: Task, *args) -> Any:
        pass

    def undo(self, task: Task) -> None:
        pass


class CreateTask(TaskCommand):
    def __init__(self):
        self._previous_state = None

    def execute(
        self, task: Task, title: str, description: str = "", project_id: int = 0
    ) -> Task:
        self._previous_state = None  # Для новой задачи нет предыдущего состояния
        task.title = title
        task.description = description
        task.project_id = project_id
        return task

    def undo(self, task: Task) -> None:
        if self._previous_state:
            task.__dict__.update(self._previous_state)


class ChangeStatus(TaskCommand):
    def __init__(self):
        self._previous_status = None

    def execute(self, task: Task, new_status: TaskStatus) -> TaskStatus:
        self._previous_status = task.status
        task.status = new_status
        return task.status

    def undo(self, task: Task) -> None:
        if self._previous_status:
            task.status = self._previous_status


class AssignUser(TaskCommand):
    def __init__(self):
        self._previous_user = None

    def execute(self, task: Task, user: str) -> str:
        self._previous_user = task.assigned_user
        task.assigned_user = user
        return task.assigned_user

    def undo(self, task: Task) -> None:
        task.assigned_user = self._previous_user


class SetDeadline(TaskCommand):
    def __init__(self):
        self._previous_deadline = None

    def execute(self, task: Task, deadline: datetime) -> datetime:
        self._previous_deadline = task.deadline
        task.deadline = deadline
        return task.deadline

    def undo(self, task: Task) -> None:
        task.deadline = self._previous_deadline


class TaskHistory:
    def __init__(self):
        self._history: List[Dict[str, Any]] = []

    def add_record(self, task_id: int, operation: str, details: str):
        self._history.append(
            {
                "timestamp": datetime.now(),
                "task_id": task_id,
                "operation": operation,
                "details": details,
            }
        )

    def get_task_history(self, task_id: int) -> List[Dict]:
        return [record for record in self._history if record["task_id"] == task_id]


class TaskManager:
    def __init__(self):
        self._tasks: Dict[int, Task] = {}
        self._history = TaskHistory()
        self._commands: Dict[str, TaskCommand] = {}
        self._last_command = None
        self._task_counter = 0

    def register_command(self, name: str, command: TaskCommand):
        self._commands[name] = command

    def _get_next_id(self) -> int:
        self._task_counter += 1
        return self._task_counter

    def create_task(
        self, title: str, description: str = "", project_id: int = 0
    ) -> Task:
        task_id = self._get_next_id()
        task = Task(id=task_id, title=title)

        create_cmd = CreateTask()
        create_cmd.execute(task, title, description, project_id)

        self._tasks[task_id] = task
        self._history.add_record(task_id, "CREATE", f"Created task: {title}")

        return task

    def execute_command(self, command_name: str, task_id: int, *args) -> Any:
        if task_id not in self._tasks:
            raise ValueError(f"Task {task_id} not found")

        task = self._tasks[task_id]

        if command_name not in self._commands:
            raise ValueError(f"Command {command_name} not registered")

        command = self._commands[command_name]
        result = command.execute(task, *args)

        # Сохраняем команду для возможного undo
        self._last_command = (command, task_id)

        # Логируем действие
        details = f"{command_name}: {args}" if args else command_name
        self._history.add_record(task_id, command_name, details)

        return result

    def undo_last(self) -> None:
        if not self._last_command:
            return

        command, task_id = self._last_command
        task = self._tasks[task_id]
        command.undo(task)

        self._history.add_record(task_id, "UNDO", f"Undid last operation")
        self._last_command = None

    def get_task(self, task_id: int) -> Optional[Task]:
        return self._tasks.get(task_id)

    def get_project_tasks(self, project_id: int) -> List[Task]:
        return [task for task in self._tasks.values() if task.project_id == project_id]

    def get_task_history(self, task_id: int) -> List[Dict]:
        return self._history.get_task_history(task_id)


# Пример использования
def main():
    manager = TaskManager()

    # Регистрируем команды
    manager.register_command("CHANGE_STATUS", ChangeStatus())
    manager.register_command("ASSIGN_USER", AssignUser())
    manager.register_command("SET_DEADLINE", SetDeadline())

    # Создаем задачи
    task1 = manager.create_task(
        "Реализовать авторизацию", "Добавить OAuth2 провайдеры", project_id=1
    )

    task2 = manager.create_task("Написать документацию", project_id=1)

    print(f"Создана задача: {task1.title} (ID: {task1.id})")
    print(f"Создана задача: {task2.title} (ID: {task2.id})")

    # Выполняем операции
    manager.execute_command("CHANGE_STATUS", task1.id, TaskStatus.IN_PROGRESS)
    manager.execute_command("ASSIGN_USER", task1.id, "alex@company.com")
    manager.execute_command("SET_DEADLINE", task1.id, datetime(2024, 12, 31))

    print(f"\nПосле операций:")
    print(f"Задача: {task1.title}")
    print(f"Статус: {task1.status.value}")
    print(f"Исполнитель: {task1.assigned_user}")
    print(f"Дедлайн: {task1.deadline}")

    # Отменяем последнюю операцию
    manager.undo_last()
    print(f"\nПосле отмены дедлайна: {task1.deadline}")

    # Получаем историю изменений
    history = manager.get_task_history(task1.id)
    print(f"\nИстория изменений задачи {task1.id}:")
    for record in history:
        print(f"  {record['timestamp']}: {record['operation']} - {record['details']}")

    # Получаем задачи проекта
    project_tasks = manager.get_project_tasks(1)
    print(f"\nЗадачи проекта 1: {[t.title for t in project_tasks]}")


if __name__ == "__main__":
    main()
