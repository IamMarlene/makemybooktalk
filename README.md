# makemybooktalk

Turn an EPUB you own into a listenable audiobook with a natural voice, for personal use, without paying for a text-to-speech API.

I built this because my Macs are old and slow, a full book is 150,000-260,000 words, and commercial TTS would have cost roughly $50-$100 per book. Google Colab's free **T4 GPU** did the synthesis in about 15-45 minutes per book instead of many hours on an old Intel Mac.

## What worked

- **EPUB is the right input.** It carries clean chapter text. PDF loses chapter structure, and locked Kindle formats are a dead end. Use a DRM-free EPUB of a book you own.
- **Google Colab + T4 GPU.** Runtime -> Change runtime type -> T4 GPU. Your computer is just a browser; Colab does the heavy work.
- **Kokoro voices via audiblez.** `af_heart` (warm, female) was my default. Speed `-s 0.75` sounded like an audiobook pace, not a sped-up robot.
- **Two voices for two narrators.** When a book alternates first-person narrators by chapter, split the EPUB into one file per narrator and run each with a different voice. Example: Meg in `af_bella`, Birdie in `af_heart`. The tool does not detect who is speaking; the split file plus the `-v` voice flag assign the voice.
- **MP3 instead of WAV.** Chapter WAVs are huge (one book was 5.4 GB, and a single `.m4b` came out at 12 GB uncompressed). Transcoding to **64 kbps mono MP3** with ffmpeg brought a full book under 1 GB, about 6-7 MB per chapter, and it plays everywhere. That space saving is what makes phone listening practical.

## The traps (learned the hard way)

1. **Colab Python is 3.13, audiblez needs Python < 3.13.** Plain `pip install audiblez` fails with "No matching distribution". Fix: create a Python 3.12 venv with `uv` and call `/content/venv312/bin/audiblez` by full path.
2. **spaCy models must go into that same venv.** Installing them into system Python gives `Can't find model 'en_core_web_sm'`. Also, `spacy-curated-transformers` crashed with a `torch.jit` error; removing it and installing the model wheels directly into the venv worked.
3. **`--pick` takes no chapter number.** `--pick 1` errors. Interactive picking is fiddly in Colab; a pre-split EPUB and a whole run is safer.
4. **Audiblez splits by EPUB file, not by book chapter.** If your EPUB uses arbitrary chunks like `index_split_000.html`, your "chapters" will start and end mid-chapter, and references/index may be read aloud. Inspect the EPUB spine first; re-split by real chapter headings if needed.
5. **Front/back matter can be silently skipped.** A prologue named `prologue.xhtml` produced no audio. Check prologue, preface, introduction and author's note by name, and make skipped sections separately.
6. **Internal numbering is not book numbering.** A narrator-only EPUB renumbers from 1. Translate through a chapter map and name final files with a zero-padded book position first: `00_prologue_birdie.mp3`, `01_chapter-01_meg.mp3`, `04_chapter-04_birdie.mp3`. Otherwise players sort `chapter_1, chapter_10, chapter_11, chapter_2` and the story jumps.
7. **Never rename WAV to .mp3.** It will not play. Transcode with ffmpeg and verify with `file` / `ffprobe`: true MP3, plausible size, real duration, and play the first file.
8. **Save to Drive before closing Colab.** Colab disk is wiped when the session ends. Copy finished MP3s to Google Drive and verify the count there.

## Quick start

1. Open `notebooks/epub_to_audiobook_colab.ipynb` in Google Colab.
2. Runtime -> Change runtime type -> **T4 GPU**.
3. Upload your EPUB to `/content` as `book.epub`.
4. Run the install cell. It should end with spaCy models loading OK.
5. Run the synthesis cell. Keep the tab open.
6. Run the MP3 conversion cell, verify file type and count, then save to Drive.

For two narrators, use the two-voice cells in the notebook: one split EPUB and one voice per narrator, then one combined MP3 folder in book order.

## Inspect before you synthesize

```bash
python3 scripts/inspect_epub.py your-book.epub
```

This prints the spine order, section files and word counts, so you can see whether sections are real chapters or arbitrary chunks before spending GPU time.

## Personal use only

Only convert books you own, for your own listening. Do not publish the EPUBs or the generated audio. This repo contains code, notebooks and notes only - no book text and no audiobooks.

## Tools

- [audiblez](https://github.com/santinic/audiblez) - EPUB to audiobook with Kokoro
- [Kokoro](https://github.com/hexgrad/kokoro) - local text-to-speech voices
- Google Colab free T4 GPU
- ffmpeg for MP3 transcoding
