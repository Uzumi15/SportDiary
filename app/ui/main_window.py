

from __future__ import annotations

import sys
from collections import Counter

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.models import Exercise, Workout, WorkoutExercise
from app.services import ExerciseService, WorkoutService


# ---------------------------------------------------------------------------
# QSS
# ---------------------------------------------------------------------------

STYLESHEET = """
QMainWindow, QWidget {
    background-color: #1e1f22;
    color: #e6e6e6;
    font-size: 13px;
    font-family: "Segoe UI", "Inter", sans-serif;
}

#sidebar {
    background-color: #17181a;
    border-right: 1px solid #2b2d31;
}

#sidebarTitle {
    font-size: 18px;
    font-weight: 600;
    color: #8ab4f8;
    padding: 8px 0;
}

#sidebarButton {
    background-color: transparent;
    color: #c7c7c7;
    border: none;
    border-radius: 8px;
    padding: 10px 14px;
    text-align: left;
    font-size: 14px;
}

#sidebarButton:hover {
    background-color: #2b2d31;
    color: #ffffff;
}

#sidebarButton:checked {
    background-color: #3a3d44;
    color: #ffffff;
    font-weight: 600;
}

QLineEdit, QPlainTextEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background-color: #2b2d31;
    border: 1px solid #3a3d44;
    border-radius: 6px;
    padding: 6px 8px;
    color: #e6e6e6;
}

QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus,
QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #8ab4f8;
}

QPushButton {
    background-color: #3a3d44;
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
}

QPushButton:hover {
    background-color: #4a4e57;
}

QPushButton:pressed {
    background-color: #2b2d31;
}

#dangerButton {
    background-color: #5c2b2b;
}

#dangerButton:hover {
    background-color: #7a3a3a;
}

QTableWidget {
    background-color: #232428;
    border: 1px solid #2b2d31;
    border-radius: 8px;
    gridline-color: #2b2d31;
    selection-background-color: #3a3d44;
}

QHeaderView::section {
    background-color: #17181a;
    color: #c7c7c7;
    border: none;
    padding: 8px;
    font-weight: 600;
}

#statTitle {
    color: #8a8f98;
    font-size: 12px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

#statValue {
    font-size: 22px;
    font-weight: 600;
    color: #ffffff;
}

QStatusBar {
    background-color: #17181a;
    color: #8a8f98;
    border-top: 1px solid #2b2d31;
}
"""


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

class Sidebar(QWidget):
    """Боковое меню с кнопками навигации."""

    page_changed = Signal(int)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(220)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 24, 12, 24)
        layout.setSpacing(8)

        title = QLabel("SportDiary")
        title.setObjectName("sidebarTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        layout.addSpacing(16)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

        self._buttons: list[QPushButton] = []
        for index, text in enumerate(
            ("Тренировки", "Упражнения", "История", "Статистика")
        ):
            button = QPushButton(text)
            button.setObjectName("sidebarButton")
            button.setCheckable(True)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.clicked.connect(
                lambda _checked, i=index: self.page_changed.emit(i)
            )
            self._group.addButton(button, index)
            self._buttons.append(button)
            layout.addWidget(button)

        layout.addStretch(1)
        self._buttons[0].setChecked(True)

    def set_current(self, index: int) -> None:
        if 0 <= index < len(self._buttons):
            self._buttons[index].setChecked(True)


# ---------------------------------------------------------------------------
# Диалоги
# ---------------------------------------------------------------------------

class WorkoutDialog(QDialog):
    """Диалог создания/редактирования тренировки."""

    def __init__(
        self,
        parent: QWidget | None = None,
        workout: Workout | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(
            "Редактировать тренировку" if workout else "Новая тренировка"
        )
        self.setMinimumWidth(420)

        self._title = QLineEdit(workout.title if workout else "")
        self._date = QLineEdit(workout.date if workout else "")
        self._date.setPlaceholderText("YYYY-MM-DD")
        self._notes = QPlainTextEdit(workout.notes if workout else "")
        self._notes.setFixedHeight(80)

        form = QFormLayout()
        form.addRow("Название:", self._title)
        form.addRow("Дата:", self._date)
        form.addRow("Заметки:", self._notes)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def values(self) -> tuple[str, str, str]:
        return (
            self._title.text(),
            self._date.text(),
            self._notes.toPlainText(),
        )


class ExerciseDialog(QDialog):
    """Диалог создания/редактирования упражнения."""

    def __init__(
        self,
        parent: QWidget | None = None,
        exercise: Exercise | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(
            "Редактировать упражнение" if exercise else "Новое упражнение"
        )
        self.setMinimumWidth(420)

        self._name = QLineEdit(exercise.name if exercise else "")
        self._category = QLineEdit(exercise.category if exercise else "")
        self._description = QPlainTextEdit(
            exercise.description if exercise else ""
        )
        self._description.setFixedHeight(80)

        form = QFormLayout()
        form.addRow("Название:", self._name)
        form.addRow("Категория:", self._category)
        form.addRow("Описание:", self._description)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def values(self) -> tuple[str, str, str]:
        return (
            self._name.text(),
            self._category.text(),
            self._description.toPlainText(),
        )


class WorkoutExerciseDialog(QDialog):
    """Диалог добавления упражнения в тренировку."""

    def __init__(
        self,
        exercises: list[Exercise],
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Добавить упражнение")
        self.setMinimumWidth(420)

        self._exercise = QComboBox()
        for exercise in exercises:
            self._exercise.addItem(
                f"{exercise.name} ({exercise.category})", exercise.id
            )

        self._sets = QSpinBox()
        self._sets.setRange(1, 100)
        self._reps = QSpinBox()
        self._reps.setRange(1, 1000)
        self._duration = QSpinBox()
        self._duration.setRange(0, 36000)
        self._duration.setSpecialValueText("—")
        self._weight = QDoubleSpinBox()
        self._weight.setRange(0.0, 1000.0)
        self._weight.setDecimals(2)
        self._weight.setSuffix(" кг")

        form = QFormLayout()
        form.addRow("Упражнение:", self._exercise)
        form.addRow("Подходы:", self._sets)
        form.addRow("Повторения:", self._reps)
        form.addRow("Длительность, с:", self._duration)
        form.addRow("Вес:", self._weight)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def values(self) -> WorkoutExercise:
        duration = self._duration.value()
        return WorkoutExercise(
            workout_id=0,
            exercise_id=self._exercise.currentData(),
            sets=self._sets.value(),
            reps=self._reps.value(),
            duration=duration if duration > 0 else None,
            weight=self._weight.value() or None,
        )


# ---------------------------------------------------------------------------
# Страницы
# ---------------------------------------------------------------------------

class ExercisesPage(QWidget):
    """Каталог упражнений."""

    def __init__(
        self,
        service: ExerciseService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._service = service
        self._exercises: list[Exercise] = []

        toolbar = QHBoxLayout()
        self._search = QLineEdit()
        self._search.setPlaceholderText("Поиск по названию, категории…")
        self._search.textChanged.connect(self._apply_filter)
        toolbar.addWidget(self._search, 1)

        add_button = QPushButton("Добавить")
        add_button.clicked.connect(self._create)
        toolbar.addWidget(add_button)

        edit_button = QPushButton("Редактировать")
        edit_button.clicked.connect(self._edit)
        toolbar.addWidget(edit_button)

        delete_button = QPushButton("Удалить")
        delete_button.setObjectName("dangerButton")
        delete_button.clicked.connect(self._delete)
        toolbar.addWidget(delete_button)

        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(
            ["Название", "Категория", "Описание"]
        )
        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self._table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self._table.verticalHeader().setVisible(False)
        self._table.doubleClicked.connect(self._edit)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.addLayout(toolbar)
        layout.addWidget(self._table)

        self.reload()

    def reload(self) -> None:
        self._exercises = self._service.get_all_exercises()
        self._apply_filter()

    def _apply_filter(self) -> None:
        query = self._search.text().strip()
        rows = (
            self._service.search_exercises(query)
            if query
            else self._exercises
        )
        self._table.setRowCount(len(rows))
        for row, exercise in enumerate(rows):
            self._table.setItem(row, 0, QTableWidgetItem(exercise.name))
            self._table.setItem(row, 1, QTableWidgetItem(exercise.category))
            self._table.setItem(
                row, 2, QTableWidgetItem(exercise.description)
            )
            self._table.item(row, 0).setData(
                Qt.ItemDataRole.UserRole, exercise.id
            )

    def _selected_id(self) -> int | None:
        row = self._table.currentRow()
        if row < 0:
            return None
        item = self._table.item(row, 0)
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _create(self) -> None:
        dialog = ExerciseDialog(self)
        if dialog.exec():
            name, category, description = dialog.values()
            try:
                self._service.create_exercise(name, category, description)
            except ValueError as error:
                QMessageBox.warning(self, "Ошибка", str(error))
                return
            self.reload()

    def _edit(self) -> None:
        exercise_id = self._selected_id()
        if exercise_id is None:
            QMessageBox.information(self, "Выбор", "Выберите упражнение.")
            return
        exercise = self._service.get_exercise(exercise_id)
        dialog = ExerciseDialog(self, exercise=exercise)
        if dialog.exec():
            name, category, description = dialog.values()
            try:
                self._service.update_exercise(
                    exercise_id, name, category, description
                )
            except ValueError as error:
                QMessageBox.warning(self, "Ошибка", str(error))
                return
            self.reload()

    def _delete(self) -> None:
        exercise_id = self._selected_id()
        if exercise_id is None:
            QMessageBox.information(self, "Выбор", "Выберите упражнение.")
            return
        answer = QMessageBox.question(
            self, "Удаление", "Удалить упражнение?"
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self._service.delete_exercise(exercise_id)
        except ValueError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return
        self.reload()


class WorkoutsPage(QWidget):
    """Список тренировок и управление ими."""

    def __init__(
        self,
        workout_service: WorkoutService,
        exercise_service: ExerciseService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._workouts_service = workout_service
        self._exercises_service = exercise_service
        self._workouts: list[Workout] = []

        toolbar = QHBoxLayout()
        self._search = QLineEdit()
        self._search.setPlaceholderText("Поиск по названию и заметкам…")
        self._search.textChanged.connect(self._apply_filter)
        toolbar.addWidget(self._search, 1)

        add_button = QPushButton("Добавить")
        add_button.clicked.connect(self._create)
        toolbar.addWidget(add_button)

        edit_button = QPushButton("Редактировать")
        edit_button.clicked.connect(self._edit)
        toolbar.addWidget(edit_button)

        delete_button = QPushButton("Удалить")
        delete_button.setObjectName("dangerButton")
        delete_button.clicked.connect(self._delete)
        toolbar.addWidget(delete_button)

        add_exercise_button = QPushButton("+ Упражнение")
        add_exercise_button.clicked.connect(self._add_exercise)
        toolbar.addWidget(add_exercise_button)

        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(
            ["Название", "Дата", "Заметки"]
        )
        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self._table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self._table.verticalHeader().setVisible(False)
        self._table.doubleClicked.connect(self._edit)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.addLayout(toolbar)
        layout.addWidget(self._table)

        self.reload()

    def reload(self) -> None:
        self._workouts = self._workouts_service.get_all_workouts()
        self._apply_filter()

    def _apply_filter(self) -> None:
        query = self._search.text().strip()
        rows = (
            self._workouts_service.search_workouts(query)
            if query
            else self._workouts
        )
        self._table.setRowCount(len(rows))
        for row, workout in enumerate(rows):
            self._table.setItem(row, 0, QTableWidgetItem(workout.title))
            self._table.setItem(row, 1, QTableWidgetItem(workout.date))
            self._table.setItem(row, 2, QTableWidgetItem(workout.notes))
            self._table.item(row, 0).setData(
                Qt.ItemDataRole.UserRole, workout.id
            )

    def _selected_id(self) -> int | None:
        row = self._table.currentRow()
        if row < 0:
            return None
        item = self._table.item(row, 0)
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def _create(self) -> None:
        dialog = WorkoutDialog(self)
        if dialog.exec():
            title, workout_date, notes = dialog.values()
            try:
                self._workouts_service.create_workout(
                    title, workout_date, notes
                )
            except ValueError as error:
                QMessageBox.warning(self, "Ошибка", str(error))
                return
            self.reload()

    def _edit(self) -> None:
        workout_id = self._selected_id()
        if workout_id is None:
            QMessageBox.information(self, "Выбор", "Выберите тренировку.")
            return
        workout = self._workouts_service.get_workout(workout_id)
        dialog = WorkoutDialog(self, workout=workout)
        if dialog.exec():
            title, workout_date, notes = dialog.values()
            try:
                self._workouts_service.update_workout(
                    workout_id, title, workout_date, notes
                )
            except ValueError as error:
                QMessageBox.warning(self, "Ошибка", str(error))
                return
            self.reload()

    def _delete(self) -> None:
        workout_id = self._selected_id()
        if workout_id is None:
            QMessageBox.information(self, "Выбор", "Выберите тренировку.")
            return
        answer = QMessageBox.question(
            self, "Удаление", "Удалить тренировку?"
        )
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            self._workouts_service.delete_workout(workout_id)
        except ValueError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return
        self.reload()

    def _add_exercise(self) -> None:
        workout_id = self._selected_id()
        if workout_id is None:
            QMessageBox.information(self, "Выбор", "Выберите тренировку.")
            return
        exercises = self._exercises_service.get_all_exercises()
        if not exercises:
            QMessageBox.information(
                self, "Каталог", "Сначала добавьте упражнения."
            )
            return
        dialog = WorkoutExerciseDialog(exercises, self)
        if dialog.exec():
            item = dialog.values()
            try:
                self._workouts_service.add_exercise(
                    workout_id,
                    item.exercise_id,
                    sets=item.sets,
                    reps=item.reps,
                    duration=item.duration,
                    weight=item.weight,
                )
            except ValueError as error:
                QMessageBox.warning(self, "Ошибка", str(error))
                return
            QMessageBox.information(
                self, "Готово", "Упражнение добавлено."
            )


class HistoryPage(QWidget):
    """Хронология тренировок с фильтрами по дате и категории."""

    def __init__(
        self,
        workout_service: WorkoutService,
        exercise_service: ExerciseService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._workouts_service = workout_service
        self._exercises_service = exercise_service

        filters = QHBoxLayout()
        filters.addWidget(QLabel("С даты:"))
        self._start = QLineEdit()
        self._start.setPlaceholderText("YYYY-MM-DD")
        filters.addWidget(self._start)
        filters.addWidget(QLabel("По дату:"))
        self._end = QLineEdit()
        self._end.setPlaceholderText("YYYY-MM-DD")
        filters.addWidget(self._end)
        filters.addWidget(QLabel("Категория:"))
        self._category = QLineEdit()
        self._category.setPlaceholderText("например, Кардио")
        filters.addWidget(self._category)

        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(
            ["Дата", "Тренировка", "Упражнений"]
        )
        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self._table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self._table.verticalHeader().setVisible(False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.addLayout(filters)
        layout.addWidget(self._table)

        self.reload()

    def reload(self) -> None:
        try:
            workouts = self._workouts_service.get_all_workouts()
            if self._start.text().strip() and self._end.text().strip():
                workouts = self._workouts_service.filter_by_date(
                    self._start.text().strip(),
                    self._end.text().strip(),
                )
            if self._category.text().strip():
                workouts = self._workouts_service.filter_by_category(
                    self._category.text().strip()
                )
        except ValueError:
            workouts = []

        self._table.setRowCount(len(workouts))
        for row, workout in enumerate(workouts):
            items = self._workouts_service.get_workout_exercises(
                workout.id
            )
            self._table.setItem(row, 0, QTableWidgetItem(workout.date))
            self._table.setItem(row, 1, QTableWidgetItem(workout.title))
            self._table.setItem(
                row, 2, QTableWidgetItem(str(len(items)))
            )


class StatisticsPage(QWidget):
    """Сводная статистика по тренировкам."""

    def __init__(
        self,
        workout_service: WorkoutService,
        exercise_service: ExerciseService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._workouts_service = workout_service
        self._exercises_service = exercise_service

        self._total_workouts = QLabel("—")
        self._total_exercises = QLabel("—")
        self._top_category = QLabel("—")
        self._last_workout = QLabel("—")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        layout.addWidget(
            self._stat_row("Тренировок:", self._total_workouts)
        )
        layout.addWidget(
            self._stat_row(
                "Упражнений в каталоге:", self._total_exercises
            )
        )
        layout.addWidget(
            self._stat_row(
                "Самая частая категория:", self._top_category
            )
        )
        layout.addWidget(
            self._stat_row(
                "Последняя тренировка:", self._last_workout
            )
        )
        layout.addStretch(1)

        self.reload()

    @staticmethod
    def _stat_row(title: str, value_label: QLabel) -> QWidget:
        row = QWidget()
        box = QVBoxLayout(row)
        box.setContentsMargins(0, 0, 0, 0)
        header = QLabel(title)
        header.setObjectName("statTitle")
        box.addWidget(header)
        value_label.setObjectName("statValue")
        box.addWidget(value_label)
        return row

    def reload(self) -> None:
        workouts = self._workouts_service.get_all_workouts()
        exercises = self._exercises_service.get_all_exercises()

        self._total_workouts.setText(str(len(workouts)))
        self._total_exercises.setText(str(len(exercises)))

        if exercises:
            categories = Counter(e.category for e in exercises)
            self._top_category.setText(categories.most_common(1)[0][0])
        else:
            self._top_category.setText("—")

        if workouts:
            last = workouts[0]
            self._last_workout.setText(f"{last.date} — {last.title}")
        else:
            self._last_workout.setText("—")


# ---------------------------------------------------------------------------
# MainWindow
# ---------------------------------------------------------------------------

class MainWindow(QMainWindow):
    """Главное окно SportDiary с боковой навигацией."""

    def __init__(
        self,
        workout_service: WorkoutService,
        exercise_service: ExerciseService,
    ) -> None:
        super().__init__()
        self.setWindowTitle("SportDiary")
        self.resize(1100, 720)

        self._workout_service = workout_service
        self._exercise_service = exercise_service

        self._sidebar = Sidebar()
        self._sidebar.page_changed.connect(self._on_page_changed)

        self._stack = QStackedWidget()
        self._workouts_page = WorkoutsPage(
            workout_service, exercise_service
        )
        self._exercises_page = ExercisesPage(exercise_service)
        self._history_page = HistoryPage(
            workout_service, exercise_service
        )
        self._statistics_page = StatisticsPage(
            workout_service, exercise_service
        )

        self._stack.addWidget(self._workouts_page)
        self._stack.addWidget(self._exercises_page)
        self._stack.addWidget(self._history_page)
        self._stack.addWidget(self._statistics_page)

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._sidebar)
        layout.addWidget(self._stack, 1)
        self.setCentralWidget(central)

        self.statusBar().showMessage("Готово")

    def _on_page_changed(self, index: int) -> None:
        self._stack.setCurrentIndex(index)
        page = self._stack.currentWidget()
        if hasattr(page, "reload"):
            page.reload()
        self._sidebar.set_current(index)


# ---------------------------------------------------------------------------
# Точка входа
# ---------------------------------------------------------------------------

def main() -> int:
    from app.database.connection import initialize_database

    initialize_database()

    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)

    window = MainWindow(
        workout_service=WorkoutService(),
        exercise_service=ExerciseService(),
    )
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
