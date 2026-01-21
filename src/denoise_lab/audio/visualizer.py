"""Audio plotting helpers backed by librosa."""

from __future__ import annotations

from dataclasses import dataclass

import librosa
import numpy as np
from matplotlib.figure import Figure


@dataclass
class AudioGraphFactory:
    """Factory responsible for building audio related matplotlib figures."""

    background_color: str = "#333333"
    foreground_color: str = "#4fc3f7"
    frame_size: int = 2048
    hop_size: int = 512

    def build_waveform(
        self,
        signal: np.ndarray,
        sample_rate: int,
        amplitude_range: tuple[float | None, float | None] | None = None,
    ) -> Figure:
        """Return a matplotlib figure containing the waveform."""
        if signal is None or sample_rate is None:
            raise ValueError("Signal and sample rate must be provided")

        figure = Figure(facecolor=self.background_color, layout="constrained")
        axis = figure.add_subplot(111)
        times = librosa.times_like(signal, sr=sample_rate)
        axis.plot(times, signal, color=self.foreground_color, linewidth=0.8)
        if amplitude_range is not None and all(
            val is not None for val in amplitude_range
        ):
            axis.set_ylim(*amplitude_range)
        axis.set_xlabel("Time [s]", color="white")
        axis.set_ylabel("Amplitude", color="white")
        axis.set_facecolor(self.background_color)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)

        axis.tick_params(colors="white", which="both")

        axis.xaxis.label.set_color("white")
        axis.yaxis.label.set_color("white")

        axis.grid(color="white", alpha=0.2)
        return figure

    def get_dft_magnitude(self, signal: np.ndarray) -> np.ndarray:
        """Return the magnitude spectrum for the provided signal."""
        ft = np.fft.fft(signal)
        return np.abs(ft)

    def build_dft(
        self,
        signal: np.ndarray,
        sample_rate: int,
        max_magnitude: float | None = None,
    ) -> Figure:
        """Return a matplotlib figure containing the DFT."""
        if signal is None or sample_rate is None:
            raise ValueError("Signal and sample rate must be provided")

        magnitude_spectrum = self.get_dft_magnitude(signal)
        frequency = np.linspace(0, sample_rate, len(magnitude_spectrum))
        num_frequency_bins = int(len(frequency) * 0.1)
        magnitude_limit = max_magnitude or magnitude_spectrum.max()

        figure = Figure(facecolor=self.background_color, layout="constrained")
        axis = figure.add_subplot(111)

        axis.plot(
            frequency[:num_frequency_bins],
            magnitude_spectrum[:num_frequency_bins],
            color=self.foreground_color,
            linewidth=0.8,
        )
        axis.set_ylim(0, magnitude_limit)
        axis.set_xlabel("Frequency (Hz)", color="white")
        axis.set_ylabel("Magnitude (A.U.)", color="white")
        axis.set_facecolor(self.background_color)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)

        axis.tick_params(colors="white", which="both")

        axis.xaxis.label.set_color("white")
        axis.yaxis.label.set_color("white")

        axis.grid(color="white", alpha=0.2)
        return figure

    def get_spectrogram_db(self, signal: np.ndarray) -> np.ndarray:
        """Return the power spectrogram in dB for the provided signal."""
        signal_stft = librosa.stft(
            signal, n_fft=self.frame_size, hop_length=self.hop_size
        )
        return librosa.power_to_db(np.abs(signal_stft) ** 2)

    def build_spectrogram(
        self,
        signal: np.ndarray,
        sample_rate: int,
        vmin: float | None = None,
        vmax: float | None = None,
    ) -> Figure:
        """Return a matplotlib figure containing the DFT."""
        if signal is None or sample_rate is None:
            raise ValueError("Signal and sample rate must be provided")

        signal_y = self.get_spectrogram_db(signal)
        vmin_value = signal_y.min() if vmin is None else vmin
        vmax_value = signal_y.max() if vmax is None else vmax

        figure = Figure(facecolor=self.background_color, layout="constrained")
        axis = figure.add_subplot(111)

        # Draw spectrogram
        spec_img = librosa.display.specshow(
            signal_y,
            sr=sample_rate,
            hop_length=self.hop_size,
            x_axis="time",
            y_axis="log",
            ax=axis,
            vmin=vmin_value,
            vmax=vmax_value,
        )

        axis.set_facecolor(self.background_color)
        axis.tick_params(colors="white", which="both")
        axis.xaxis.label.set_color("white")
        axis.yaxis.label.set_color("white")

        # Attach colorbar
        cbar = figure.colorbar(spec_img, ax=axis, format="%+2.f")
        cbar.ax.yaxis.set_tick_params(color="white", labelcolor="white")
        cbar.ax.yaxis.label.set_color("white")

        return figure
