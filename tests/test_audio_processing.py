"""Unittests for filters."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.denoise_lab.audio.bandpass import Bandpass
from src.denoise_lab.audio.denoiser import Denoiser
from src.denoise_lab.audio.notch import Notch
from src.denoise_lab.audio.pqe import ParametricEQ
from src.denoise_lab.io.loader import AudioFileLoader


def generate_sine(
    frequency: float, sample_rate: int, duration: float = 1.0
) -> np.ndarray:
    t = np.arange(0, duration, 1 / sample_rate)
    return np.sin(2 * math.pi * frequency * t)


def test_bandpass_filters_frequency_range() -> None:
    sample_rate = 48000
    signal = generate_sine(1000, sample_rate)
    bp = Bandpass(
        signal,
        sample_rate,
        max_hz="5000",
        min_hz="500",
        slope="12 dB",
        kind="butterworth",
    )

    filtered = bp.apply()

    assert filtered.shape == signal.shape
    assert np.all(np.isfinite(filtered))


def test_bandpass_invalid_ranges() -> None:
    sample_rate = 44100
    signal = generate_sine(1000, sample_rate)

    with pytest.raises(ValueError):
        Bandpass(
            signal,
            sample_rate,
            max_hz="1000",
            min_hz="2000",
            slope="12 dB",
            kind="butterworth",
        ).apply()

    with pytest.raises(ValueError):
        Bandpass(
            signal,
            sample_rate,
            max_hz="100000",
            min_hz="10",
            slope="12 dB",
            kind="unknown",
        ).apply()


def test_notch_invalid_parameters() -> None:
    signal = np.ones(1000)
    sample_rate = 1000

    with pytest.raises(ValueError):
        Notch(signal, sample_rate, target_hz="0", q_factor="1").apply()

    with pytest.raises(ValueError):
        Notch(signal, sample_rate, target_hz="800", q_factor="1").apply()

    with pytest.raises(ValueError):
        Notch(signal, sample_rate, target_hz="10", q_factor="0").apply()


def test_parametric_eq_behaviour() -> None:
    sample_rate = 44100
    freq = 1000
    signal = generate_sine(freq, sample_rate)

    eq = ParametricEQ(
        signal, sample_rate, target_hz=str(freq), gain_db="3", q_factor="2"
    )
    filtered = eq.apply()

    assert filtered.shape == signal.shape
    assert np.all(np.isfinite(filtered))


def test_denoiser_strength_zero_is_noop_like() -> None:
    sample_rate = 22050
    signal = generate_sine(440, sample_rate)

    denoiser = Denoiser(signal, strength="0.0")
    restored = denoiser.apply()

    min_len = min(restored.shape[0], signal.shape[0])
    assert min_len > 0
    np.testing.assert_allclose(
        restored[:min_len], signal[:min_len], rtol=1e-5, atol=1e-6
    )


def test_audio_file_loader_roundtrip(tmp_path: Path) -> None:
    sample_rate = 22050
    signal = generate_sine(440, sample_rate).astype(np.float32)
    file_path = tmp_path / "test.wav"

    # Save manually via soundfile to avoid depending on loader.save implementation
    sf.write(file_path, signal, sample_rate)

    loader = AudioFileLoader()
    assert loader.load(file_path)

    loaded_signal, sr = loader.get_loaded_signal()
    assert sr == sample_rate
    assert loaded_signal is not None
    assert loaded_signal.shape == signal.shape

    name, signal_len, samples_num, sample_duration = loader.get_signal_props()
    assert name == file_path.name
    assert pytest.approx(signal_len, rel=1e-6) == signal.shape[0] / sample_rate
    assert samples_num == signal.shape[0]
    assert pytest.approx(sample_duration, rel=1e-6) == 1 / sample_rate
