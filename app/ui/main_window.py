from __future__ import annotations

from collections import Counter

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.models import Exercise, Workout
from app.services import ExerciseService, WorkoutService
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.models import Exercise, Workout
from app.services import ExerciseService, StatisticsService, WorkoutService
from app.ui.dialogs import (
    ExerciseDialog,
    WorkoutDetailsDialog,
    WorkoutDialog,
    WorkoutExerciseDialog,
)
from app.utils.csv_export import (
    build_export_records,
    default_filename,
    export_to_csv,
)
from app.utils.validators import validate_date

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
            button.clicked.connect(lambda _checked, i=index: self.page_changed.emit(i))
            self._group.addButton(button, index)
            self._buttons.append(button)
            layout.addWidget(button)

        layout.addStretch(1)
        self._buttons[0].setChecked(True)

    def set_current(self, index: int) -> None:
        if 0 <= index < len(self._buttons):
            self._buttons[index].setChecked(True)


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
        self._table.setHorizontalHeaderLabels(["Название", "Категория", "Описание"])
        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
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
        rows = self._service.search_exercises(query) if query else self._exercises
        self._table.setRowCount(len(rows))
        for row, exercise in enumerate(rows):
            self._table.setItem(row, 0, QTableWidgetItem(exercise.name))
            self._table.setItem(row, 1, QTableWidgetItem(exercise.category))
            self._table.setItem(row, 2, QTableWidgetItem(exercise.description))
            self._table.item(row, 0).setData(Qt.ItemDataRole.UserRole, exercise.id)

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
                self._service.update_exercise(exercise_id, name, category, description)
            except ValueError as error:
                QMessageBox.warning(self, "Ошибка", str(error))
                return
            self.reload()

    def _delete(self) -> None:
        exercise_id = self._selected_id()
        if exercise_id is None:
            QMessageBox.information(self, "Выбор", "Выберите упражнение.")
            return
        answer = QMessageBox.question(self, "Удаление", "Удалить упражнение?")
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

        details_button = QPushButton("Состав тренировки")
        details_button.clicked.connect(self._show_details)
        toolbar.addWidget(details_button)

        self._table = QTableWidget(0, 3)
        self._table.setHorizontalHeaderLabels(["Название", "Дата", "Заметки"])
        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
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
            self._workouts_service.search_workouts(query) if query else self._workouts
        )
        self._table.setRowCount(len(rows))
        for row, workout in enumerate(rows):
            self._table.setItem(row, 0, QTableWidgetItem(workout.title))
            self._table.setItem(row, 1, QTableWidgetItem(workout.date))
            self._table.setItem(row, 2, QTableWidgetItem(workout.notes))
            self._table.item(row, 0).setData(Qt.ItemDataRole.UserRole, workout.id)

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
                self._workouts_service.create_workout(title, workout_date, notes)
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
        answer = QMessageBox.question(self, "Удаление", "Удалить тренировку?")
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
            QMessageBox.information(self, "Каталог", "Сначала добавьте упражнения.")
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
            QMessageBox.information(self, "Готово", "Упражнение добавлено.")

    def _show_details(self) -> None:
        """Открывает состав выбранной тренировки."""
        workout_id = self._selected_id()

        if workout_id is None:
            QMessageBox.information(
                self,
                "Выбор",
                "Выберите тренировку.",
            )
            return

        try:
            dialog = WorkoutDetailsDialog(
                workout_id,
                self._workouts_service,
                self._exercises_service,
                self,
            )
            dialog.exec()
        except ValueError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return

        self.reload()


class HistoryPage(QWidget):
    """История тренировок, фильтрация и экспорт в CSV."""

    def __init__(
        self,
        workout_service: WorkoutService,
        exercise_service: ExerciseService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self._workouts_service = workout_service
        self._exercises_service = exercise_service
        self._visible_workouts: list[Workout] = []

        # Применённые фильтры.
        self._active_filters = ("", "", "")

        # Поля фильтрации.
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
        self._category.setPlaceholderText("Все категории")
        filters.addWidget(self._category)

        # Панель управления.
        toolbar = QHBoxLayout()

        apply_button = QPushButton("Применить фильтры")
        apply_button.clicked.connect(self._apply_filters)
        toolbar.addWidget(apply_button)

        reset_button = QPushButton("Сбросить")
        reset_button.clicked.connect(self._reset_filters)
        toolbar.addWidget(reset_button)

        toolbar.addStretch(1)

        self._export_button = QPushButton("Экспорт в CSV")
        self._export_button.clicked.connect(self._export_csv)
        toolbar.addWidget(self._export_button)

        # Применение фильтров клавишей Enter.
        self._start.returnPressed.connect(self._apply_filters)
        self._end.returnPressed.connect(self._apply_filters)
        self._category.returnPressed.connect(self._apply_filters)

        # Количество найденных тренировок.
        self._result_label = QLabel("Найдено тренировок: 0")

        # Таблица истории.
        self._table = QTableWidget(0, 3)

        self._table.setHorizontalHeaderLabels(["Дата", "Тренировка", "Упражнений"])

        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self._table.verticalHeader().setVisible(False)

        # Компоновка страницы.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        layout.addLayout(filters)
        layout.addLayout(toolbar)
        layout.addWidget(self._result_label)
        layout.addWidget(self._table)

        self.reload()

    def _apply_filters(self) -> None:
        """Проверяет и применяет выбранные фильтры."""
        start = self._start.text().strip()
        end = self._end.text().strip()
        category = self._category.text().strip()

        for label, value in (
            ("Начальная дата", start),
            ("Конечная дата", end),
        ):
            if not value:
                continue

            valid, message = validate_date(value)

            if not valid:
                QMessageBox.warning(
                    self,
                    "Ошибка фильтрации",
                    f"{label}: {message}",
                )
                return

        if start and end and start > end:
            QMessageBox.warning(
                self,
                "Ошибка фильтрации",
                "Начальная дата не может быть позже конечной.",
            )
            return

        self._active_filters = (start, end, category)
        self.reload()

    def _reset_filters(self) -> None:
        """Сбрасывает фильтры и показывает всю историю."""
        self._start.clear()
        self._end.clear()
        self._category.clear()

        self._active_filters = ("", "", "")

        self.reload()

    def _get_filtered_workouts(self) -> list[Workout]:
        """Возвращает тренировки с учётом всех фильтров."""
        start, end, category = self._active_filters

        workouts = self._workouts_service.get_all_workouts()

        if start or end:
            workouts = self._workouts_service.filter_by_date(
                start or "0001-01-01",
                end or "9999-12-31",
            )

        if category:
            category_workouts = self._workouts_service.filter_by_category(category)

            category_ids = {workout.id for workout in category_workouts}

            workouts = [workout for workout in workouts if workout.id in category_ids]

        return workouts

    def reload(self) -> None:
        """Обновляет историю с учётом применённых фильтров."""
        try:
            workouts = self._get_filtered_workouts()

            rows = [
                (
                    workout,
                    len(self._workouts_service.get_workout_exercises(workout.id)),
                )
                for workout in workouts
            ]

        except ValueError as error:
            self._visible_workouts = []
            self._table.setRowCount(0)
            self._result_label.setText("Ошибка загрузки истории")
            self._export_button.setEnabled(False)

            QMessageBox.warning(
                self,
                "Ошибка загрузки",
                str(error),
            )
            return

        self._visible_workouts = workouts

        self._table.setRowCount(len(rows))

        for row, (workout, item_count) in enumerate(rows):
            self._table.setItem(
                row,
                0,
                QTableWidgetItem(workout.date),
            )

            self._table.setItem(
                row,
                1,
                QTableWidgetItem(workout.title),
            )

            self._table.setItem(
                row,
                2,
                QTableWidgetItem(str(item_count)),
            )

            self._table.item(row, 0).setData(
                Qt.ItemDataRole.UserRole,
                workout.id,
            )

        self._result_label.setText(f"Найдено тренировок: {len(workouts)}")

        self._export_button.setEnabled(bool(workouts))

    def _export_csv(self) -> None:
        """Экспортирует отображаемую историю в CSV."""
        if not self._visible_workouts:
            QMessageBox.information(
                self,
                "Экспорт",
                "Нет тренировок для экспорта.",
            )
            return

        try:
            records = build_export_records(
                self._workouts_service,
                self._exercises_service,
                self._visible_workouts,
            )

        except ValueError as error:
            QMessageBox.warning(
                self,
                "Ошибка экспорта",
                str(error),
            )
            return

        filepath, _ = QFileDialog.getSaveFileName(
            self,
            "Сохранить историю тренировок",
            default_filename(),
            "CSV (*.csv)",
        )

        if not filepath:
            return

        if not filepath.lower().endswith(".csv"):
            filepath += ".csv"

            from pathlib import Path

            if Path(filepath).exists():
                answer = QMessageBox.question(
                    self,
                    "Подтверждение",
                    "Файл уже существует. Перезаписать его?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No,
                )

                if answer != QMessageBox.StandardButton.Yes:
                    return

        success, message = export_to_csv(
            records,
            filepath,
        )

        if success:
            QMessageBox.information(
                self,
                "Экспорт завершён",
                f"История успешно сохранена:\n{message}",
            )
        else:
            QMessageBox.warning(
                self,
                "Ошибка экспорта",
                message,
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
        self._statistics_service = StatisticsService(
            workout_service=workout_service,
            exercise_service=exercise_service,
        )

        self._total_workouts = QLabel("—")
        self._total_exercises = QLabel("—")
        self._total_workout_exercises = QLabel("—")
        self._total_duration = QLabel("—")
        self._top_category = QLabel("—")
        self._last_workout = QLabel("—")
        self._category_distribution = QLabel("—")
        self._workouts_by_date = QLabel("—")

        for label in (
            self._last_workout,
            self._category_distribution,
            self._workouts_by_date,
        ):
            label.setWordWrap(True)

        grid = QGridLayout()
        grid.setHorizontalSpacing(32)
        grid.setVerticalSpacing(16)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        metrics = [
            ("Тренировок:", self._total_workouts),
            ("Упражнений в каталоге:", self._total_exercises),
            ("Записей упражнений в тренировках:", self._total_workout_exercises),
            ("Суммарная продолжительность:", self._total_duration),
            ("Самая частая категория:", self._top_category),
            ("Последняя тренировка:", self._last_workout),
            ("Распределение по категориям:", self._category_distribution),
            ("Тренировки по датам:", self._workouts_by_date),
        ]

        for index, (title, value_label) in enumerate(metrics):
            row = index // 2
            col = index % 2
            grid.addWidget(
                self._stat_row(title, value_label),
                row,
                col,
                Qt.AlignmentFlag.AlignTop,
            )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        layout.addLayout(grid)
        layout.addStretch(1)

        self.reload()

    @staticmethod
    def _stat_row(title: str, value_label: QLabel) -> QWidget:
        row = QWidget()
        box = QVBoxLayout(row)
        box.setContentsMargins(0, 0, 0, 0)
        box.setSpacing(4)
        header = QLabel(title)
        header.setObjectName("statTitle")
        box.addWidget(header)
        value_label.setObjectName("statValue")
        box.addWidget(value_label)
        return row

    @staticmethod
    def _format_duration(total_seconds: int) -> str:
        """Форматирует продолжительность в секундах в читаемый вид."""
        if total_seconds <= 0:
            return "0 сек"
        hours, remainder = divmod(total_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        parts: list[str] = []
        if hours:
            parts.append(f"{hours} ч")
        if minutes:
            parts.append(f"{minutes} мин")
        if seconds or not parts:
            parts.append(f"{seconds} сек")
        return f"{' '.join(parts)} ({total_seconds} сек)"

    def reload(self) -> None:
        total_workouts = self._statistics_service.get_total_workouts()
        total_exercises = self._statistics_service.get_total_exercises()
        total_workout_exercises = (
            self._statistics_service.get_total_workout_exercises()
        )
        total_duration = self._statistics_service.get_total_duration()
        top_category = self._statistics_service.get_most_frequent_category()
        last_workout = self._statistics_service.get_last_workout()
        category_distribution = self._statistics_service.get_category_distribution()
        workouts_by_date = self._statistics_service.get_workouts_by_date()

        self._total_workouts.setText(str(total_workouts))
        self._total_exercises.setText(str(total_exercises))
        self._total_workout_exercises.setText(str(total_workout_exercises))
        self._total_duration.setText(self._format_duration(total_duration))
        self._top_category.setText(top_category if top_category else "—")

        if last_workout is not None:
            self._last_workout.setText(f"{last_workout.date} — {last_workout.title}")
        else:
            self._last_workout.setText("—")

        if category_distribution:
            dist_text = "\n".join(
                f"{category}: {count}"
                for category, count in category_distribution.items()
            )
            self._category_distribution.setText(dist_text)
        else:
            self._category_distribution.setText("—")

        if workouts_by_date:
            dates_text = "\n".join(
                f"{workout_date}: {count}"
                for workout_date, count in workouts_by_date.items()
            )
            self._workouts_by_date.setText(dates_text)
        else:
            self._workouts_by_date.setText("—")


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
        self._workouts_page = WorkoutsPage(workout_service, exercise_service)
        self._exercises_page = ExercisesPage(exercise_service)
        self._history_page = HistoryPage(workout_service, exercise_service)
        self._statistics_page = StatisticsPage(workout_service, exercise_service)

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
