"""Dataclasses used in program."""

from dataclasses import dataclass
from typing import Optional

from PyQt6.QtWidgets import QCheckBox, QComboBox, QLineEdit, QPushButton


@dataclass
class BandpassWidgets:
    """Widgets for the band pass filter."""

    max_hz: Optional[QLineEdit] = None
    min_hz: Optional[QLineEdit] | None = None
    slope: Optional[QComboBox] | None = None
    filter_type: Optional[QComboBox] | None = None
    apply: Optional[QPushButton] | None = None


@dataclass
class NotchWidgets:
    """Widgets for the notch filter."""

    target_hz: Optional[QLineEdit] = None
    bandwidth: Optional[QLineEdit] = None
    zero_phase: Optional[QCheckBox] = None
    apply: Optional[QPushButton] | None = None


@dataclass
class PQEWidgets:
    """Widgets for the ParametricEQ."""

    target_hz: Optional[QLineEdit] = None
    gain: Optional[QLineEdit] = None
    quality: Optional[QLineEdit] = None
    apply: Optional[QPushButton] | None = None


@dataclass
class DenoiserWidgets:
    """Widgets for the Denoiser."""

    strength: Optional[QLineEdit] = None
    apply: Optional[QPushButton] | None = None
