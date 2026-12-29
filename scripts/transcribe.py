"""Transcribe a 16kHz mono WAV file with faster-whisper and export JSON/SRT/VTT."""
import argparse
import json
import os
import wave
import numpy as np
from faster_whisper import WhisperModel


def fmt_ts(t: float, sep: str = ",") -> str:
    h, m, s = int(t // 3600), int((t % 3600) // 60), int(t % 60)
    ms = int(round((t - int(t)) * 1000))
    if ms == 1000:
        s += 1
        ms = 0
    return f"{h:02d}:{m:02d}:{s:02d}{sep}{ms:03d}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("audio_16k_wav", help="Path to 16kHz mono PCM WAV file")
    parser.add_argument("--out-dir", default=".", help="Output directory")
    parser.add_argument("--model", default="small", help="Whisper model size")
    parser.add_argument("--lang", default="es", help="Language code")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    with wave.open(args.audio_16k_wav, "rb") as wf:
        raw = wf.readframes(wf.getnframes())
        audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(audio, language=args.lang, word_timestamps=True, vad_filter=True)

    segs_out, words_out = [], []
    srt_lines, vtt_lines = [], ["WEBVTT\n"]

    for idx, seg in enumerate(segments, start=1):
        sw = []
        if seg.words:
            for w in seg.words:
                wd = {"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)}
                sw.append(wd)
                words_out.append(wd)
        segs_out.append({
            "id": seg.id,
            "start": round(seg.start, 3),
            "end": round(seg.end, 3),
            "text": seg.text.strip(),
            "words": sw,
        })
        srt_lines.append(f"{idx}\n{fmt_ts(seg.start, ',')} --> {fmt_ts(seg.end, ',')}\n{seg.text.strip()}\n")
        vtt_lines.append(f"{fmt_ts(seg.start, '.')} --> {fmt_ts(seg.end, '.')}\n{seg.text.strip()}\n")

    with open(os.path.join(args.out_dir, "transcript.json"), "w", encoding="utf-8") as f:
        json.dump({"language": info.language, "duration": info.duration, "segments": segs_out, "words": words_out}, f, ensure_ascii=False, indent=2)
    with open(os.path.join(args.out_dir, "subtitles.srt"), "w", encoding="utf-8") as f:
        f.write("\n".join(srt_lines))
    with open(os.path.join(args.out_dir, "subtitles.vtt"), "w", encoding="utf-8") as f:
        f.write("\n".join(vtt_lines))

    print(f"Done: {len(segs_out)} segments, {len(words_out)} words -> {args.out_dir}")


if __name__ == "__main__":
    main()
