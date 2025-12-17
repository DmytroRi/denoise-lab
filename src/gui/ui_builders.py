from PyQt6.QtWidgets import QMainWindow, QStatusBar


class FooterBuilder:
    """Factory for building the footer/status bar."""

    def build(self, window: QMainWindow) -> None:
        status_bar = QStatusBar(window)
        status_bar.setObjectName("status_bar")
        window.setStatusBar(status_bar)
