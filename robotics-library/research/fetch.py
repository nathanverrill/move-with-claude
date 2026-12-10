"""Fetch transcripts of research/videos.tsv into out/transcripts/ (not kept in git: copyright).
English captions if there are any; otherwise YouTube's own English translation of whatever captions exist;
otherwise the original captions, marked untranslated, to be translated before use. From robotics-library/:
  python3.14 -m venv out/venv && out/venv/bin/pip install -q -r research/requirements.txt
  out/venv/bin/python research/fetch.py
"""
import csv
from pathlib import Path

from youtube_transcript_api import YouTubeTranscriptApi

EN = ["en", "en-US", "en-GB"]
out = Path("out/transcripts")
out.mkdir(parents=True, exist_ok=True)
api = YouTubeTranscriptApi()


def fetch(video):
    """The transcript and how it was obtained."""
    found = api.list(video)
    try:
        t = found.find_transcript(EN)
        return t.fetch(), f"English ({'auto' if t.is_generated else 'manual'} captions)"
    except Exception:
        pass
    original = next(iter(found))
    try:
        return original.translate("en").fetch(), f"YouTube's machine translation from {original.language_code}"
    except Exception:
        return original.fetch(), f"UNTRANSLATED original {original.language_code}: translate before use"


for v in csv.DictReader(open("research/videos.tsv"), delimiter="\t"):
    path = out / f"{v['code']}.txt"
    if path.exists():
        continue
    try:
        t, how = fetch(v["id"])
        lines = [f"[{int(s.start // 60)}:{int(s.start % 60):02d}] {s.text}" for s in t]
        path.write_text(f"# {v['code']} | {v['maker']} | {v['title']} | https://youtu.be/{v['id']} | {how}\n"
                        + "\n".join(lines))
        print("ok  ", v["code"], len(lines), how)
    except Exception as e:
        print("FAIL", v["code"], type(e).__name__)
