"""Dataclasses used in program."""

from dataclasses import dataclass
from typing import Optional

from PyQt6.QtWidgets import QComboBox, QLineEdit, QPushButton


@dataclass
class BandpassWidgets:
    """Widgets for the band pass filter."""

    max_hz: Optional[QLineEdit] = None
    min_hz: Optional[QLineEdit] | None = None
    slope: Optional[QComboBox] | None = None
    filter_type: Optional[QComboBox] | None = None
    apply: Optional[QPushButton] | None = None
