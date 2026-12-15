"""A small synthesizer for Driftlight's original music and sound effects.

Everything is generated from math (no samples, no third-party audio):
instruments are built from sine waves and filtered noise, and a simple
Schroeder reverb adds space. Used by compose_music.py and make_sfx.py.
"""
import subprocess
import wave
from pathlib import Path

import numpy as np

SR = 32000  # sample rate (Hz): plenty for this style, and small files for the web build
RNG = np.random.default_rng(1)


def midi_to_hz(note: float) -> float:
    return 440.0 * 2.0 ** ((note - 69) / 12.0)


def time_axis(seconds: float) -> np.ndarray:
    return np.arange(int(seconds * SR)) / SR


def adsr(n: int, attack: float, decay: float, sustain: float, release: float, hold: float) -> np.ndarray:
    """Envelope of n samples: attack, decay to sustain, hold until `hold` seconds, then release."""
    t = np.arange(n) / SR
    env = np.full(n, sustain, dtype=np.float64)
    if attack > 0:
        env = np.where(t < attack, t / attack, env)
    in_decay = (t >= attack) & (t < attack + decay)
    if decay > 0:
        env = np.where(in_decay, 1.0 - (1.0 - sustain) * (t - attack) / decay, env)
    after = t >= hold
    env = np.where(after, env * np.exp(-(t - hold) / max(release, 1e-3) * 4.0), env)
    return env


def fft_filter(x: np.ndarray, low: float = 0.0, high: float = SR / 2, soft: float = 1.5) -> np.ndarray:
    """Band-pass by shaping the spectrum (circular, so loops stay seamless)."""
    spectrum = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / SR)
    gain = np.ones_like(freqs)
    if low > 0:
        gain *= 1.0 / (1.0 + (low / np.maximum(freqs, 1.0)) ** (2 * soft))
    if high < SR / 2:
        gain *= 1.0 / (1.0 + (freqs / high) ** (2 * soft))
    return np.fft.irfft(spectrum * gain, n=len(x))


# --- Instruments: each returns a mono note (numpy array) --------------------------------

def pad(note: float, dur: float, bright: float = 6.0, detune: float = 0.12) -> np.ndarray:
    """Soft, slowly swelling chord voice: detuned saw-like stacks with rolled-off highs."""
    length = dur + 1.6
    t = time_axis(length)
    f = midi_to_hz(note)
    out = np.zeros_like(t)
    for cents in (-detune, 0.0, detune):
        fc = f * 2 ** (cents / 12)
        phase = RNG.uniform(0, 2 * np.pi)
        for k in range(1, 14):
            if fc * k > SR / 2.2:
                break
            out += np.sin(2 * np.pi * fc * k * t + phase * k) * (1.0 / k) * np.exp(-k / bright)
    out *= adsr(len(t), 0.7, 0.3, 0.85, 1.4, dur)
    return out * 0.12


def pluck(note: float, dur: float = 1.5, tone: float = 1.0) -> np.ndarray:
    """Plucked string (kite string, harp): bright attack, upper harmonics fade first."""
    length = max(dur, 0.4) + 1.2
    t = time_axis(length)
    f = midi_to_hz(note)
    out = np.zeros_like(t)
    for k in range(1, 12):
        if f * k > SR / 2.2:
            break
        decay = (1.2 + k * 0.9) / tone
        out += np.sin(2 * np.pi * f * k * (1 + 0.0004 * k * k) * t) * (1.0 / k ** 1.3) * np.exp(-t * decay)
    out *= np.minimum(t / 0.004, 1.0)
    out *= np.where(t > dur + 0.3, np.exp(-(t - dur - 0.3) * 6), 1.0)
    return out * 0.35


def bell(note: float, dur: float = 2.0, ratio: float = 3.5, index: float = 2.5) -> np.ndarray:
    """Glassy bell from frequency modulation."""
    length = dur + 2.0
    t = time_axis(length)
    fc = midi_to_hz(note)
    mod_env = index * np.exp(-t * 3.0)
    out = np.sin(2 * np.pi * fc * t + mod_env * np.sin(2 * np.pi * fc * ratio * t))
    out *= np.exp(-t * 1.6) * np.minimum(t / 0.002, 1.0)
    return out * 0.22


def marimba(note: float, dur: float = 0.6) -> np.ndarray:
    """Wooden mallet bar: a round fundamental, a quick high partial for the knock, short ring."""
    length = max(dur, 0.3) + 0.8
    t = time_axis(length)
    f = midi_to_hz(note)
    out = np.sin(2 * np.pi * f * t) * np.exp(-t * 5.0)
    out += 0.35 * np.sin(2 * np.pi * f * 3.99 * t) * np.exp(-t * 22.0)
    out += 0.15 * np.sin(2 * np.pi * f * 9.2 * t) * np.exp(-t * 60.0)
    out *= np.minimum(t / 0.002, 1.0)
    return out * 0.32


def steel_pan(note: float, dur: float = 0.8) -> np.ndarray:
    """Steel drum: a bright, slightly detuned ring with an octave and a twelfth that bloom and fade."""
    length = max(dur, 0.4) + 1.0
    t = time_axis(length)
    f = midi_to_hz(note)
    out = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.6)
    out += 0.55 * np.sin(2 * np.pi * f * 2.003 * t) * np.exp(-t * 3.4) * np.minimum(t / 0.02, 1.0)
    out += 0.25 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 5.0)
    out += 0.12 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 14.0)
    out *= np.minimum(t / 0.003, 1.0)
    return out * 0.26


def flute(note: float, dur: float, breath: float = 0.08, vibrato: float = 0.25) -> np.ndarray:
    """Airy whistle/flute lead with delayed vibrato and a little breath noise."""
    length = dur + 0.5
    t = time_axis(length)
    f = midi_to_hz(note)
    vib_depth = vibrato * np.clip((t - 0.25) / 0.5, 0, 1)
    phase = 2 * np.pi * f * t + (vib_depth / 5.2) * np.sin(2 * np.pi * 5.2 * t) * 2 * np.pi * f / 100
    tone = np.sin(phase) + 0.18 * np.sin(2 * phase) + 0.06 * np.sin(3 * phase)
    noise = fft_filter(RNG.standard_normal(len(t)), f * 0.8, f * 3.0) * breath
    out = (tone + noise) * adsr(len(t), 0.07, 0.15, 0.85, 0.25, dur)
    return out * 0.22


def lead(note: float, dur: float) -> np.ndarray:
    """Bright brass-like lead for the boss theme."""
    length = dur + 0.4
    t = time_axis(length)
    f = midi_to_hz(note)
    out = np.zeros_like(t)
    for k in range(1, 16):
        if f * k > SR / 2.2:
            break
        out += np.sin(2 * np.pi * f * k * t) / k * np.exp(-k / 5.0)
    brightness = 0.6 + 0.4 * np.exp(-t * 6)
    out *= brightness * adsr(len(t), 0.03, 0.2, 0.7, 0.2, dur)
    return out * 0.16


def bass(note: float, dur: float) -> np.ndarray:
    """Round low bass."""
    length = dur + 0.3
    t = time_axis(length)
    f = midi_to_hz(note)
    out = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t) + 0.08 * np.sin(6 * np.pi * f * t)
    out *= adsr(len(t), 0.01, 0.25, 0.7, 0.15, dur)
    return out * 0.32


def oud(note: float, dur: float = 0.8) -> np.ndarray:
    """A short-necked lute: a woody, nasal pluck that slides up into the note and fades fast."""
    length = max(dur, 0.3) + 0.8
    t = time_axis(length)
    f = midi_to_hz(note) * (1 - 0.03 * np.exp(-t * 40))  # small slide into the pitch
    phase = 2 * np.pi * np.cumsum(f) / SR
    out = np.zeros_like(t)
    for k, amp in ((1, 1.0), (2, 0.7), (3, 0.55), (4, 0.3), (5, 0.25), (6, 0.12), (7, 0.08)):
        out += np.sin(phase * k) * amp * np.exp(-t * (2.5 + k * 1.4))
    out *= np.minimum(t / 0.003, 1.0)
    out *= np.where(t > dur + 0.2, np.exp(-(t - dur - 0.2) * 8), 1.0)
    return out * 0.3


def frame_drum(strength: float = 1.0, slap: bool = False) -> np.ndarray:
    """A hand drum with a skin: a soft low 'doum', or a bright 'tek' slap on the rim."""
    t = time_axis(0.5)
    if slap:
        noise = fft_filter(RNG.standard_normal(len(t)), 1800, 7000) * np.exp(-t * 40)
        ring = np.sin(2 * np.pi * 420 * t) * np.exp(-t * 30)
        return (noise * 0.3 + ring * 0.2) * strength
    freq = 70 + 40 * np.exp(-t * 25)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) * np.exp(-t * 7) * 0.55 * strength


def jingle(strength: float = 1.0) -> np.ndarray:
    """A shake of little sleigh bells: a cluster of bright, slightly out-of-tune metallic pings."""
    t = time_axis(0.6)
    out = np.zeros_like(t)
    for k, f in enumerate((2950, 3420, 3780, 4310, 5120)):
        start = int(SR * 0.006 * k)
        tone = np.sin(2 * np.pi * f * t[: len(t) - start]) * np.exp(-t[: len(t) - start] * (9 + k))
        out[start:] += tone * (0.3 - k * 0.03)
    out += fft_filter(RNG.standard_normal(len(t)), 6000, 12000) * np.exp(-t * 40) * 0.08
    return out * 0.35 * strength


def kick(strength: float = 1.0) -> np.ndarray:
    t = time_axis(0.45)
    freq = 45 + 85 * np.exp(-t * 30)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) * np.exp(-t * 9) * 0.6 * strength


def snare(strength: float = 1.0) -> np.ndarray:
    t = time_axis(0.3)
    noise = fft_filter(RNG.standard_normal(len(t)), 1200, 9000) * np.exp(-t * 18)
    tone = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 25)
    return (noise * 0.35 + tone * 0.3) * strength


def shaker(strength: float = 1.0) -> np.ndarray:
    t = time_axis(0.09)
    noise = fft_filter(RNG.standard_normal(len(t)), 5000, 12000)
    return noise * np.exp(-t * 55) * 0.12 * strength


def wind_bed(seconds: float, low: float = 250, high: float = 900, cycles: tuple = (3, 7)) -> np.ndarray:
    """A looping bed of wind. LFO cycles fit the loop exactly so it repeats seamlessly."""
    n = int(seconds * SR)
    t = np.arange(n) / SR
    noise = fft_filter(RNG.standard_normal(n), low, high)
    noise /= np.max(np.abs(noise)) + 1e-9
    lfo = 0.55 + 0.3 * np.sin(2 * np.pi * cycles[0] * t / seconds) + 0.15 * np.sin(2 * np.pi * cycles[1] * t / seconds + 1.3)
    return noise * lfo * 0.18


# --- Effects and mixing ---------------------------------------------------------------

def _comb(x: np.ndarray, delay: int, gain: float) -> np.ndarray:
    y = np.zeros_like(x)
    for start in range(0, len(x), delay):
        end = min(start + delay, len(x))
        y[start:end] = x[start:end]
        if start >= delay:
            y[start:end] += gain * y[start - delay:end - delay]
    return y


def _allpass(x: np.ndarray, delay: int, gain: float) -> np.ndarray:
    y = np.zeros_like(x)
    for start in range(0, len(x), delay):
        end = min(start + delay, len(x))
        y[start:end] = -gain * x[start:end]
        if start >= delay:
            y[start:end] += x[start - delay:end - delay] + gain * y[start - delay:end - delay]
    return y


def reverb(x: np.ndarray, size: float = 1.0, damp: float = 5000) -> np.ndarray:
    """Stereo Schroeder reverb. Returns (n, 2)."""
    x = fft_filter(x, 120, damp)
    sides = []
    for offsets in ((1557, 1617, 1491, 1422), (1601, 1559, 1453, 1388)):
        wet = sum(_comb(x, int(d * size * SR / 44100), 0.80) for d in offsets) / 4
        wet = _allpass(wet, int(225 * SR / 44100), 0.5)
        wet = _allpass(wet, int(556 * SR / 44100), 0.5)
        sides.append(wet)
    return np.stack(sides, axis=1)


class Mix:
    """A stereo buffer that notes are added into, with a dry bus and a reverb send."""

    def __init__(self, seconds: float, tail: float = 5.0):
        self.loop_n = int(seconds * SR)
        n = self.loop_n + int(tail * SR)
        self.dry = np.zeros((n, 2))
        self.send = np.zeros(n)

    def add(self, sound: np.ndarray, at_seconds: float, pan: float = 0.0, gain: float = 1.0, wet: float = 0.3) -> None:
        start = int(at_seconds * SR)
        if start >= len(self.send):
            return
        end = min(start + len(sound), len(self.send))
        part = sound[: end - start] * gain
        angle = (pan + 1) * np.pi / 4
        self.dry[start:end, 0] += part * np.cos(angle) * (1 - wet * 0.5)
        self.dry[start:end, 1] += part * np.sin(angle) * (1 - wet * 0.5)
        self.send[start:end] += part * wet

    def render(self, reverb_size: float = 1.0, loop: bool = True, reverb_gain: float = 0.6) -> np.ndarray:
        out = self.dry + reverb(self.send, reverb_size) * reverb_gain
        if loop:
            looped = out[: self.loop_n].copy()
            tail = out[self.loop_n:]
            looped[: len(tail)] += tail
            out = looped
        return out


def master(x: np.ndarray, target_rms_db: float = -20.0, peak: float = 0.89) -> np.ndarray:
    rms = np.sqrt(np.mean(x ** 2)) + 1e-9
    x = x * (10 ** (target_rms_db / 20) / rms)
    x = np.tanh(x * 1.2) / 1.2  # gentle soft clip
    top = np.max(np.abs(x))
    if top > peak:
        x *= peak / top
    return x


def write_ogg(x: np.ndarray, path: Path, quality: int = 5) -> None:
    """Writes 16-bit PCM to a temp WAV, then encodes OGG Vorbis with ffmpeg."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if x.ndim == 1:
        x = x[:, None]
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    wav_path = path.with_suffix(".tmp.wav")
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav_path), "-c:a", "libvorbis", "-q:a", str(quality), str(path)], check=True)
    wav_path.unlink()
