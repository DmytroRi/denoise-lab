from dataclasses import dataclass
from typing import Callable

from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QMainWindow, QMenu, QStatusBar


@dataclass
class MenuActions:
    """Actions exposed by the menu bar."""

    load_file: QAction
    save_file: QAction
    show_waveform: QAction
    show_dft: QAction
    show_spectrogram: QAction


class MenuBarBuilder:
    """Factory for constructing the window menu bar."""

    def build(
        self,
        window: QMainWindow,
        handle_load_file: Callable[[], None],
        handle_save_file: Callable[[], None],
        handle_show_waveform: Callable[[], None],
        handle_show_dft: Callable[[], None],
        handle_show_spectrogram: Callable[[], None],
    ) -> MenuActions:
        menubar = window.menuBar()
        menubar.setObjectName("menubar")

        file_menu = QMenu("&File", window)
        load_file_action = QAction("&Load file", window)
        load_file_action.setStatusTip("Load file")
        load_file_action.triggered.connect(handle_load_file)
        file_menu.addAction(load_file_action)

        save_file_action = QAction("&Save file", window)
        save_file_action.setStatusTip("Save file")
        save_file_action.triggered.connect(handle_save_file)
        file_menu.addAction(save_file_action)
        menubar.addMenu(file_menu)

        menubar.addSeparator()

        filter_menu = QMenu("&Filter", window)
        show_waveform_action = QAction("&Show waveform", window)
        show_waveform_action.setStatusTip("Show waveform")
        show_waveform_action.triggered.connect(handle_show_waveform)
        filter_menu.addAction(show_waveform_action)

        show_dft_action = QAction("&Show DFT", window)
        show_dft_action.setStatusTip("Show DFT")
        show_dft_action.triggered.connect(handle_show_dft)
        filter_menu.addAction(show_dft_action)

        show_spectrogram_action = QAction("&Show spectrogram", window)
        show_spectrogram_action.setStatusTip("Show spectrogram")
        show_spectrogram_action.triggered.connect(handle_show_spectrogram)
        filter_menu.addAction(show_spectrogram_action)
        menubar.addMenu(filter_menu)

        return MenuActions(
            load_file=load_file_action,
            save_file=save_file_action,
            show_waveform=show_waveform_action,
            show_dft=show_dft_action,
            show_spectrogram=show_spectrogram_action,
        )


class FooterBuilder:
    """Factory for building the footer/status bar."""

    def build(self, window: QMainWindow) -> None:
        status_bar = QStatusBar(window)
        status_bar.setObjectName("status_bar")
        window.setStatusBar(status_bar)
