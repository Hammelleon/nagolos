# Nagolos — stress marks first, guessing last

**Free, local, dictionary-first word-stress engine for Russian and Ukrainian text**, built for TTS voice-over: dubbing, audiobooks, video narration.

> Paid cloud re-voicing sells you correct pronunciation by the minute.
> Your own computer can do it for free — if the stress marks are right.
> Nagolos makes the marks right, shows them to you, and lets you fix any
> of them with **one click**. Your click is law: the engine obeys it even
> against the dictionary.

🇷🇺 [Русская версия](README.ru.md)

## Why

Russian and Ukrainian stress is free and mobile: nothing in the spelling
of `замок` tells you whether it is **зАмок** (castle) or **замОк** (lock).
TTS engines guess — and guess wrong on homographs, names and rare words
(`Н+ова`, not `Нов+а`). Neural accentors alone still miss a few percent —
enough to spoil every second sentence of a voice-over.

Nagolos's answer is boring and deterministic: **look the word up first,
guess only when nobody knows it.**

## The layer stack

Priority, highest first:

1. **Your mark in the text** — never overridden by anything.
2. **Your personal dictionary** — names and your own words, learned from
   your edits. Fix `Н+ова` once, it stays fixed forever.
3. **Open stress dictionaries** — deterministic lookup:
   - RU: Koziev stress dictionary — 1.68M word forms, **CC0**
   - RU: RUAccent dictionary — **MIT**
   - UA: lang-uk/ukrainian-word-stress — ~2.9M word forms, **MIT**
   - EN: CMUdict — **BSD-2**
   
   A word form with several stress variants is a **homograph**: Nagolos
   returns all variants and flags the word — it never guesses silently.
4. **A neural accentor** (RUAccent) — only for words no dictionary knows,
   and as a *hint* for homographs, never as the final word.

Words nobody could resolve land in an **unresolved queue** — each with the
sentence it came from. You click the right vowel, the fix drops into your
personal dictionary, and that word is never asked about again. The base
effectively learns from your edits — with zero ML.

## Local stress database

On first setup the app downloads the open dictionaries once and **builds
its own local stress database** (import + indexing into SQLite — not ML
training), with progress shown per source. After that: fully offline.

## Marks format

One internal format: **U+0301 combining acute after the stressed vowel**
(`за́мок`). Accentor-style `+` before the vowel (`з+амок`) is accepted on
input and converted losslessly — including when you resolve queued words
by hand.

## Video mode — dub a finished video right inside Nagolos *(in development)*

Nagolos is growing from a stress engine into a **free local voice-over
studio for video**:

1. Drop in a **finished video** and paste your narration text.
2. Nagolos splits the text into fragments, voices each fragment separately
   and lays them along the video's timeline (pauses and gentle tempo
   fitting), then exports one finished file: **your video, dubbed**.
3. **A voice per character** — the full voice set and voice styles of
   Smart Video Factory move in: different voices per speaker, pitch up /
   pitch down, narrator styles. Voice export also works fragment-by-fragment
   (per sentence/paragraph) for manual editing in your own editor.
4. **Factory integration:** a button inside Smart Video Factory opens
   Nagolos as a separate window/process; you drag the rendered video in,
   Nagolos mounts the sound while the Factory keeps rendering the next
   video in parallel.

Honest status: this mode is **raw and in active development** — the stress
core below is tested and real; the video mode is being built now and lands
step by step. No cloud, no per-minute meter, no subscription — the paid
cloud re-voicing weakness, answered locally and free.

## Status

`v0.1.0` — the stress core is here and tested: mark conversion, one-click
stress moving, the dictionary-first layer, the local DB builder and the
unresolved queue (27 chain tests). The desktop editor (PySide6) and the
Qwen3-TTS synthesis back end (Apache-2.0, with a Russian stress fine-tune
that follows manual marks in 96% of counter-dictionary cases) are the next
milestones, together with the Video mode above — see
[docs/DESIGN.md](docs/DESIGN.md).

## How to get Nagolos

This repository is the project's **showcase**: description, design and
the tested stress core. The finished program is **not** a public
download — it is issued **on request**: write to
**mvsoftwarestudio.tb@gmail.com**, and we send you the build together
with a personal activation code for your machine. One honest fixed
price, no subscription, yours forever.

## Core library (in this repo)

```bash
python -m unittest discover -s tests -v
```

```python
from nagolos import accent_text, build_db, SqliteStressDict

build_db(["dictionaries/koziev.txt", "dictionaries/ruaccent.txt"], "stress.db")
db = SqliteStressDict("stress.db")
text, report = accent_text("На горе стоит замок, а кошка спит.",
                           personal={"нова": ["но\u0301ва"]},
                           dictionary=db, model_fn=None)
# кошка — from the dictionary; замок — flagged in report["ambiguous"],
# never guessed.
```

## Licenses — clean or not included

Our own code: **MIT**. Every bundled component is CC0 / MIT / BSD /
Apache-2.0, with attribution — full list in [LICENSES.md](LICENSES.md).
Sources under non-commercial or share-alike terms (VESUM, OpenRussian,
Wiktionary extracts) are **deliberately excluded**, however good they are.

## Honest boundaries

- Ukrainian: the dictionary layer fully works; a clean-licensed local UA
  TTS back end is a separate research item (Qwen3-TTS has no Ukrainian).
- Voice cloning: clone only your own voice, or a voice you have
  permission to use.

---

By [MV Software Studio](https://github.com/Hammelleon) — local tools where the
paid cloud is weakest. This tool is a free showcase of the studio; custom work is priced honestly, with no subscriptions, ever.
