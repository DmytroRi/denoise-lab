from dataclasses import dataclass
from typing import Callable

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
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

from denoise_lab.data_containers import (
    BandpassWidgets,
    DenoiserWidgets,
    NotchWidgets,
    PQEWidgets,
)


@dataclass
class MenuActions:
    """Actions exposed by the menu bar."""

    load_file: QAction
    save_file: QAction
    show_waveform: QAction
    show_dft: QAction
    show_spectrogram: QAction


@dataclass
class PlotPanel:
    """Container for plot panel widgets."""

    layout: QVBoxLayout
    placeholder: QLabel


@dataclass
class ControlPanel:
    """Container for the left-hand control panel."""

    signal_info_labels: dict[str, QLabel]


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


class PlotPanelBuilder:
    """Factory for building plot panels."""

    def __init__(self, placeholder_text: str) -> None:
        self._placeholder_text = placeholder_text

    def build(self, panel: QFrame) -> PlotPanel:
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(0)

        placeholder = QLabel(self._placeholder_text)
        placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        placeholder.setStyleSheet("color: #b0b0b0;")
        layout.addWidget(placeholder)

        return PlotPanel(layout=layout, placeholder=placeholder)


class ControlPanelBuilder:
    """Factory for assembling the left-hand control panel widgets."""

    def __init__(self) -> None:
        self._bandpass = BandpassWidgets()
        self._notch = NotchWidgets()
        self._pqe = PQEWidgets()
        self._denoiser = DenoiserWidgets()

    def _right_aligned(self, widget) -> QHBoxLayout:
        box = QHBoxLayout()
        box.addStretch()
        box.addWidget(widget)
        return box

    def _build_bandpass(self, parent: QWidget, on_apply) -> QGroupBox:
        bandpass_group = QGroupBox("Band-Pass Filter", parent)
        bandpass_layout = QFormLayout(bandpass_group)
        bandpass_layout.setContentsMargins(12, 12, 12, 12)
        bandpass_layout.setSpacing(8)

        self._bandpass.min_hz = QLineEdit()
        self._bandpass.min_hz.setText("80")
        self._bandpass.min_hz.setFixedWidth(64)
        bandpass_layout.addRow(
            QLabel("Low Cut (Hz)"),
            self._right_aligned(self._bandpass.min_hz),
        )

        self._bandpass.max_hz = QLineEdit()
        self._bandpass.max_hz.setText("8000")
        self._bandpass.max_hz.setFixedWidth(64)
        bandpass_layout.addRow(
            QLabel("High Cut (Hz)"),
            self._right_aligned(self._bandpass.max_hz),
        )

        self._bandpass.slope = QComboBox()
        self._bandpass.slope.addItems(
            [
                "12 (gentle)",
                "24 (medium)",
                "36 (steep)",
                "48 (very steep)",
            ]
        )
        self._bandpass.slope.setFixedWidth(110)
        bandpass_layout.addRow(
            QLabel("Slope (dB/oct)"),
            self._right_aligned(self._bandpass.slope),
        )

        self._bandpass.filter_type = QComboBox()
        self._bandpass.filter_type.addItems(
            ["Butterworth", "Chebyshev I", "Chebyshev II", "Elliptic"]
        )
        self._bandpass.filter_type.setFixedWidth(110)
        bandpass_layout.addRow(
            QLabel("Filter Type"),
            self._right_aligned(self._bandpass.filter_type),
        )

        self._bandpass.apply = QPushButton("Apply")
        self._bandpass.apply.setFixedWidth(75)
        self._bandpass.apply.clicked.connect(on_apply)

        button_row_bandpass = QHBoxLayout()
        button_row_bandpass.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_row_bandpass.addWidget(self._bandpass.apply)
        bandpass_layout.addRow(button_row_bandpass)

        return bandpass_group

    def _build_notch(self, parent: QWidget, on_apply) -> QGroupBox:
        notch_group = QGroupBox("Notch Filter", parent)
        notch_layout = QFormLayout(notch_group)
        notch_layout.setContentsMargins(12, 12, 12, 12)
        notch_layout.setSpacing(8)

        self._notch.target_hz = QLineEdit()
        self._notch.target_hz.setText("50")
        self._notch.target_hz.setFixedWidth(64)
        notch_layout.addRow(
            QLabel("Target Frequency (Hz)"),
            self._right_aligned(self._notch.target_hz),
        )

        self._notch.bandwidth = QLineEdit()
        self._notch.bandwidth.setText("30")
        self._notch.bandwidth.setFixedWidth(64)
        notch_layout.addRow(
            QLabel("Bandwidth (Q-Factor)"),
            self._right_aligned(self._notch.bandwidth),
        )

        self._notch.zero_phase = QCheckBox()
        self._notch.zero_phase.setChecked(False)
        notch_layout.addRow(
            QLabel("Zero-Phase Mode"),
            self._right_aligned(self._notch.zero_phase),
        )

        self._notch.apply = QPushButton("Apply")
        self._notch.apply.setFixedWidth(75)
        self._notch.apply.clicked.connect(on_apply)

        button_row_notch = QHBoxLayout()
        button_row_notch.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_row_notch.addWidget(self._notch.apply)
        notch_layout.addRow(button_row_notch)

        return notch_group

    def _build_pqe(self, parent: QWidget, on_apply) -> QGroupBox:
        pqe_group = QGroupBox("Parametric Equalizer", parent)
        pqe_layout = QFormLayout(pqe_group)
        pqe_layout.setContentsMargins(12, 12, 12, 12)
        pqe_layout.setSpacing(8)

        self._pqe.target_hz = QLineEdit()
        self._pqe.target_hz.setText("0")
        self._pqe.target_hz.setFixedWidth(64)
        pqe_layout.addRow(
            QLabel("Target Frequency (Hz)"),
            self._right_aligned(self._pqe.target_hz),
        )

        self._pqe.gain = QLineEdit()
        self._pqe.gain.setText("0")
        self._pqe.gain.setFixedWidth(64)
        pqe_layout.addRow(
            QLabel("Gain (dB)"),
            self._right_aligned(self._pqe.gain),
        )

        self._pqe.quality = QLineEdit()
        self._pqe.quality.setText("0")
        self._pqe.quality.setFixedWidth(64)
        pqe_layout.addRow(
            QLabel("Q-factor"),
            self._right_aligned(self._pqe.quality),
        )

        self._pqe.apply = QPushButton("Apply")
        self._pqe.apply.setFixedWidth(75)
        self._pqe.apply.clicked.connect(on_apply)

        button_row_pqe = QHBoxLayout()
        button_row_pqe.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_row_pqe.addWidget(self._pqe.apply)
        pqe_layout.addRow(button_row_pqe)

        return pqe_group

    def _build_denoiser(self, parent: QWidget, on_apply) -> QGroupBox:
        denoiser_group = QGroupBox("Denoiser", parent)
        denoiser_layout = QFormLayout(denoiser_group)
        denoiser_layout.setContentsMargins(12, 12, 12, 12)
        denoiser_layout.setSpacing(8)

        strength_slider = QSlider(orientation=Qt.Orientation.Horizontal)
        strength_slider.setRange(0, 15)
        strength_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        strength_slider.setTickInterval(3)
        strength_slider.setValue(0)
        strength_slider.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed,
        )

        self._denoiser.strength = QLineEdit()
        self._denoiser.strength.setText("0")
        self._denoiser.strength.setFixedWidth(40)
        self._denoiser.strength.setReadOnly(True)
        self._denoiser.strength.setAlignment(Qt.AlignmentFlag.AlignCenter)

        strength_slider.valueChanged.connect(
            lambda value: self._denoiser.strength.setText(str(value))
        )

        strength_row = QHBoxLayout()
        strength_row.setContentsMargins(0, 0, 0, 0)
        strength_row.addWidget(self._denoiser.strength)
        strength_row.addWidget(strength_slider, stretch=1)

        strength_container = QWidget()
        strength_container.setLayout(strength_row)

        denoiser_layout.addRow(
            QLabel("Strength"),
            self._right_aligned(strength_container),
        )

        self._denoiser.apply = QPushButton("Apply")
        self._denoiser.apply.setFixedWidth(75)
        self._denoiser.apply.clicked.connect(on_apply)

        button_row_denoiser = QHBoxLayout()
        button_row_denoiser.setAlignment(Qt.AlignmentFlag.AlignCenter)
        button_row_denoiser.addWidget(self._denoiser.apply)
        denoiser_layout.addRow(button_row_denoiser)

        return denoiser_group

    def build(
        self,
        left_panel: QFrame,
        on_apply_bandpass,
        on_apply_notch,
        on_apply_pqe,
        on_apply_denoiser,
        on_apply_all,
        on_reload_signal,
    ) -> ControlPanel:
        layout = QVBoxLayout(left_panel)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        info_group = QGroupBox("Signal information", left_panel)
        info_group.setObjectName("signalInfoGroup")
        info_layout = QFormLayout(info_group)
        info_layout.setContentsMargins(12, 12, 12, 12)
        info_layout.setSpacing(8)

        signal_info_labels: dict[str, QLabel] = {}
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
            signal_info_labels[key] = value_label

        layout.addWidget(info_group)
        layout.addWidget(self._build_bandpass(left_panel, on_apply_bandpass))
        layout.addWidget(self._build_notch(left_panel, on_apply_notch))
        layout.addWidget(self._build_pqe(left_panel, on_apply_pqe))
        layout.addWidget(self._build_denoiser(left_panel, on_apply_denoiser))

        apply_all_button = QPushButton("Apply all")
        apply_all_button.setFixedWidth(125)
        apply_all_button.clicked.connect(on_apply_all)

        reset_button = QPushButton("Reload signal")
        reset_button.setFixedWidth(125)
        reset_button.clicked.connect(on_reload_signal)

        layout.addWidget(apply_all_button)
        layout.addWidget(reset_button)
        layout.addStretch(1)

        return ControlPanel(signal_info_labels=signal_info_labels)

    @property
    def bandpass_widgets(self) -> BandpassWidgets:
        return self._bandpass

    @property
    def notch_widgets(self) -> NotchWidgets:
        return self._notch

    @property
    def pqe_widgets(self) -> PQEWidgets:
        return self._pqe

    @property
    def denoiser_widgets(self) -> DenoiserWidgets:
        return self._denoiser


class FooterBuilder:
    """Factory for building the footer/status bar."""

    def build(self, window: QMainWindow) -> None:
        status_bar = QStatusBar(window)
        status_bar.setObjectName("status_bar")
        window.setStatusBar(status_bar)
