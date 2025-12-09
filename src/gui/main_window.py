from pathlib import Path

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QPushButton,
    QSizePolicy,
    QSlider,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from src.audio.bandpass import Bandpass
from src.audio.denoiser import Denoiser
from src.audio.notch import Notch
from src.audio.pqe import ParametricEQ
from src.audio.visualizer import AudioGraphFactory
from src.data_containers import (
    BandpassWidgets,
    DenoiserWidgets,
    NotchWidgets,
    PQEWidgets,
)
from src.io import AudioFileLoader


class MainWindow(QMainWindow):
    """GUI class for the main window of the application."""

    # Public:
    def __init__(
        self,
    ) -> None:
        """Initialize the main window object."""
        super().__init__()
        self.__filtered_signal: np.ndarray = None
        self.__sample_rate: int = None
        self.__loader = AudioFileLoader()
        self.__graph_factory = AudioGraphFactory()
        self.__init_dataclasses()
        self.__waveform_canvas: FigureCanvas | None = None
        self.__filtered_waveform_canvas: FigureCanvas | None = None
        self.__upper_panel_layout: QVBoxLayout | None = None
        self.__upper_panel_placeholder: QLabel | None = None
        self.__lower_panel_layout: QVBoxLayout | None = None
        self.__lower_panel_placeholder: QLabel | None = None
        self.__setup_window_basics()
        self.__build_layout()

    def __init_dataclasses(self) -> None:
        """Initialize dataclasses for filters."""
        self.__bandpass = BandpassWidgets()
        self.__notch = NotchWidgets()
        self.__pqe = PQEWidgets()
        self.__denoiser = DenoiserWidgets()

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
        self.__build_central_layout()
        self.__build_menubar()
        self.__build_footer()

    def __build_menubar(self) -> None:
        """Build a menu bar for the window."""
        menubar = self.menuBar()
        menubar.setObjectName("menubar")

        file_menu = QMenu("&File", self)
        load_file = QAction("&Load file", self)
        load_file.setStatusTip("Load file")
        load_file.triggered.connect(self.__handle_load_file)
        file_menu.addAction(load_file)
        save_file = QAction("&Save file", self)
        save_file.setStatusTip("Save file")
        save_file.triggered.connect(self.__handle_save_file)
        file_menu.addAction(save_file)
        menubar.addMenu(file_menu)

        menubar.addSeparator()

        filter_menu = QMenu("&Filter", self)
        self.__show_waveform_action = QAction("&Show waveform", self)
        self.__show_waveform_action.setStatusTip("Show waveform")
        self.__show_waveform_action.triggered.connect(self.__handle_show_waveform)
        filter_menu.addAction(self.__show_waveform_action)
        self.__show_dft_action = QAction("&Show DFT", self)
        self.__show_dft_action.setStatusTip("Show DFT")
        self.__show_dft_action.triggered.connect(self.__handle_show_dft)
        filter_menu.addAction(self.__show_dft_action)
        self.__show_spectrogram_action = QAction("&Show spectrogram", self)
        self.__show_spectrogram_action.setStatusTip("Show spectrogram")
        self.__show_spectrogram_action.triggered.connect(self.__handle_show_spectrogram)
        filter_menu.addAction(self.__show_spectrogram_action)
        menubar.addMenu(filter_menu)

    def __build_central_layout(self) -> None:
        """Create the main layout for the main window."""
        central_widget = QWidget(self)
        central_layout = QHBoxLayout(central_widget)
        central_layout.setContentsMargins(0, 0, 0, 0)
        central_layout.setSpacing(0)

        left_panel = QFrame(central_widget)
        left_panel.setObjectName("leftPanel")
        left_panel.setFrameShape(QFrame.Shape.StyledPanel)
        left_panel.setFixedWidth(360)
        self.__build_left_panel(left_panel)

        right_panel = QFrame(central_widget)
        right_panel_layout = QVBoxLayout(right_panel)
        right_panel_layout.setContentsMargins(0, 0, 0, 0)
        right_panel_layout.setSpacing(0)

        upper_panel = QFrame(right_panel)
        upper_panel.setObjectName("upperPanel")
        upper_panel.setFrameShape(QFrame.Shape.StyledPanel)
        self.__build_upper_panel(upper_panel)

        lower_panel = QFrame(right_panel)
        lower_panel.setObjectName("lowerPanel")
        lower_panel.setFrameShape(QFrame.Shape.StyledPanel)
        self.__build_lower_panel(lower_panel)

        right_panel_layout.addWidget(upper_panel, stretch=1)
        right_panel_layout.addWidget(lower_panel, stretch=1)

        central_layout.addWidget(left_panel)
        central_layout.addWidget(right_panel)
        central_layout.setStretch(0, 1)
        central_layout.setStretch(1, 3)
        self.setCentralWidget(central_widget)

        self.__apply_style_palette()

    def __build_upper_panel(self, panel: QFrame) -> None:
        """Prepare the plotting area for the signal visualisations."""
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(0)
        placeholder = QLabel("Load an audio signal to view the waveform")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setStyleSheet("color: #b0b0b0;")
        layout.addWidget(placeholder)
        self.__upper_panel_layout = layout
        self.__upper_panel_placeholder = placeholder

    def __build_lower_panel(self, panel: QFrame) -> None:
        """Prepare the plotting area for filtered signal visualisations."""
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(0)
        placeholder = QLabel("Apply a filter to view the waveform")
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setStyleSheet("color: #b0b0b0;")
        layout.addWidget(placeholder)
        self.__lower_panel_layout = layout
        self.__lower_panel_placeholder = placeholder

    def __build_left_panel(self, left_panel: QFrame) -> None:
        """Assemble the widgets for the left-hand panel."""

        def _right_aligned(widget) -> QHBoxLayout:
            """Helping function for alignment."""
            box = QHBoxLayout()
            box.addStretch()
            box.addWidget(widget)
            return box

        layout = QVBoxLayout(left_panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        info_group = QGroupBox("Signal information", left_panel)
        info_group.setObjectName("signalInfoGroup")
        info_layout = QFormLayout(info_group)
        info_layout.setContentsMargins(12, 12, 12, 12)
        info_layout.setSpacing(8)

        self.__signal_info_labels: dict[str, QLabel] = {}
        info_fields = (
            ("name", "File name"),
            ("length", "Signal length"),
            ("samples", "Number of samples"),
            ("sample_duration", "Sample duration"),
        )
        for key, label_text in info_fields:
            label = QLabel(f"{label_text}:")
            value_label = QLabel("-")
            value_label.setAlignment(Qt.AlignmentFlag.AlignRight)
            info_layout.addRow(label, value_label)
            self.__signal_info_labels[key] = value_label

        bandpass_group = QGroupBox("Band-Pass Filter", left_panel)
        bandpass_layout = QFormLayout(bandpass_group)
        bandpass_layout.setContentsMargins(12, 12, 12, 12)
        bandpass_layout.setSpacing(8)

        self.__bandpass.min_hz = QLineEdit()
        self.__bandpass.min_hz.setText("80")
        self.__bandpass.min_hz.setFixedWidth(64)
        bandpass_layout.addRow(
            QLabel("Low Cut (Hz)"),
            _right_aligned(self.__bandpass.min_hz),
        )

        self.__bandpass.max_hz = QLineEdit()
        self.__bandpass.max_hz.setText("8000")
        self.__bandpass.max_hz.setFixedWidth(64)
        bandpass_layout.addRow(
            QLabel("High Cut (Hz)"),
            _right_aligned(self.__bandpass.max_hz),
        )

        self.__bandpass.slope = QComboBox()
        self.__bandpass.slope.addItems(
            [
                "12 (gentle)",
                "24 (medium)",
                "36 (steep)",
                "48 (very steep)",
            ]
        )
        self.__bandpass.slope.setFixedWidth(110)
        bandpass_layout.addRow(
            QLabel("Slope (dB/oct)"),
            _right_aligned(self.__bandpass.slope),
        )

        self.__bandpass.filter_type = QComboBox()
        self.__bandpass.filter_type.addItems(
            ["Butterworth", "Chebyshev I", "Chebyshev II", "Elliptic"]
        )
        self.__bandpass.filter_type.setFixedWidth(110)
        bandpass_layout.addRow(
            QLabel("Filter Type"), _right_aligned(self.__bandpass.filter_type)
        )

        self.__bandpass.apply = QPushButton("Apply")
        self.__bandpass.apply.setFixedWidth(75)
        self.__bandpass.apply.clicked.connect(self.__handle_apply_bandpass)

        button_row_bandpass = QHBoxLayout()
        button_row_bandpass.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_row_bandpass.addWidget(self.__bandpass.apply)

        bandpass_layout.addRow(button_row_bandpass)

        notch_group = QGroupBox("Notch Filter", left_panel)
        notch_layout = QFormLayout(notch_group)
        notch_layout.setContentsMargins(12, 12, 12, 12)
        notch_layout.setSpacing(8)

        self.__notch.target_hz = QLineEdit()
        self.__notch.target_hz.setText("50")
        self.__notch.target_hz.setFixedWidth(64)
        notch_layout.addRow(
            QLabel("Target Frequency (Hz)"),
            _right_aligned(self.__notch.target_hz),
        )

        self.__notch.bandwidth = QLineEdit()
        self.__notch.bandwidth.setText("30")
        self.__notch.bandwidth.setFixedWidth(64)
        notch_layout.addRow(
            QLabel("Bandwidth (Q-Factor)"),
            _right_aligned(self.__notch.bandwidth),
        )

        self.__notch.zero_phase = QCheckBox()
        self.__notch.zero_phase.setChecked(False)
        notch_layout.addRow(
            QLabel("Zero-Phase Mode"),
            _right_aligned(self.__notch.zero_phase),
        )

        self.__notch.apply = QPushButton("Apply")
        self.__notch.apply.setFixedWidth(75)
        self.__notch.apply.clicked.connect(self.__handle_apply_notch)

        button_row_notch = QHBoxLayout()
        button_row_notch.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_row_notch.addWidget(self.__notch.apply)
        notch_layout.addRow(button_row_notch)

        pqe_group = QGroupBox("Parametric Equalizer", left_panel)
        pqe_layout = QFormLayout(pqe_group)
        pqe_layout.setContentsMargins(12, 12, 12, 12)
        pqe_layout.setSpacing(8)

        self.__pqe.target_hz = QLineEdit()
        self.__pqe.target_hz.setText("0")
        self.__pqe.target_hz.setFixedWidth(64)
        pqe_layout.addRow(
            QLabel("Target Frequency (Hz)"),
            _right_aligned(self.__pqe.target_hz),
        )

        self.__pqe.gain = QLineEdit()
        self.__pqe.gain.setText("0")
        self.__pqe.gain.setFixedWidth(64)
        pqe_layout.addRow(
            QLabel("Gain (dB)"),
            _right_aligned(self.__pqe.gain),
        )

        self.__pqe.quality = QLineEdit()
        self.__pqe.quality.setText("0")
        self.__pqe.quality.setFixedWidth(64)
        pqe_layout.addRow(
            QLabel("Q-factor"),
            _right_aligned(self.__pqe.quality),
        )

        self.__pqe.apply = QPushButton("Apply")
        self.__pqe.apply.setFixedWidth(75)
        self.__pqe.apply.clicked.connect(self.__handle_apply_pqe)

        button_row_pqe = QHBoxLayout()
        button_row_pqe.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_row_pqe.addWidget(self.__pqe.apply)
        pqe_layout.addRow(button_row_pqe)

        denoiser_group = QGroupBox("Denoiser", left_panel)
        denoiser_layout = QFormLayout(denoiser_group)
        denoiser_layout.setContentsMargins(12, 12, 12, 12)
        denoiser_layout.setSpacing(8)

        strength = QSlider(orientation=Qt.Orientation.Horizontal)
        strength.setRange(0, 15)
        strength.setTickPosition(QSlider.TickPosition.TicksBelow)
        strength.setTickInterval(3)
        strength.setValue(0)
        strength.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        self.__denoiser.strength = QLineEdit()
        self.__denoiser.strength.setText("0")
        self.__denoiser.strength.setFixedWidth(40)
        self.__denoiser.strength.setReadOnly(True)
        self.__denoiser.strength.setAlignment(Qt.AlignmentFlag.AlignCenter)

        strength.valueChanged.connect(
            lambda value: self.__denoiser.strength.setText(str(value))
        )

        strength_row = QHBoxLayout()
        strength_row.setContentsMargins(0, 0, 0, 0)
        strength_row.addWidget(self.__denoiser.strength)
        strength_row.addWidget(strength, stretch=1)

        strength_container = QWidget()
        strength_container.setLayout(strength_row)

        denoiser_layout.addRow(
            QLabel("Strength"),
            _right_aligned(strength_container),
        )

        self.__denoiser.apply = QPushButton("Apply")
        self.__denoiser.apply.setFixedWidth(75)
        self.__denoiser.apply.clicked.connect(self.__handle_apply_denoiser)

        button_row_denoiser = QHBoxLayout()
        button_row_denoiser.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_row_denoiser.addWidget(self.__denoiser.apply)
        denoiser_layout.addRow(button_row_denoiser)

        apply_all_button = QPushButton("Apply all")
        apply_all_button.setFixedWidth(125)
        apply_all_button.clicked.connect(self.__handle_apply_all_filters)

        reset_button = QPushButton("Reload signal")
        reset_button.setFixedWidth(125)
        reset_button.clicked.connect(self.__handle_reload_signal)

        layout.addWidget(info_group)
        layout.addWidget(bandpass_group)
        layout.addWidget(notch_group)
        layout.addWidget(pqe_group)
        layout.addWidget(denoiser_group)
        layout.addWidget(apply_all_button)
        layout.addWidget(reset_button)
        layout.addStretch(1)
        self.__update_signal_info()

    def __set_upper_panel_placeholder_visible(self, visible: bool) -> None:
        """Show or hide the placeholder label."""
        if self.__upper_panel_placeholder is not None:
            self.__upper_panel_placeholder.setVisible(visible)

    def __set_lower_panel_placeholder_visible(self, visible: bool) -> None:
        """Show or hide the placeholder label in the lower panel."""
        if self.__lower_panel_placeholder is not None:
            self.__lower_panel_placeholder.setVisible(visible)

    def __build_footer(self) -> None:
        """Build footer for the main window."""
        status_bar = QStatusBar(self)
        status_bar.setObjectName("status_bar")
        self.setStatusBar(status_bar)

    def __apply_style_palette(self) -> None:
        """Apply a gray color palette to the layout placeholders."""
        self.setStyleSheet(
            """
            QMainWindow {
                background-color: #1e1e1e;
            }
            #menubar {
                background-color: #3a3a3a;
                border-bottom: 1px solid #3d3d3d;
            }
            #leftPanel {
                background-color: #2a2a2a;
            }
            #upperPanel {
                background-color: #333333;
                border-bottom: 1px solid #3d3d3d;
            }
            #lowerPanel {
                background-color: #2f2f2f;
                border-top: 1px solid #3d3d3d;
            }
            #status_bar {
                background-color: #3a3a3a;
                border-bottom: 1px solid #3d3d3d;
            }
            """
        )

    def __handle_load_file(self) -> None:
        """Open a dialog to select a WAV file and trigger loading."""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select WAV file",
            "",
            "Audio Files (*.wav)",
        )

        if not file_path:
            self.__show_status_message("File load cancelled")
            return

        if not self.__loader.load(file_path):
            self.__show_status_message("Failed to load the file")
            return

        self.__show_status_message(f"Selected file: {Path(file_path).name}")
        self.__update_signal_info()
        self.__display_original_waveform()

    def __handle_save_file(self) -> None:
        """Open a dialog to save the current filtered audio signal as a WAV file."""
        if self.__filtered_signal is None:
            self.__show_status_message("Filter the signal first.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save filtered audio",
            "",
            "WAV Files (*.wav)",
        )

        if self.__loader.save(file_path, self.__filtered_signal, self.__sample_rate):
            self.__show_status_message("The filtered signal was saved")
        else:
            self.__show_status_message(
                "An unexpected error occurred, check logger for more information."
            )

    def __show_status_message(self, message: str) -> None:
        """Display a short-lived message in the status bar."""
        status_bar = self.statusBar()
        if status_bar is not None:
            status_bar.showMessage(message, 5000)

    def __handle_show_waveform(self) -> None:
        """Render the waveform when the menu action is triggered."""
        if not self.__display_original_waveform():
            self.__show_status_message("Load a signal to display its waveform")
        if self.__filtered_signal is not None:
            self.__display_filtered_waveform()

    def __handle_show_dft(self) -> None:
        """Render the DFT when the menu action is triggered."""
        if not self.__display_original_dft():
            self.__show_status_message("Load a signal to display its DFT")
        if self.__filtered_signal is not None:
            self.__display_filtered_dft()

    def __handle_show_spectrogram(self) -> None:
        """Render the DFT when the menu action is triggered."""
        if not self.__display_original_spectrogram():
            self.__show_status_message("Load a signal to display its DFT")
        if self.__filtered_signal is not None:
            self.__display_filtered_spectrogram()

    def __handle_apply_bandpass(self) -> None:
        """Apply band pass filter, when the apply button is triggered."""
        if self.__filtered_signal is not None:
            signal = self.__filtered_signal
        else:
            signal, self.__sample_rate = self.__loader.get_loaded_signal()
        if signal is None or self.__sample_rate is None:
            self.__show_status_message("Load a signal first")
            self.__set_lower_panel_placeholder_visible(True)
            return

        bandpass_filter = Bandpass(
            signal,
            self.__sample_rate,
            self.__bandpass.max_hz.text(),
            self.__bandpass.min_hz.text(),
            self.__bandpass.slope.currentText(),
            self.__bandpass.filter_type.currentText(),
        )
        try:
            self.__filtered_signal = bandpass_filter.apply()
        except ValueError as exc:
            if self.__filtered_waveform_canvas is not None:
                self.__lower_panel_layout.removeWidget(self.__filtered_waveform_canvas)
                self.__filtered_waveform_canvas.setParent(None)
                self.__filtered_waveform_canvas.deleteLater()
            self.__show_status_message(str(exc))
            self.__set_lower_panel_placeholder_visible(True)
            return
        self.__display_filtered_waveform()
        self.__display_original_waveform()
        self.__show_status_message("Band-pass filter applied")

    def __handle_apply_notch(self) -> None:
        """Apply notch filter, when the apply button is triggered."""
        if self.__filtered_signal is not None:
            signal = self.__filtered_signal
        else:
            signal, self.__sample_rate = self.__loader.get_loaded_signal()
        if signal is None or self.__sample_rate is None:
            self.__show_status_message("Load a signal first")
            self.__set_lower_panel_placeholder_visible(True)
            return

        notch_filter = Notch(
            signal,
            self.__sample_rate,
            self.__notch.target_hz.text(),
            self.__notch.bandwidth.text(),
            self.__notch.zero_phase.isChecked(),
        )

        try:
            self.__filtered_signal = notch_filter.apply()
        except ValueError as exc:
            if self.__filtered_waveform_canvas is not None:
                self.__lower_panel_layout.removeWidget(self.__filtered_waveform_canvas)
                self.__filtered_waveform_canvas.setParent(None)
                self.__filtered_waveform_canvas.deleteLater()
            self.__show_status_message(str(exc))
            self.__set_lower_panel_placeholder_visible(True)
            return

        self.__display_filtered_waveform()
        self.__display_original_waveform()
        self.__show_status_message("Notch filter applied")

    def __handle_apply_pqe(self) -> None:
        """Apply ParametricQE, when the apply button is triggered."""
        if self.__filtered_signal is not None:
            signal = self.__filtered_signal
        else:
            signal, self.__sample_rate = self.__loader.get_loaded_signal()
        if signal is None or self.__sample_rate is None:
            self.__show_status_message("Load a signal first")
            self.__set_lower_panel_placeholder_visible(True)
            return

        pqe = ParametricEQ(
            signal,
            self.__sample_rate,
            self.__pqe.target_hz.text(),
            self.__pqe.gain.text(),
            self.__pqe.quality.text(),
        )

        try:
            self.__filtered_signal = pqe.apply()
        except ValueError as exc:
            if self.__filtered_waveform_canvas is not None:
                self.__lower_panel_layout.removeWidget(self.__filtered_waveform_canvas)
                self.__filtered_waveform_canvas.setParent(None)
                self.__filtered_waveform_canvas.deleteLater()
            self.__show_status_message(str(exc))
            self.__set_lower_panel_placeholder_visible(True)
            return

        self.__display_filtered_waveform()
        self.__display_original_waveform()
        self.__show_status_message("ParametricEQ applied")

    def __handle_apply_denoiser(self) -> None:
        """Apply denoiser, when the apply button is triggered."""
        if self.__filtered_signal is not None:
            signal = self.__filtered_signal
        else:
            signal, self.__sample_rate = self.__loader.get_loaded_signal()
        if signal is None or self.__sample_rate is None:
            self.__show_status_message("Load a signal first")
            self.__set_lower_panel_placeholder_visible(True)
            return

        denoiser = Denoiser(
            signal,
            self.__denoiser.strength.text(),
        )

        try:
            self.__filtered_signal = denoiser.apply()
        except ValueError as exc:
            if self.__filtered_waveform_canvas is not None:
                self.__lower_panel_layout.removeWidget(self.__filtered_waveform_canvas)
                self.__filtered_waveform_canvas.setParent(None)
                self.__filtered_waveform_canvas.deleteLater()
            self.__show_status_message(str(exc))
            self.__set_lower_panel_placeholder_visible(True)
            return

        self.__display_filtered_waveform()
        self.__display_original_waveform()
        self.__show_status_message("Denoiser applied")

    def __handle_apply_all_filters(self) -> None:
        """Apply all filters at once."""
        self.__handle_apply_bandpass()
        self.__handle_apply_notch()
        self.__handle_apply_pqe()
        self.__handle_apply_denoiser()
        self.__show_status_message("All filters applied")

    def __handle_reload_signal(self) -> None:
        """Reload signal (delete all applied filters)."""
        self.__filtered_signal = None
        if self.__filtered_waveform_canvas is not None:
            self.__lower_panel_layout.removeWidget(self.__filtered_waveform_canvas)
            self.__filtered_waveform_canvas.setParent(None)
            self.__filtered_waveform_canvas.deleteLater()
            self.__set_lower_panel_placeholder_visible(True)
        self.__show_status_message("Filtered signal deleted")

    def __display_original_waveform(self) -> bool:
        """Draw the waveform for the currently loaded signal."""
        signal, self.__sample_rate = self.__loader.get_loaded_signal()
        if signal is None or self.__sample_rate is None:
            self.__set_upper_panel_placeholder_visible(True)
            return False

        amplitude_range = self.__get_shared_waveform_range()
        figure = self.__graph_factory.build_waveform(
            signal, self.__sample_rate, amplitude_range=amplitude_range
        )
        self.__set_original_plot(figure)
        return True

    def __display_original_dft(self) -> bool:
        """Draw the DFT for the currently loaded signal."""
        signal, self.__sample_rate = self.__loader.get_loaded_signal()
        if signal is None or self.__sample_rate is None:
            self.__set_upper_panel_placeholder_visible(True)
            return False

        max_magnitude = self.__get_shared_dft_limit()
        figure = self.__graph_factory.build_dft(
            signal, self.__sample_rate, max_magnitude=max_magnitude
        )
        self.__set_original_plot(figure)
        return True

    def __display_original_spectrogram(self) -> bool:
        """Draw the DFT for the currently loaded signal."""
        signal, self.__sample_rate = self.__loader.get_loaded_signal()
        if signal is None or self.__sample_rate is None:
            self.__set_upper_panel_placeholder_visible(True)
            return False

        vmin, vmax = self.__get_shared_spectrogram_range()
        figure = self.__graph_factory.build_spectrogram(
            signal, self.__sample_rate, vmin=vmin, vmax=vmax
        )
        self.__set_original_plot(figure)
        return True

    def __set_original_plot(self, figure: Figure) -> None:
        """Attach the matplotlib canvas to the upper panel."""
        if self.__upper_panel_layout is None:
            return

        if self.__waveform_canvas is not None:
            self.__upper_panel_layout.removeWidget(self.__waveform_canvas)
            self.__waveform_canvas.setParent(None)
            self.__waveform_canvas.deleteLater()

        canvas = FigureCanvas(figure)
        canvas.setStyleSheet("background-color: transparent;")
        self.__upper_panel_layout.addWidget(canvas)
        self.__waveform_canvas = canvas
        self.__set_upper_panel_placeholder_visible(False)

    def __display_filtered_waveform(self) -> None:
        """Draw the waveform for the filtered signal in the lower panel."""
        amplitude_range = self.__get_shared_waveform_range()
        figure = self.__graph_factory.build_waveform(
            self.__filtered_signal,
            self.__sample_rate,
            amplitude_range=amplitude_range,
        )
        self.__set_filtered_plot(figure)

    def __display_filtered_dft(self) -> None:
        """Draw the DFT for the filtered signal in the lower panel."""
        max_magnitude = self.__get_shared_dft_limit()
        figure = self.__graph_factory.build_dft(
            self.__filtered_signal,
            self.__sample_rate,
            max_magnitude=max_magnitude,
        )
        self.__set_filtered_plot(figure)

    def __display_filtered_spectrogram(self) -> None:
        """Draw the Spectrogram for the filtered signal in the lower panel."""
        vmin, vmax = self.__get_shared_spectrogram_range()
        figure = self.__graph_factory.build_spectrogram(
            self.__filtered_signal, self.__sample_rate, vmin=vmin, vmax=vmax
        )
        self.__set_filtered_plot(figure)

    def __get_signals_for_scaling(self) -> list[np.ndarray]:
        """Return available signals for scaling purposes."""
        signals: list[np.ndarray] = []
        original_signal, _ = self.__loader.get_loaded_signal()
        if original_signal is not None:
            signals.append(original_signal)
        if self.__filtered_signal is not None:
            signals.append(self.__filtered_signal)
        return signals

    def __get_shared_dft_limit(self) -> float | None:
        """Return a shared maximum magnitude for DFT plots if available."""
        signals = self.__get_signals_for_scaling()
        if not signals:
            return None
        return max(
            self.__graph_factory.get_dft_magnitude(signal).max() for signal in signals
        )

    def __get_shared_spectrogram_range(self) -> tuple[float | None, float | None]:
        """Return shared vmin/vmax values for spectrogram color scales."""
        signals = self.__get_signals_for_scaling()
        if not signals:
            return (None, None)

        min_values = []
        max_values = []
        for signal in signals:
            spectrogram = self.__graph_factory.get_spectrogram_db(signal)
            min_values.append(spectrogram.min())
            max_values.append(spectrogram.max())

        return (min(min_values), max(max_values))

    def __get_shared_waveform_range(self) -> tuple[float | None, float | None] | None:
        """Return shared ymin/ymax values for waveform plots."""
        signals = self.__get_signals_for_scaling()
        if not signals:
            return None

        min_value = min(signal.min() for signal in signals)
        max_value = max(signal.max() for signal in signals)
        return (min_value, max_value)

    def __set_filtered_plot(self, figure: Figure) -> None:
        """Attach the matplotlib canvas to the lower panel."""
        if self.__lower_panel_layout is None:
            return

        if self.__filtered_waveform_canvas is not None:
            self.__lower_panel_layout.removeWidget(self.__filtered_waveform_canvas)
            self.__filtered_waveform_canvas.setParent(None)
            self.__filtered_waveform_canvas.deleteLater()

        canvas = FigureCanvas(figure)
        canvas.setStyleSheet("background-color: transparent;")
        self.__lower_panel_layout.addWidget(canvas)
        self.__filtered_waveform_canvas = canvas
        self.__set_lower_panel_placeholder_visible(False)

    def __update_signal_info(self) -> None:
        """Refresh the signal info labels using the loader data."""
        if not hasattr(self, "_MainWindow__signal_info_labels"):
            return

        props = self.__loader.get_signal_props()
        if props is None:
            props = (None, None, None, None)

        name, length, samples, sample_duration = props

        display_values = {
            "name": name or "-",
            "length": f"{length:.3f} s" if length is not None else "-",
            "samples": f"{samples:,}" if samples is not None else "-",
            "sample_duration": (
                f"{sample_duration:.6f} s" if sample_duration is not None else "-"
            ),
        }

        for key, value in display_values.items():
            label = self.__signal_info_labels.get(key)
            if label is not None:
                label.setText(value)
