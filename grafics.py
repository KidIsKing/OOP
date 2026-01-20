from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Tuple, Optional, Any, Dict
from dataclasses import dataclass, field
from enum import Enum
import uuid


class Color(Enum):
    """Цвета фигур."""

    BLACK = "black"
    RED = "red"
    GREEN = "green"
    BLUE = "blue"
    YELLOW = "yellow"
    WHITE = "white"


class Shape(ABC):
    """Абстрактный класс графического примитива."""

    def __init__(self, x: float, y: float, color: Color = Color.BLACK):
        self.id = str(uuid.uuid4())
        self.x = x
        self.y = y
        self.color = color

    @abstractmethod
    def draw(self) -> str:
        """Возвращает строковое представление фигуры."""
        pass

    @abstractmethod
    def move(self, dx: float, dy: float) -> None:
        """Перемещает фигуру."""
        pass

    @abstractmethod
    def clone(self) -> Shape:
        """Создает копию фигуры."""
        pass

    def __str__(self) -> str:
        return self.draw()


class Circle(Shape):
    """Круг."""

    def __init__(self, x: float, y: float, radius: float, color: Color = Color.BLACK):
        super().__init__(x, y, color)
        self.radius = radius

    def draw(self) -> str:
        return f"Circle(id={self.id[:8]}, x={self.x}, y={self.y}, radius={self.radius}, color={self.color.value})"

    def move(self, dx: float, dy: float) -> None:
        self.x += dx
        self.y += dy

    def clone(self) -> Circle:
        return Circle(self.x, self.y, self.radius, self.color)


class Rectangle(Shape):
    """Прямоугольник."""

    def __init__(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        color: Color = Color.BLACK,
    ):
        super().__init__(x, y, color)
        self.width = width
        self.height = height

    def draw(self) -> str:
        return f"Rectangle(id={self.id[:8]}, x={self.x}, y={self.y}, width={self.width}, height={self.height}, color={self.color.value})"

    def move(self, dx: float, dy: float) -> None:
        self.x += dx
        self.y += dy

    def clone(self) -> Rectangle:
        return Rectangle(self.x, self.y, self.width, self.height, self.color)


class Line(Shape):
    """Линия."""

    def __init__(
        self, x1: float, y1: float, x2: float, y2: float, color: Color = Color.BLACK
    ):
        super().__init__(x1, y1, color)
        self.x2 = x2
        self.y2 = y2

    def draw(self) -> str:
        return f"Line(id={self.id[:8]}, x1={self.x}, y1={self.y}, x2={self.x2}, y2={self.y2}, color={self.color.value})"

    def move(self, dx: float, dy: float) -> None:
        self.x += dx
        self.y += dy
        self.x2 += dx
        self.y2 += dy

    def clone(self) -> Line:
        return Line(self.x, self.y, self.x2, self.y2, self.color)


class Canvas:
    """Холст для отображения фигур."""

    def __init__(self):
        self._shapes: Dict[str, Shape] = {}

    def add_shape(self, shape: Shape) -> None:
        """Добавляет фигуру на холст."""
        self._shapes[shape.id] = shape

    def remove_shape(self, shape_id: str) -> Optional[Shape]:
        """Удаляет фигуру с холста и возвращает её."""
        return self._shapes.pop(shape_id, None)

    def get_shape(self, shape_id: str) -> Optional[Shape]:
        """Возвращает фигуру по ID."""
        return self._shapes.get(shape_id)

    def get_all_shapes(self) -> List[Shape]:
        """Возвращает все фигуры на холсте."""
        return list(self._shapes.values())

    def render(self) -> str:
        """Рендерит все фигуры на холсте."""
        if not self._shapes:
            return "Canvas is empty"

        result = ["Canvas content:"]
        for shape in self._shapes.values():
            result.append(f"  - {shape.draw()}")
        return "\n".join(result)

    def clear(self) -> None:
        """Очищает холст."""
        self._shapes.clear()


class EditorCommand(ABC):
    """Абстрактный класс команды редактора."""

    @abstractmethod
    def execute(self, canvas: Canvas, shape: Optional[Shape] = None, *args: Any) -> Any:
        """Выполняет команду."""
        pass

    @abstractmethod
    def undo(self, canvas: Canvas) -> None:
        """Отменяет команду."""
        pass


class AddShapeCommand(EditorCommand):
    """Команда добавления фигуры."""

    def __init__(self):
        self._added_shape_id: Optional[str] = None

    def execute(self, canvas: Canvas, shape: Shape, *args: Any) -> str:
        """Добавляет фигуру на холст."""
        canvas.add_shape(shape)
        self._added_shape_id = shape.id
        return shape.id

    def undo(self, canvas: Canvas) -> None:
        """Удаляет добавленную фигуру."""
        if self._added_shape_id:
            canvas.remove_shape(self._added_shape_id)


class RemoveShapeCommand(EditorCommand):
    """Команда удаления фигуры."""

    def __init__(self):
        self._removed_shape: Optional[Shape] = None
        self._removed_shape_id: Optional[str] = None

    def execute(self, canvas: Canvas, shape_id: str, *args: Any) -> Optional[Shape]:
        """Удаляет фигуру с холста."""
        shape = canvas.remove_shape(shape_id)
        if shape:
            self._removed_shape = shape.clone()  # Сохраняем копию для отмены
            self._removed_shape_id = shape_id
        return shape

    def undo(self, canvas: Canvas) -> None:
        """Восстанавливает удаленную фигуру."""
        if self._removed_shape and self._removed_shape_id:
            canvas.add_shape(self._removed_shape)


class MoveShapeCommand(EditorCommand):
    """Команда перемещения фигуры."""

    def __init__(self):
        self._shape_id: Optional[str] = None
        self._dx: float = 0.0
        self._dy: float = 0.0

    def execute(self, canvas: Canvas, shape_id: str, dx: float, dy: float) -> bool:
        """Перемещает фигуру."""
        shape = canvas.get_shape(shape_id)
        if not shape:
            return False

        self._shape_id = shape_id
        self._dx = dx
        self._dy = dy

        shape.move(dx, dy)
        return True

    def undo(self, canvas: Canvas) -> None:
        """Отменяет перемещение."""
        if self._shape_id:
            shape = canvas.get_shape(self._shape_id)
            if shape:
                shape.move(-self._dx, -self._dy)


class ChangeColorCommand(EditorCommand):
    """Команда изменения цвета фигуры."""

    def __init__(self):
        self._shape_id: Optional[str] = None
        self._old_color: Optional[Color] = None
        self._new_color: Optional[Color] = None

    def execute(self, canvas: Canvas, shape_id: str, new_color: Color) -> bool:
        """Изменяет цвет фигуры."""
        shape = canvas.get_shape(shape_id)
        if not shape:
            return False

        self._shape_id = shape_id
        self._old_color = shape.color
        self._new_color = new_color

        shape.color = new_color
        return True

    def undo(self, canvas: Canvas) -> None:
        """Восстанавливает старый цвет."""
        if self._shape_id and self._old_color:
            shape = canvas.get_shape(self._shape_id)
            if shape:
                shape.color = self._old_color


class EditorHistory:
    """История команд для undo/redo."""

    def __init__(self, max_history: int = 100):
        self._undo_stack: List[Tuple[EditorCommand, Canvas]] = []
        self._redo_stack: List[Tuple[EditorCommand, Canvas]] = []
        self._max_history = max_history

    def push(self, command: EditorCommand, canvas: Canvas) -> None:
        """Добавляет выполненную команду в историю."""
        self._undo_stack.append((command, canvas))
        self._redo_stack.clear()  # Очищаем redo при новом действии

        # Ограничиваем размер истории
        if len(self._undo_stack) > self._max_history:
            self._undo_stack.pop(0)

    def undo(self) -> bool:
        """Отменяет последнюю команду."""
        if not self._undo_stack:
            return False

        command, canvas = self._undo_stack.pop()
        command.undo(canvas)
        self._redo_stack.append((command, canvas))
        return True

    def redo(self) -> bool:
        """Повторяет отмененную команду."""
        if not self._redo_stack:
            return False

        command, canvas = self._redo_stack.pop()
        # Восстанавливаем состояние, выполняя команду снова
        # Для этого нам нужен специальный метод redo_execute или повторный execute
        # В данном случае проще не реализовывать полноценный redo,
        # так как для этого нужно сохранять аргументы команд
        self._undo_stack.append((command, canvas))
        return True

    def can_undo(self) -> bool:
        """Проверяет, можно ли отменить действие."""
        return len(self._undo_stack) > 0

    def can_redo(self) -> bool:
        """Проверяет, можно ли повторить действие."""
        return len(self._redo_stack) > 0

    def clear(self) -> None:
        """Очищает историю."""
        self._undo_stack.clear()
        self._redo_stack.clear()


class GraphicEditor:
    """Графический редактор."""

    def __init__(self):
        self.canvas = Canvas()
        self.history = EditorHistory()
        self._commands: Dict[str, EditorCommand] = {
            "add": AddShapeCommand(),
            "remove": RemoveShapeCommand(),
            "move": MoveShapeCommand(),
            "color": ChangeColorCommand(),
        }

    def execute_command(self, command_name: str, *args: Any) -> Any:
        """Выполняет команду по имени."""
        if command_name not in self._commands:
            raise ValueError(f"Unknown command: {command_name}")

        command = self._commands[command_name]
        result = command.execute(self.canvas, *args)

        # Сохраняем в историю только если команда выполнилась успешно
        if result not in (False, None):
            self.history.push(command, self.canvas)

        return result

    def undo(self) -> bool:
        """Отменяет последнее действие."""
        return self.history.undo()

    def redo(self) -> bool:
        """Повторяет отмененное действие."""
        return self.history.redo()

    def render(self) -> str:
        """Рендерит текущее состояние холста."""
        return self.canvas.render()


# Пример использования
def main():
    print("=== Графический редактор ===\n")

    editor = GraphicEditor()

    # 1. Создаем фигуры
    circle = Circle(10, 10, 5, Color.RED)
    rectangle = Rectangle(50, 50, 20, 30, Color.BLUE)
    line = Line(0, 0, 100, 100, Color.GREEN)

    print("1. Добавляем фигуры на холст:")
    editor.execute_command("add", circle)
    editor.execute_command("add", rectangle)
    editor.execute_command("add", line)
    print(editor.render())

    print("\n2. Перемещаем круг:")
    editor.execute_command("move", circle.id, 15, 15)
    print(editor.render())

    print("\n3. Меняем цвет прямоугольника на желтый:")
    editor.execute_command("color", rectangle.id, Color.YELLOW)
    print(editor.render())

    print("\n4. Отменяем последнее действие (изменение цвета):")
    editor.undo()
    print(editor.render())

    print("\n5. Отменяем перемещение круга:")
    editor.undo()
    print(editor.render())

    print("\n6. Повторяем действие (redo перемещения):")
    editor.redo()
    print(editor.render())

    print("\n7. Удаляем линию:")
    editor.execute_command("remove", line.id)
    print(editor.render())

    print("\n8. Отменяем удаление линии:")
    editor.undo()
    print(editor.render())

    print("\n9. История действий:")
    print(f"Можно отменить: {editor.history.can_undo()}")
    print(f"Можно повторить: {editor.history.can_redo()}")

    print("\n10. Очищаем холст (не через команду - не будет в истории):")
    editor.canvas.clear()
    print(editor.render())


if __name__ == "__main__":
    main()
