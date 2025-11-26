"""Implementation of the ParametricEQ."""

import numpy as np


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

        self.__signal = signal
        self.__sample_rate = sr
        self.__target_hz = float(target_hz)
        self.__gain_db = float(gain_db)
        self.__q = float(q_factor)
