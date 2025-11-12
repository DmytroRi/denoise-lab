from PyQt6.QtWidgets import QMainWindow, QApplication
from PyQt6.QtCore import Qt


class MainWindow(QMainWindow):
    """GUI class for the main window of the application."""

    # Public:
    def __init__(
        self,
    ) -> None:
        """Initialize the main window object."""
        super().__init__()
        self.__setup_window_basics()

    def show_window(self) -> None:
        """Show the window."""
        self.show()

    def center_screen(self) -> None:
        """Center the window on the primary screen."""
        frame_geometry = self.frameGeometry()
        screen_geometry = QApplication.primaryScreen().availableGeometry()
        center_point = screen_geometry.center()
        frame_geometry.moveCenter(center_point)
        self.move(frame_geometry.topLeft())

    # Private
    def __setup_window_basics(self) -> None:
        """Configure fundamental window properties."""
        self.setWindowTitle(f"Denoise Laboratory")
        self.resize(1600, 900)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
