"""Implementation of the notch filter."""

import numpy as np
from scipy.signal import filtfilt, iirnotch, lfilter


class Notch:
    """Notch filter functionality."""

    def __init__(
        self,
        signal: np.ndarray,
        sr: int,
        target_hz: str,
        q_factor: str,
        zero_phase: bool = False,
    ) -> None:
        """Initialize the notch filter."""
        self.__signal = signal
        self.__sample_rate = sr
        self.__target_hz = float(target_hz)
        self.__q = float(q_factor)
        self.__zero_phase = zero_phase

    def apply(self) -> np.ndarray:
        """Apply the notch filter and return the filtered signal."""
        nyquist = 0.5 * self.__sample_rate

        if self.__target_hz <= 0:
            raise ValueError("Target frequency must be positive")

        if self.__target_hz >= nyquist:
            raise ValueError("Target frequency must be below the Nyquist frequency")

        if self.__q <= 0:
            raise ValueError("Q-factor must be positive")

        # Design IIR notch filter; w0 is given in Hz when fs is passed.
        b, a = iirnotch(
            w0=self.__target_hz,
            Q=self.__q,
            fs=self.__sample_rate,
        )

        if self.__zero_phase:
            filtered = filtfilt(b, a, self.__signal)
        else:
            filtered = lfilter(b, a, self.__signal)

        if not np.all(np.isfinite(filtered)):
            raise ValueError(
                "Notch filter produced invalid values; check the frequency/Q settings"
            )

        return filtered
