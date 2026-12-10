"""Gerador procedural de ruído ambiente (marrom e rosa) em Python puro para foco contínuo."""

from __future__ import annotations

import io
import random
import struct
import tempfile
import wave
from pathlib import Path


def generate_noise_samples(
    kind: str = "brown",
    duration_sec: float = 10.0,
    sample_rate: int = 22050,
    amplitude: float = 0.22,
    seed: int = 42,
) -> list[int]:
    """Gera amostras PCM 16-bit mono de ruído marrom ou rosa com crossfade suave para loop."""
    kind_norm = kind.strip().lower()
    if kind_norm not in {"brown", "pink"}:
        raise ValueError("Tipo de ruído deve ser 'brown' ou 'pink'.")

    n_samples = max(100, int(duration_sec * sample_rate))
    rng = random.Random(seed)
    raw: list[float] = [0.0] * n_samples

    if kind_norm == "brown":
        acc = 0.0
        for i in range(n_samples):
            white = rng.uniform(-1.0, 1.0)
            acc = (acc + 0.03 * white) / 1.03
            raw[i] = acc * 3.2
    else:
        # Filtro de Paul Kellet (aproximação eficiente de ruído rosa -3dB/oitava)
        b0 = b1 = b2 = b3 = b4 = b5 = b6 = 0.0
        for i in range(n_samples):
            white = rng.uniform(-1.0, 1.0)
            b0 = 0.99886 * b0 + white * 0.0555179
            b1 = 0.99332 * b1 + white * 0.0750759
            b2 = 0.96900 * b2 + white * 0.1538520
            b3 = 0.86650 * b3 + white * 0.3104856
            b4 = 0.55000 * b4 + white * 0.5329522
            b5 = -0.7616 * b5 - white * 0.0168980
            pink = b0 + b1 + b2 + b3 + b4 + b5 + b6 + white * 0.5362
            b6 = white * 0.115926
            raw[i] = pink * 0.14

    # Normaliza pico e aplica crossfade nas extremidades para loop sem estalos
    peak = max((abs(s) for s in raw), default=1.0) or 1.0
    scale = (amplitude * 32767.0) / peak
    fade_len = min(n_samples // 10, int(0.15 * sample_rate))

    pcm: list[int] = [0] * n_samples
    for i, val in enumerate(raw):
        sample = val * scale
        if i < fade_len:
            sample *= i / fade_len
        elif i >= n_samples - fade_len:
            sample *= (n_samples - 1 - i) / fade_len
        pcm[i] = max(-32767, min(32767, int(sample)))

    return pcm


def generate_noise_wav_bytes(
    kind: str = "brown",
    duration_sec: float = 10.0,
    sample_rate: int = 22050,
    amplitude: float = 0.22,
) -> bytes:
    """Serializa ruído marrom ou rosa em formato WAV (bytes) pronto para streaming HTTP ou arquivo."""
    pcm = generate_noise_samples(
        kind=kind,
        duration_sec=duration_sec,
        sample_rate=sample_rate,
        amplitude=amplitude,
    )
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(struct.pack(f"<{len(pcm)}h", *pcm))
    return buf.getvalue()


class LocalNoisePlayer:
    """Reprodutor local em loop usando winsound no Windows (usado pelo HUD Tkinter)."""

    def __init__(self) -> None:
        self._playing = False
        self._temp_file: Path | None = None

    @property
    def is_playing(self) -> bool:
        return self._playing

    def start(self, kind: str = "brown") -> bool:
        """Inicia reprodução assíncrona em loop. Retorna True se suportado."""
        try:
            import winsound
        except ImportError:
            return False

        self.stop()
        wav_bytes = generate_noise_wav_bytes(kind=kind, duration_sec=8.0)
        tmp = Path(tempfile.gettempdir()) / f"voltflow_{kind}.wav"
        tmp.write_bytes(wav_bytes)
        self._temp_file = tmp
        winsound.PlaySound(
            str(tmp),
            winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP,
        )
        self._playing = True
        return True

    def stop(self) -> None:
        """Interrompe reprodução local."""
        try:
            import winsound

            winsound.PlaySound(None, winsound.SND_PURGE)
        except ImportError:
            pass
        self._playing = False
