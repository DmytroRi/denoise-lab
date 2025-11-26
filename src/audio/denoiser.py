"""Implementation of the Spectral Gate Denoiser."""

import numpy as np


class Denoiser:
    """Spectral Gate Denoiser functionality."""

    def __init__(
        self,
        signal: np.ndarray,
        sr: int,
        strength: str,
    ) -> None:
        """Initialize the denoiser."""
        self.__signal = signal
        self.__sample_rate = sr
        self.__strength = float(strength)
