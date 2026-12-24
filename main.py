import sqlite3
import sys

from PySide6.QtCore import QLibraryInfo, QTranslator
from PySide6.QtWidgets import QApplication, QMessageBox

from app.database.connection import initialize_database
from app.services import ExerciseService, WorkoutService
from app.ui.main_window import STYLESHEET, MainWindow


def main() -> int:
    """Запуск приложения SportDiary."""
    app = QApplication(sys.argv)
    # Русская локализация стандартных элементов Qt.
    translator = QTranslator(app)

    translations_path = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)

    if translator.load("qtbase_ru", translations_path):
        app.installTranslator(translator)

    app.setApplicationName("SportDiary")
    app.setApplicationVersion("0.1.0")
    app.setStyleSheet(STYLESHEET)

    try:
        initialize_database()

        workout_service = WorkoutService()
        exercise_service = ExerciseService()

        window = MainWindow(
            workout_service=workout_service,
            exercise_service=exercise_service,
        )

    except (sqlite3.Error, OSError) as error:
        QMessageBox.critical(
            None,
            "Ошибка запуска SportDiary",
            f"Не удалось запустить приложение:\n{error}",
        )
        return 1

    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
