import sqlite3
import sys

from PySide6.QtWidgets import QApplication, QMessageBox

from app.database.connection import initialize_database
from app.ui.main_window import MainWindow


def main() -> int:
    app = QApplication(sys.argv)
    app.setApplicationName("SportDiary")
    app.setApplicationVersion("0.1.0")
    try:
        initialize_database()
    except (sqlite3.Error, OSError) as error:
        QMessageBox.critical(
            None,
            "Ошибка запуска SportDiary",
            f"Не удалось инициализировать базу данных:\n{error}",
        )
        return 1
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
