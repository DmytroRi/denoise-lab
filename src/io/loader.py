"""Utilities for loading local audio files."""

from pathlib import Path
from typing import Tuple

import librosa
import numpy as np


class AudioFileLoader:
    """Class for loading audio files via librosa."""

    def __init__(self) -> None:
        """Create an instance of the class."""
        self.__name: str = None  # name of audio file
        self.__signal = None  # loaded signal
        self.__sr = None  # sample rate of the loaded signal

    def load(self, path: Path) -> bool:
        """Load the given audio file."""
        self.__name = path.name
        self.__signal, self.__sr = librosa.load(path)
        if self.__signal is None:
            return False
        self.__calculate_signal_props()
        return True

    def get_signal_props(
        self,
    ) -> Tuple[str | None, float | None, int | None, float | None]:
        """Get signal's properties."""
        if (
            not self.__signal_len
            or not self.__samples_num
            or not self.__sample_duration
        ):
            return None, None, None
        return (
            self.__name,
            self.__signal_len,
            self.__samples_num,
            self.__sample_duration,
        )

    def get_loaded_signal(
        self,
    ) -> Tuple[np.ndarray | None, int | None]:
        """Get loaded signal and sample rate."""
        return self.__signal, self.__sr

    def __calculate_signal_props(self) -> None:
        """Calculate information about the loaded signal."""
        self.__signal_len = (1 / self.__sr) * len(self.__signal)
        self.__samples_num = len(self.__signal)
        self.__sample_duration = 1 / self.__sr
        return
