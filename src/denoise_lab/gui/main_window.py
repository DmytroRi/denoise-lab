from pathlib import Path
from typing import Literal

import numpy as np
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
)

from denoise_lab.audio.bandpass import Bandpass
from denoise_lab.audio.denoiser import Denoiser
from denoise_lab.audio.notch import Notch
from denoise_lab.audio.pqe import ParametricEQ
from denoise_lab.audio.visualizer import AudioGraphFactory
from denoise_lab.data_containers import (
    BandpassWidgets,
    DenoiserWidgets,
    NotchWidgets,
    PQEWidgets,
)
from denoise_lab.gui.ui_builders import (
    ControlPanel,
    ControlPanelBuilder,
    FooterBuilder,
    MenuActions,
    MenuBarBuilder,
    PlotPanel,
    PlotPanelBuilder,
)
from denoise_lab.io import AudioFileLoader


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
        self.__waveform_canvas: FigureCanvas | None = None
        self.__filtered_waveform_canvas: FigureCanvas | None = None
        self.__upper_panel: PlotPanel | None = None
        self.__lower_panel: PlotPanel | None = None
        self.__menu_actions: MenuActions | None = None
        self.__control_panel: ControlPanel | None = None
        self.__bandpass = BandpassWidgets()
        self.__notch = NotchWidgets()
        self.__pqe = PQEWidgets()
        self.__denoiser = DenoiserWidgets()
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
        self.__build_central_layout()
        menubar_builder = MenuBarBuilder()
        self.__menu_actions = menubar_builder.build(
            self,
            handle_load_file=self.__handle_load_file,
            handle_save_file=self.__handle_save_file,
            handle_show_waveform=self.__handle_show_waveform,
            handle_show_dft=self.__handle_show_dft,
            handle_show_spectrogram=self.__handle_show_spectrogram,
        )
        FooterBuilder().build(self)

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
        control_panel_builder = ControlPanelBuilder()
        self.__control_panel = control_panel_builder.build(
            left_panel,
            on_apply_bandpass=self.__handle_apply_bandpass,
            on_apply_notch=self.__handle_apply_notch,
            on_apply_pqe=self.__handle_apply_pqe,
            on_apply_denoiser=self.__handle_apply_denoiser,
            on_apply_all=self.__handle_apply_all_filters,
            on_reload_signal=self.__handle_reload_signal,
        )
        self.__bandpass = control_panel_builder.bandpass_widgets
        self.__notch = control_panel_builder.notch_widgets
        self.__pqe = control_panel_builder.pqe_widgets
        self.__denoiser = control_panel_builder.denoiser_widgets

        right_panel = QFrame(central_widget)
        right_panel_layout = QVBoxLayout(right_panel)
        right_panel_layout.setContentsMargins(0, 0, 0, 0)
        right_panel_layout.setSpacing(0)

        upper_panel = QFrame(right_panel)
        upper_panel.setObjectName("upperPanel")
        upper_panel.setFrameShape(QFrame.Shape.StyledPanel)
        upper_panel_builder = PlotPanelBuilder(
            "Load an audio signal to view the waveform"
        )
        self.__upper_panel = upper_panel_builder.build(upper_panel)

        lower_panel = QFrame(right_panel)
        lower_panel.setObjectName("lowerPanel")
        lower_panel.setFrameShape(QFrame.Shape.StyledPanel)
        lower_panel_builder = PlotPanelBuilder("Apply a filter to view the waveform")
        self.__lower_panel = lower_panel_builder.build(lower_panel)

        right_panel_layout.addWidget(upper_panel, stretch=1)
        right_panel_layout.addWidget(lower_panel, stretch=1)

        central_layout.addWidget(left_panel)
        central_layout.addWidget(right_panel)
        central_layout.setStretch(0, 1)
        central_layout.setStretch(1, 3)
        self.setCentralWidget(central_widget)

        self.__update_signal_info()
        self.__apply_style_palette()

    def __set_upper_panel_placeholder_visible(self, visible: bool) -> None:
        """Show or hide the placeholder label."""
        if self.__upper_panel is not None:
            self.__upper_panel.placeholder.setVisible(visible)

    def __set_lower_panel_placeholder_visible(self, visible: bool) -> None:
        """Show or hide the placeholder label in the lower panel."""
        if self.__lower_panel is not None:
            self.__lower_panel.placeholder.setVisible(visible)

    def __clear_filtered_waveform_canvas(self, show_placeholder: bool = False) -> None:
        """Detach and delete the filtered waveform canvas safely."""
        if self.__filtered_waveform_canvas is None or self.__lower_panel is None:
            return

        self.__lower_panel.layout.removeWidget(self.__filtered_waveform_canvas)
        self.__filtered_waveform_canvas.setParent(None)
        self.__filtered_waveform_canvas.deleteLater()
        self.__filtered_waveform_canvas = None

        if show_placeholder:
            self.__set_lower_panel_placeholder_visible(True)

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
            self.__clear_filtered_waveform_canvas(show_placeholder=True)
            self.__show_status_message(str(exc))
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
            self.__clear_filtered_waveform_canvas(show_placeholder=True)
            self.__show_status_message(str(exc))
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
            self.__clear_filtered_waveform_canvas(show_placeholder=True)
            self.__show_status_message(str(exc))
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
            self.__clear_filtered_waveform_canvas(show_placeholder=True)
            self.__show_status_message(str(exc))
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
        self.__clear_filtered_waveform_canvas(show_placeholder=True)
        self.__show_status_message("Filtered signal deleted")

    def __display_original_waveform(self) -> bool:
        """Draw the waveform for the currently loaded signal."""
        return self.__display_plot(target="original", plot_type="waveform")

    def __display_original_dft(self) -> bool:
        """Draw the DFT for the currently loaded signal."""
        return self.__display_plot(target="original", plot_type="dft")

    def __display_original_spectrogram(self) -> bool:
        """Draw the spectrogram for the currently loaded signal."""
        return self.__display_plot(target="original", plot_type="spectrogram")

    def __display_filtered_waveform(self) -> bool:
        """Draw the waveform for the filtered signal in the lower panel."""
        return self.__display_plot(target="filtered", plot_type="waveform")

    def __display_filtered_dft(self) -> bool:
        """Draw the DFT for the filtered signal in the lower panel."""
        return self.__display_plot(target="filtered", plot_type="dft")

    def __display_filtered_spectrogram(self) -> bool:
        """Draw the spectrogram for the filtered signal in the lower panel."""
        return self.__display_plot(target="filtered", plot_type="spectrogram")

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

    def __display_plot(
        self,
        *,
        target: Literal["original", "filtered"],
        plot_type: Literal["waveform", "dft", "spectrogram"],
    ) -> bool:
        """Render a plot on the requested panel and manage its canvas lifecycle."""
        signal, sample_rate = self.__get_signal_for_target(target)
        if signal is None or sample_rate is None:
            self.__set_placeholder_visibility(target, True)
            return False

        figure = self.__build_plot_figure(plot_type, signal, sample_rate)
        self.__set_plot_canvas(target, figure)
        return True

    def __get_signal_for_target(
        self, target: Literal["original", "filtered"]
    ) -> tuple[np.ndarray | None, int | None]:
        """Return the appropriate signal and sample rate for a plot target."""
        if target == "original":
            signal, self.__sample_rate = self.__loader.get_loaded_signal()
            return signal, self.__sample_rate

        return self.__filtered_signal, self.__sample_rate

    def __build_plot_figure(
        self,
        plot_type: Literal["waveform", "dft", "spectrogram"],
        signal: np.ndarray,
        sample_rate: int,
    ) -> Figure:
        """Construct a matplotlib figure for the given plot type."""
        if plot_type == "waveform":
            amplitude_range = self.__get_shared_waveform_range()
            return self.__graph_factory.build_waveform(
                signal, sample_rate, amplitude_range=amplitude_range
            )

        if plot_type == "dft":
            max_magnitude = self.__get_shared_dft_limit()
            return self.__graph_factory.build_dft(
                signal, sample_rate, max_magnitude=max_magnitude
            )

        vmin, vmax = self.__get_shared_spectrogram_range()
        return self.__graph_factory.build_spectrogram(
            signal, sample_rate, vmin=vmin, vmax=vmax
        )

    def __set_plot_canvas(
        self, target: Literal["original", "filtered"], figure: Figure
    ) -> None:
        """Attach the matplotlib canvas to the requested plot panel."""
        panel = self.__get_plot_panel(target)
        if panel is None:
            return

        if target == "original":
            if self.__waveform_canvas is not None:
                panel.layout.removeWidget(self.__waveform_canvas)
                self.__waveform_canvas.setParent(None)
                self.__waveform_canvas.deleteLater()
        else:
            self.__clear_filtered_waveform_canvas()

        canvas = FigureCanvas(figure)
        canvas.setStyleSheet("background-color: transparent;")
        panel.layout.addWidget(canvas)
        if target == "original":
            self.__waveform_canvas = canvas
        else:
            self.__filtered_waveform_canvas = canvas
        self.__set_placeholder_visibility(target, False)

    def __get_plot_panel(
        self, target: Literal["original", "filtered"]
    ) -> PlotPanel | None:
        """Return the target panel for a plot target."""
        if target == "original":
            return self.__upper_panel

        return self.__lower_panel

    def __set_placeholder_visibility(
        self, target: Literal["original", "filtered"], visible: bool
    ) -> None:
        """Toggle placeholder visibility for the requested plot target."""
        if target == "original":
            self.__set_upper_panel_placeholder_visible(visible)
            return

        self.__set_lower_panel_placeholder_visible(visible)

    def __update_signal_info(self) -> None:
        """Refresh the signal info labels using the loader data."""
        if self.__control_panel is None:
            return

        signal_info_labels = self.__control_panel.signal_info_labels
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
            label = signal_info_labels.get(key)
            if label is not None:
                label.setText(value)
