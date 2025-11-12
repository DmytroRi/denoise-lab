from PyQt6.QtWidgets import (
    QMainWindow,
    QApplication,
    QMenu,
)
from PyQt6.QtGui import QAction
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
        self.__build_layout()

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

    def __build_layout(self) -> None:
        """Assemble the window layout."""
        self.__build_menubar()

    def __build_menubar(self) -> None:
        """Build a menu bar for the window."""
        menubar = self.menuBar()

        file_menu = QMenu("&File", self)
        load_file = QAction("&Load file", self)
        load_file.setStatusTip("Loading file")
        file_menu.addAction(load_file)
        save_file = QAction("&Save file", self)
        save_file.setStatusTip("Saving file")
        file_menu.addAction(save_file)
        menubar.addMenu(file_menu)

        menubar.addSeparator()

        filter_menu = QMenu("&Filter", self)
        show_waveform = QAction("&Show waveform", self)
        show_waveform.setStatusTip("Showing waveform")
        filter_menu.addAction(show_waveform)
        show_spectrogram = QAction("&Show spectrogram", self)
        show_spectrogram.setStatusTip("Showing waveform")
        filter_menu.addAction(show_spectrogram)
        menubar.addMenu(filter_menu)
