from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QDoubleSpinBox,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.models import Exercise, Workout, WorkoutExercise
from app.services import ExerciseService, WorkoutService
from app.utils.validators import (
    validate_exercise_data,
    validate_workout,
    validate_workout_exercise,
)


class BaseDialog(QDialog):
    """Базовый класс диалоговых окон SportDiary."""

    def __init__(
        self,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setMinimumWidth(420)

    def setup_form(self, form: QFormLayout) -> None:
        """Создаёт общую структуру диалогового окна."""
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )

        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Сохранить")

        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText("Отмена")

        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(form)
        layout.addWidget(buttons)

    def show_validation_errors(
        self,
        errors: dict[str, str],
    ) -> None:
        """Отображает ошибки валидации."""
        message = "\n".join(errors.values())

        QMessageBox.warning(
            self,
            "Ошибка ввода",
            message,
        )


class WorkoutDialog(BaseDialog):
    """Диалог создания и редактирования тренировки."""

    def __init__(
        self,
        parent: QWidget | None = None,
        workout: Workout | None = None,
    ) -> None:
        super().__init__(parent)

        self.setWindowTitle(
            "Редактировать тренировку" if workout else "Новая тренировка"
        )

        self._title = QLineEdit(workout.title if workout else "")
        self._title.setPlaceholderText("Название тренировки")

        self._date = QLineEdit(workout.date if workout else "")
        self._date.setPlaceholderText("YYYY-MM-DD")

        self._notes = QPlainTextEdit(workout.notes if workout else "")
        self._notes.setFixedHeight(80)
        self._notes.setPlaceholderText("Необязательные заметки")

        form = QFormLayout()
        form.addRow("Название:", self._title)
        form.addRow("Дата:", self._date)
        form.addRow("Заметки:", self._notes)

        self.setup_form(form)

    def values(self) -> tuple[str, str, str]:
        """Возвращает данные тренировки."""
        return (
            self._title.text().strip(),
            self._date.text().strip(),
            self._notes.toPlainText(),
        )

    def accept(self) -> None:
        """Проверяет данные перед закрытием окна."""
        title, workout_date, notes = self.values()

        valid, errors = validate_workout(
            {
                "title": title,
                "date": workout_date,
                "notes": notes,
            }
        )

        if not valid:
            self.show_validation_errors(errors)
            return

        super().accept()


class ExerciseDialog(BaseDialog):
    """Диалог создания и редактирования упражнения."""

    def __init__(
        self,
        parent: QWidget | None = None,
        exercise: Exercise | None = None,
    ) -> None:
        super().__init__(parent)

        self.setWindowTitle(
            "Редактировать упражнение" if exercise else "Новое упражнение"
        )

        self._name = QLineEdit(exercise.name if exercise else "")
        self._name.setPlaceholderText("Название упражнения")

        self._category = QLineEdit(exercise.category if exercise else "")
        self._category.setPlaceholderText("Категория упражнения")

        self._description = QPlainTextEdit(exercise.description if exercise else "")
        self._description.setFixedHeight(80)
        self._description.setPlaceholderText("Необязательное описание")

        form = QFormLayout()
        form.addRow("Название:", self._name)
        form.addRow("Категория:", self._category)
        form.addRow("Описание:", self._description)

        self.setup_form(form)

    def values(self) -> tuple[str, str, str]:
        """Возвращает данные упражнения."""
        return (
            self._name.text().strip(),
            self._category.text().strip(),
            self._description.toPlainText(),
        )

    def accept(self) -> None:
        """Проверяет данные перед закрытием окна."""
        name, category, description = self.values()

        valid, errors = validate_exercise_data(
            {
                "name": name,
                "category": category,
                "description": description,
            }
        )

        if not valid:
            self.show_validation_errors(errors)
            return

        super().accept()


class WorkoutExerciseDialog(BaseDialog):
    """Диалог добавления и редактирования записи упражнения."""

    def __init__(
        self,
        exercises: list[Exercise],
        parent: QWidget | None = None,
        item: WorkoutExercise | None = None,
    ) -> None:
        super().__init__(parent)

        self._item = item

        self.setWindowTitle(
            "Редактировать упражнение" if item is not None else "Добавить упражнение"
        )

        self._exercise = QComboBox()

        for exercise in exercises:
            if exercise.id is not None:
                self._exercise.addItem(
                    f"{exercise.name} ({exercise.category})",
                    exercise.id,
                )

        self._sets = QSpinBox()
        self._sets.setRange(0, 100)
        self._sets.setSpecialValueText("Не указано")

        self._reps = QSpinBox()
        self._reps.setRange(0, 1000)
        self._reps.setSpecialValueText("Не указано")

        self._duration = QSpinBox()
        self._duration.setRange(0, 36000)
        self._duration.setSpecialValueText("Не указано")

        self._weight = QDoubleSpinBox()
        self._weight.setRange(-0.01, 1000.0)
        self._weight.setDecimals(2)
        self._weight.setSpecialValueText("Не указано")
        self._weight.setSuffix(" кг")
        self._weight.setValue(-0.01)

        if item is not None:
            self._load_item(item)

        form = QFormLayout()
        form.addRow("Упражнение:", self._exercise)
        form.addRow("Подходы:", self._sets)
        form.addRow("Повторения:", self._reps)
        form.addRow("Длительность, с:", self._duration)
        form.addRow("Вес снаряда:", self._weight)

        self.setup_form(form)

    def _load_item(self, item: WorkoutExercise) -> None:
        """Загружает существующую запись в поля диалога."""
        index = self._exercise.findData(item.exercise_id)

        if index < 0:
            raise ValueError("Упражнение не найдено в каталоге.")

        self._exercise.setCurrentIndex(index)
        self._exercise.setEnabled(False)

        self._sets.setMaximum(max(self._sets.maximum(), item.sets or 0))
        self._reps.setMaximum(max(self._reps.maximum(), item.reps or 0))
        self._duration.setMaximum(max(self._duration.maximum(), item.duration or 0))

        self._sets.setValue(item.sets or 0)
        self._reps.setValue(item.reps or 0)
        self._duration.setValue(item.duration or 0)

        if item.weight is None:
            self._weight.setValue(-0.01)
        else:
            self._weight.setMaximum(max(self._weight.maximum(), item.weight))
            self._weight.setValue(item.weight)

    def values(self) -> WorkoutExercise:
        """Возвращает параметры записи упражнения."""
        exercise_id = self._exercise.currentData()

        if exercise_id is None:
            raise ValueError("Необходимо выбрать упражнение.")

        weight = self._weight.value()

        return WorkoutExercise(
            id=self._item.id if self._item is not None else None,
            workout_id=(self._item.workout_id if self._item is not None else 0),
            exercise_id=exercise_id,
            sets=self._sets.value() or None,
            reps=self._reps.value() or None,
            duration=self._duration.value() or None,
            weight=weight if weight >= 0 else None,
        )

    def accept(self) -> None:
        """Проверяет параметры перед сохранением."""
        if self._exercise.currentData() is None:
            self.show_validation_errors({"exercise": "Необходимо выбрать упражнение"})
            return

        item = self.values()

        valid, errors = validate_workout_exercise(
            {
                "sets": item.sets,
                "reps": item.reps,
                "duration": item.duration,
                "weight": item.weight,
            }
        )

        if not valid:
            self.show_validation_errors(errors)
            return

        super().accept()


class WorkoutDetailsDialog(QDialog):
    """Просмотр и управление составом тренировки."""

    def __init__(
        self,
        workout_id: int,
        workout_service: WorkoutService,
        exercise_service: ExerciseService,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self._workout_id = workout_id
        self._workouts_service = workout_service
        self._exercises_service = exercise_service
        self._items: list[WorkoutExercise] = []

        self.setWindowTitle("Состав тренировки")
        self.resize(850, 500)
        self.setMinimumSize(700, 400)

        workout = self._workouts_service.get_workout(workout_id)

        # Информация о тренировке.
        self._title = QLabel(workout.title)
        self._title.setObjectName("statValue")
        self._title.setTextFormat(Qt.TextFormat.PlainText)

        self._date = QLabel(f"Дата: {workout.date}")

        # Панель управления.
        toolbar = QHBoxLayout()

        add_button = QPushButton("+ Добавить")
        add_button.clicked.connect(self._add)
        toolbar.addWidget(add_button)

        self._edit_button = QPushButton("Редактировать")
        self._edit_button.clicked.connect(self._edit)
        toolbar.addWidget(self._edit_button)

        self._delete_button = QPushButton("Удалить")
        self._delete_button.setObjectName("dangerButton")
        self._delete_button.clicked.connect(self._delete)
        toolbar.addWidget(self._delete_button)

        toolbar.addStretch(1)

        # Таблица состава тренировки.
        self._table = QTableWidget(0, 6)

        self._table.setHorizontalHeaderLabels(
            [
                "Упражнение",
                "Категория",
                "Подходы",
                "Повторения",
                "Время, с",
                "Вес, кг",
            ]
        )

        self._table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        self._table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)

        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self._table.verticalHeader().setVisible(False)

        self._table.doubleClicked.connect(self._edit)
        self._table.itemSelectionChanged.connect(self._update_buttons)

        # Нижняя панель.
        footer = QHBoxLayout()

        self._result_label = QLabel("Всего записей: 0")
        footer.addWidget(self._result_label)

        footer.addStretch(1)

        close_button = QPushButton("Закрыть")
        close_button.clicked.connect(self.accept)
        footer.addWidget(close_button)

        # Компоновка.
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        layout.addWidget(self._title)
        layout.addWidget(self._date)
        layout.addLayout(toolbar)
        layout.addWidget(self._table)
        layout.addLayout(footer)

        self.reload()

    @staticmethod
    def _format_value(value: object) -> str:
        """Отображает отсутствующие значения отдельно от нуля."""
        if value is None:
            return "—"

        return str(value)

    def reload(self) -> None:
        """Обновляет список упражнений тренировки."""
        try:
            self._items = self._workouts_service.get_workout_exercises(self._workout_id)

            exercises = {
                exercise.id: exercise
                for exercise in (self._exercises_service.get_all_exercises())
            }

        except ValueError as error:
            self._items = []
            self._table.setRowCount(0)
            self._result_label.setText("Ошибка загрузки")
            self._update_buttons()

            QMessageBox.warning(
                self,
                "Ошибка загрузки",
                str(error),
            )
            return

        self._table.clearSelection()
        self._table.setRowCount(len(self._items))

        for row, item in enumerate(self._items):
            exercise = exercises.get(item.exercise_id)

            name = exercise.name if exercise is not None else "Неизвестное упражнение"

            category = exercise.category if exercise is not None else "—"

            values = (
                name,
                category,
                self._format_value(item.sets),
                self._format_value(item.reps),
                self._format_value(item.duration),
                self._format_value(item.weight),
            )

            for column, value in enumerate(values):
                cell = QTableWidgetItem(value)

                if column == 0:
                    cell.setData(
                        Qt.ItemDataRole.UserRole,
                        item.id,
                    )

                self._table.setItem(row, column, cell)

        self._result_label.setText(f"Всего записей: {len(self._items)}")

        self._update_buttons()

    def _selected_item(self) -> WorkoutExercise | None:
        """Возвращает выбранную запись упражнения."""
        selected = self._table.selectedItems()

        if not selected:
            return None

        row = selected[0].row()
        cell = self._table.item(row, 0)

        if cell is None:
            return None

        item_id = cell.data(Qt.ItemDataRole.UserRole)

        return next(
            (item for item in self._items if item.id == item_id),
            None,
        )

    def _update_buttons(self) -> None:
        """Управляет доступностью кнопок."""
        selected = self._selected_item() is not None

        self._edit_button.setEnabled(selected)
        self._delete_button.setEnabled(selected)

    def _add(self) -> None:
        """Добавляет упражнение в тренировку."""
        exercises = self._exercises_service.get_all_exercises()

        if not exercises:
            QMessageBox.information(
                self,
                "Каталог",
                "Сначала добавьте упражнения в каталог.",
            )
            return

        dialog = WorkoutExerciseDialog(exercises, self)

        if not dialog.exec():
            return

        item = dialog.values()

        try:
            self._workouts_service.add_exercise(
                self._workout_id,
                item.exercise_id,
                sets=item.sets,
                reps=item.reps,
                duration=item.duration,
                weight=item.weight,
            )

        except ValueError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return

        self.reload()

    def _edit(self) -> None:
        """Редактирует выбранную запись упражнения."""
        item = self._selected_item()

        if item is None or item.id is None:
            return

        exercises = self._exercises_service.get_all_exercises()

        try:
            dialog = WorkoutExerciseDialog(
                exercises,
                self,
                item=item,
            )

            if not dialog.exec():
                return

            updated = dialog.values()

            self._workouts_service.update_workout_exercise(
                item.id,
                sets=updated.sets,
                reps=updated.reps,
                duration=updated.duration,
                weight=updated.weight,
            )

        except ValueError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return

        self.reload()

    def _delete(self) -> None:
        """Удаляет выбранную запись после подтверждения."""
        item = self._selected_item()

        if item is None or item.id is None:
            return

        confirmation = QMessageBox(self)

        confirmation.setWindowTitle("Удаление")
        confirmation.setText("Удалить упражнение из этой тренировки?")

        confirmation.setIcon(QMessageBox.Icon.Question)

        confirmation.setStandardButtons(
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        confirmation.button(QMessageBox.StandardButton.Yes).setText("Удалить")

        confirmation.button(QMessageBox.StandardButton.No).setText("Отмена")

        confirmation.setDefaultButton(QMessageBox.StandardButton.No)

        if confirmation.exec() != QMessageBox.StandardButton.Yes:
            return

        try:
            self._workouts_service.remove_exercise(item.id)

        except ValueError as error:
            QMessageBox.warning(self, "Ошибка", str(error))
            return

        self.reload()
