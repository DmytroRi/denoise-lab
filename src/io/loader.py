"""Utilities for loading local audio files."""

from pathlib import Path

import librosa


class AudioFileLoader:
    """Class for loading audio files via librosa."""

    def __init__(self, path: Path) -> None:
        """Create an instance of the class."""
        self.__path: str = str(path)

    def load(self) -> bool:
        """Load the given audio file."""

        librosa.load()
        return False
