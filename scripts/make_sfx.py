"""Synthesize a lightweight set of cartoon and UI SFX WAV files."""
import argparse
import os
import wave
import numpy as np

SR = 44100


def save_wav(out_dir: str, name: str, sig: np.ndarray):
    sig = np.clip(sig, -1.0, 1.0)
    data = (sig * 32767.0).astype(np.int16)
    with wave.open(os.path.join(out_dir, name), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(data.tobytes())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default="sfx", help="Output folder for WAV files")
    args = parser.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)

    # Pop
    t = np.linspace(0, 0.14, int(SR * 0.14), False)
    freq = np.linspace(260, 780, len(t))
    save_wav(args.out_dir, "pop.wav", np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 28) * np.minimum(t * 120, 1.0) * 0.85)

    # Whoosh
    t = np.linspace(0, 0.35, int(SR * 0.35), False)
    rng = np.random.default_rng(42)
    smooth = np.convolve(rng.normal(0, 1, len(t)), np.ones(12) / 12, mode="same")
    mod = np.sin(2 * np.pi * np.cumsum(np.linspace(180, 900, len(t))) / SR) * 0.18
    save_wav(args.out_dir, "whoosh.wav", (smooth * 0.9 + mod) * (np.hanning(len(t)) ** 1.5) * 0.7)

    # Boing
    t = np.linspace(0, 0.45, int(SR * 0.45), False)
    base_f = 180 + 180 * np.exp(-t * 6) + 55 * np.sin(2 * np.pi * 16 * t) * np.exp(-t * 3.5)
    save_wav(args.out_dir, "boing.wav", np.sin(2 * np.pi * np.cumsum(base_f) / SR) * np.exp(-t * 5.5) * np.minimum(t * 80, 1.0) * 0.8)

    # Ding
    t = np.linspace(0, 0.40, int(SR * 0.40), False)
    sig = (np.sin(2 * np.pi * 1046.5 * t) * 0.5 + np.sin(2 * np.pi * 1567.98 * t) * 0.35 + np.sin(2 * np.pi * 2093.0 * t) * 0.2) * np.exp(-t * 9)
    save_wav(args.out_dir, "ding.wav", sig * 0.75)

    # Zap
    t = np.linspace(0, 0.25, int(SR * 0.25), False)
    f = 1600 * np.exp(-t * 12) + 120
    env = np.exp(-t * 8) * np.minimum(t * 150, 1.0)
    save_wav(args.out_dir, "zap.wav", np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.22 * env + np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.55 * env)

    # Thud
    t = np.linspace(0, 0.22, int(SR * 0.22), False)
    f = 170 * np.exp(-t * 16) + 55
    save_wav(args.out_dir, "thud.wav", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 15) * np.minimum(t * 200, 1.0) * 0.85)

    # Chime arpeggio
    dur = 0.75
    t = np.linspace(0, dur, int(SR * dur), False)
    sig = np.zeros_like(t)
    for i, nf in enumerate([523.25, 659.25, 783.99, 1046.5, 1318.5]):
        st = int(i * 0.065 * SR)
        lt = np.linspace(0, dur - i * 0.065, len(t) - st, False)
        sig[st:] += (np.sin(2 * np.pi * nf * lt) * 0.55 + np.sin(2 * np.pi * nf * 2 * lt) * 0.18) * np.exp(-lt * 6.5) * 0.4
    save_wav(args.out_dir, "chime.wav", sig)

    # Slide up
    t = np.linspace(0, 0.30, int(SR * 0.30), False)
    f = 260 + 620 * (t / 0.30) ** 1.4
    save_wav(args.out_dir, "slide_up.wav", np.sin(2 * np.pi * np.cumsum(f) / SR) * (np.hanning(len(t)) ** 0.7) * 0.65)
    print(f"Saved 8 SFX files to {args.out_dir}")


if __name__ == "__main__":
    main()
