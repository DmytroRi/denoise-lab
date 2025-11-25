"""Implementation of the notch filter."""

import numpy as np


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
