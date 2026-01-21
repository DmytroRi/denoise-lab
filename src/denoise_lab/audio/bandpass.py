"""Implementation of the band pass filter."""

import numpy as np
from scipy.signal import butter, cheby1, cheby2, ellip, filtfilt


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
        self.__slope_db = int(slope[:2])
        self.__kind = kind.lower()

    def apply(self) -> np.ndarray:
        """Apply filter."""
        nyquist = 0.5 * self.__sample_rate
        if self.__min_hz <= 0 or self.__max_hz <= 0:
            raise ValueError("Cutoff frequencies must be positive")

        if self.__min_hz >= self.__max_hz:
            raise ValueError("Low cut frequency must be below the high cut frequency")

        if self.__min_hz >= nyquist:
            raise ValueError("Low cut frequency must be below the Nyquist frequency")

        max_hz = min(self.__max_hz, nyquist * 0.999)
        low = self.__min_hz / nyquist
        high = max_hz / nyquist

        order = max(1, self.__slope_db // 6)

        if self.__kind == "butterworth":
            b, a = butter(order, [low, high], btype="band")
        elif self.__kind == "chebyshev i":
            b, a = cheby1(order, 1, [low, high], btype="band")
        elif self.__kind == "chebyshev ii":
            b, a = cheby2(order, 20, [low, high], btype="band")
        elif self.__kind == "elliptic":
            b, a = ellip(order, 1, 40, [low, high], btype="band")
        else:
            raise ValueError(f"Unsupported filter type: {self.__kind}")

        filtered = filtfilt(b, a, self.__signal)

        if not np.all(np.isfinite(filtered)):
            raise ValueError(
                "Filter produced invalid values; check the cutoff settings"
            )

        return filtered
