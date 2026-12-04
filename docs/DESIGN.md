# Nagolos — design

## Problem

Free/mobile stress in Russian and Ukrainian makes TTS voice-over wrong on
homographs (`зАмок/замОк`), names and rare words. Neural accentors alone
leave a few percent of errors — a defect in every second sentence.

## Principle: dictionary first, model last

Layer priority (highest first):

1. **Manual mark in the text** — absolute; nothing overrides it.
2. **Personal dictionary** (`custom_dict`) — the user's names and words;
   every manual fix can be saved here; applied automatically ever after.
3. **Open dictionary** — deterministic lookup in the local stress DB.
   One variant → applied silently. Several variants → homograph: all
   variants returned to the editor, word highlighted, never guessed.
4. **Neural accentor** — only for out-of-dictionary words; for homographs
   it may *suggest*, the human decides.

## Local stress database (first-run build)

- The app downloads the pinned open dictionaries once (Koziev RU CC0,
  RUAccent RU MIT, lang-uk UA MIT, CMUdict EN BSD-2), showing per-source
  progress, sizes and hashes.
- It then **builds its own DB**: import into one format
  (`wordform → [U+0301 variants]`), deduplication across sources,
  conflicting variants kept as homographs, SQLite index on wordform.
  This is import + indexing, not ML training, and the UI says so.
- Rebuilds happen only on explicit dictionary update; the personal
  dictionary is never touched by a build.

## Unresolved queue

A word resolved by no layer is queued **once**, with its sentence context.
The user clicks the correct vowel (input accepted in `+`-format or as a
U+0301 click); the fix is written to the personal dictionary, so the word
is never queued again. Lines containing unresolved words are flagged in
the editor before synthesis.

## Marks

Internal format: U+0301 after the stressed vowel. `+`-before-vowel input
is converted losslessly (`plus_to_acute`). Clicking a vowel in the editor
moves the mark; clicking the stressed vowel removes it (toggle).

## Synthesis back end (next milestone)

Qwen3-TTS-12Hz-1.7B-Base (Apache-2.0) for cloning/multilingual synthesis;
for Russian, the stress fine-tune
`siriusfreak/qwen3-tts-12hz-1.7b-ru-stress-cf` (Apache-2.0), which follows
U+0301 marks — 100% on dictionary stress, 96% against the dictionary in
the author's audio-verified tests — so a human's manual mark wins over the
model's habits. Per-character voices: built-in set + cloning from a short
reference (5–15 s of clean speech + exact transcript).

## License discipline

Bundled: CC0 / MIT / BSD / Apache-2.0 only. Non-commercial (VESUM),
share-alike (OpenRussian, Wiktionary extracts) and AGPL sources are
excluded by design and listed in `../LICENSES.md`.

## Known boundaries

- Ukrainian synthesis: no clean-licensed local back end selected yet
  (Qwen3-TTS covers 10 languages, Ukrainian is not among them). The UA
  dictionary layer is fully functional regardless.
- English homographs (`REcord/reCORD`, `read`, `lead`) use the same
  layer stack with CMUdict as the dictionary.
