"""For a video with no captions: download its audio and transcribe it with Whisper, in its own language.
Writes out/transcripts/<CODE>.<lang>.txt; translate it into out/transcripts/<CODE>.txt before use.
From robotics-library/ (once: python3 -m venv out/venv &&
  out/venv/bin/pip install yt-dlp==2026.12.06 faster-whisper==1.2.1 av==15.1.0; av 19 breaks faster-whisper 1.2.1):
  out/venv/bin/python research/transcribe.py <CODE> [--lang zh] [--model medium]
"""
import argparse
import csv
import subprocess
import time
from pathlib import Path

from faster_whisper import WhisperModel

p = argparse.ArgumentParser()
p.add_argument("code"); p.add_argument("--lang", default="zh"); p.add_argument("--model", default="medium")
a = p.parse_args()
v = next(r for r in csv.DictReader(open("research/videos.tsv"), delimiter="\t") if r["code"] == a.code)
audio = Path(f"out/audio/{a.code}.m4a")
audio.parent.mkdir(parents=True, exist_ok=True)
if not audio.exists():
    subprocess.run(["out/venv/bin/yt-dlp", "-q", "--no-warnings", "-f", "bestaudio[ext=m4a]", "-o", str(audio),
                    f"https://www.youtube.com/watch?v={v['id']}"], check=True)
start = time.time()
segments, info = WhisperModel(a.model, device="cpu", compute_type="int8").transcribe(str(audio), language=a.lang)
lines = [f"[{int(s.start // 60)}:{int(s.start % 60):02d}] {s.text.strip()}" for s in segments]
out = Path(f"out/transcripts/{a.code}.{a.lang}.txt")
out.write_text(f"# {a.code} | {v['maker']} | {v['title']} | https://youtu.be/{v['id']} | "
               f"Whisper {a.model} transcript in {a.lang}, untranslated\n" + "\n".join(lines))
print(f"{a.code}: {len(lines)} segments, {info.duration:.0f} s of audio in {time.time() - start:.0f} s -> {out}")
