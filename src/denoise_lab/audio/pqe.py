"""Implementation of the ParametricEQ."""

import numpy as np
from scipy.signal import filtfilt


class ParametricEQ:
    """ParametricEQ functionality."""

    def __init__(
        self,
        signal: np.ndarray,
        sr: int,
        target_hz: str,
        gain_db: str,
        q_factor: str,
    ) -> None:
        """Initialize the ParametricEQ"""
        self.__signal = signal
        self.__sample_rate = sr
        self.__target_hz = float(target_hz)
        self.__gain_db = float(gain_db)
        self.__q = float(q_factor)

    def apply(self) -> np.ndarray:
        """Apply the parametric EQ and return the filtered signal."""
        nyquist = 0.5 * self.__sample_rate

        if self.__target_hz <= 0:
            raise ValueError("Target frequency must be positive")

        if self.__target_hz >= nyquist:
            raise ValueError("Target frequency must be below the Nyquist frequency")

        if self.__q <= 0:
            raise ValueError("Q-factor must be positive")

        # Convert gain in dB to amplitude ratio
        A = 10.0 ** (self.__gain_db / 40.0)

        # Normalized angular frequency
        w0 = 2.0 * np.pi * self.__target_hz / self.__sample_rate
        cos_w0 = np.cos(w0)
        sin_w0 = np.sin(w0)

        alpha = sin_w0 / (2.0 * self.__q)

        # Peaking EQ (RBJ cookbook)
        b0 = 1.0 + alpha * A
        b1 = -2.0 * cos_w0
        b2 = 1.0 - alpha * A
        a0 = 1.0 + alpha / A
        a1 = -2.0 * cos_w0
        a2 = 1.0 - alpha / A

        # Normalize coefficients so that a0 = 1
        b = np.array([b0 / a0, b1 / a0, b2 / a0], dtype=float)
        a = np.array([1.0, a1 / a0, a2 / a0], dtype=float)

        # Zero-phase filtering (like your bandpass)
        filtered = filtfilt(b, a, self.__signal)

        if not np.all(np.isfinite(filtered)):
            raise ValueError(
                "Parametric EQ produced invalid values; check frequency, gain, or Q"
            )

        return filtered
