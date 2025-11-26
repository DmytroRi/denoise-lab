"""Implementation of the Spectral Gate Denoiser."""

import librosa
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
        self.__strength = float(strength)
        self.__n_fft = 2048
        self.__hop_length = 512

    def apply(self) -> np.ndarray:
        """Apply the denoiser and return the filtered signal."""
        # STFT
        S = librosa.stft(
            self.__signal,
            n_fft=self.__n_fft,
            hop_length=self.__hop_length,
            window="hann",
        )
        mag, phase = np.abs(S), np.angle(S)

        # --- Noise estimation ---
        # Take a low percentile over time as an estimate of the noise floor
        # for each frequency bin.
        # 25% works reasonably well for many signals.
        noise_floor = np.percentile(mag, q=25, axis=1, keepdims=True)

        # --- Build mask ---
        eps = 1e-10

        # The bigger the strength, the more we subtract the noise floor
        # before computing a ratio.
        # strength=0 -> mask = 1 (no change)
        # strength=1 -> mask = max(0, (mag - noise_floor) / mag)
        effective_noise = self.__strength * noise_floor
        reduced_mag = np.maximum(mag - effective_noise, 0.0)
        mask = reduced_mag / (mag + eps)  # in [0,1]

        # Optional: slightly smooth the mask to avoid artifacts (very light)
        # Here just a power curve: more strength -> more aggressive
        mask_power = 1.0 + self.__strength  # between 1 and 2
        mask = mask**mask_power

        # Apply mask
        mag_denoised = mag * mask

        # Reconstruct STFT
        S_denoised = mag_denoised * np.exp(1j * phase)
        y_denoised = librosa.istft(
            S_denoised,
            hop_length=self.__hop_length,
            window="hann",
        )

        # Match length to original
        if len(y_denoised) != len(self.__signal):
            min_len = min(len(self.__signal), len(y_denoised))
            return y_denoised[:min_len]
        return y_denoised
