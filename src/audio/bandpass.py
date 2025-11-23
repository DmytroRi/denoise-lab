"""Implementation of the band pass filter."""

import numpy as np
from scipy.signal import butter, filtfilt


class Bandpass:
    """Band pass filter functionality."""

    def __init__(
        self,
        signal: np.ndarray,
        sr: int,
        max_hz: str,
        min_hz: str,
        slope: str,
        kind: str,
    ) -> None:
        """Initialize the band pass filter."""
        self.__signal = signal
        self.__sample_rate = sr
        self.__max_hz = int(max_hz)
        self.__min_hz = int(min_hz)
        self.__slope = int(slope[:2])
        self.__kind = kind.lower()

    def apply(self) -> np.ndarray:
        """Apply filter."""
        nyquist = 0.5 * self.__sample_rate
        low = self.__min_hz / nyquist
        high = self.__max_hz / nyquist

        if self.__kind == "butterworth":
            b, a = butter(self.__slope, [low, high], btype="band")

        filtered = filtfilt(b, a, self.__signal)

        return filtered
