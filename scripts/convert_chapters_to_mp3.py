#!/usr/bin/env python3
"""Transcode chapter WAVs to 64 kbps mono MP3 in book order.

Reads the real book chapter number from audiblez filenames such as
book_chapter_3_af_heart_xhtml_chapter8.xhtml.wav, so narrator-only
runs do not shift labels. Never renames WAV to .mp3; uses ffmpeg.
"""
import glob
import os
import re
import subprocess
import sys

def convert(folder, who, outdir):
    made = []
    for path in sorted(glob.glob(os.path.join(folder, "*.wav"))):
        m = re.search(r"xhtml_chapter(\d+)\.xhtml", os.path.basename(path))
        if not m:
            print("SKIP (no book chapter in name):", path)
            continue
        book = int(m.group(1))
        out = os.path.join(outdir, f"{book:02d}_chapter-{book:02d}_{who}.mp3")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", path,
             "-codec:a", "libmp3lame", "-b:a", "64k", "-ac", "1", out],
            check=True,
        )
        print(out, os.path.getsize(out) // 1024, "KB")
        made.append(out)
    return made

if __name__ == "__main__":
    # Usage: convert_chapters_to_mp3.py meg:./meg birdie:./birdie ./mp3_out
    *specs, outdir = sys.argv[1:]
    os.makedirs(outdir, exist_ok=True)
    total = []
    for spec in specs:
        who, folder = spec.split(":", 1)
        total += convert(folder, who, outdir)
    print(f"\n{len(total)} MP3 files in {outdir}")
