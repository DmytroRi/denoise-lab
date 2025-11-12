from PyQt6.QtWidgets import QMainWindow


class MainWindow(QMainWindow):
    """GUI class for the main window of the application."""

    def __init__(
        self,
    ) -> None:
        """Initialize the main window object."""
        super().__init__()

    def show_window(self) -> None:
        """Show the window."""
        self.show()
