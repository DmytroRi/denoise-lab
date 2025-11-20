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

    def build_waveform(self, signal: np.ndarray, sample_rate: int) -> Figure:
        """Return a matplotlib figure containing the waveform."""
        if signal is None or sample_rate is None:
            raise ValueError("Signal and sample rate must be provided")

        figure = Figure(facecolor=self.background_color, layout="constrained")
        axis = figure.add_subplot(111)
        times = librosa.times_like(signal, sr=sample_rate)
        axis.plot(times, signal, color=self.foreground_color, linewidth=0.8)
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

    def build_dft(self, signal: np.ndarray, sample_rate: int) -> Figure:
        """Return a matplotlib figure containing the DFT."""
        if signal is None or sample_rate is None:
            raise ValueError("Signal and sample rate must be provided")

        ft = np.fft.fft(signal)
        magnitude_spectrum = np.abs(ft)
        frequency = np.linspace(0, sample_rate, len(magnitude_spectrum))
        num_frequency_bins = int(len(frequency) * 0.1)

        figure = Figure(facecolor=self.background_color, layout="constrained")
        axis = figure.add_subplot(111)

        axis.plot(
            frequency[:num_frequency_bins],
            magnitude_spectrum[:num_frequency_bins],
            color=self.foreground_color,
            linewidth=0.8,
        )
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
