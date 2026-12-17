from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QMainWindow


class MainWindow(QMainWindow):
    """Главное окно приложения SportDiary."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("SportDiary")
        self.resize(1000, 700)
        label = QLabel("Добро пожаловать в SportDiary!")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setCentralWidget(label)
