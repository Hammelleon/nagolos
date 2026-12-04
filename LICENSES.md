# Third-party components and data — licenses & attribution

Udarnik's own code is MIT (see `LICENSE`). Below is every third-party
component or dataset the project uses or plans to bundle, with its license
verified against the primary source. Rule of the project: **only CC0 /
MIT / BSD / Apache-2.0 are bundled.** Anything else is listed under
"Deliberately excluded" so the decision is auditable.

## Bundled / used

| Component | What for | License | Source |
|---|---|---|---|
| Koziev Russian stress dictionary | RU dictionary layer, 1.68M word forms | **CC0** | via the `ruTS` package documentation ("словарь ударений Ильи Козиева: 1,68 млн словоформ (CC0)") |
| RUAccent (Den4ikAI) — dictionary + accentor models | RU dictionary variants + neural fallback for out-of-dictionary words | **MIT** | github.com/Den4ikAI/ruaccent, Copyright Denis Petrov |
| lang-uk/ukrainian-word-stress | UA dictionary layer, ~2.9M word forms | **MIT** | github.com/lang-uk |
| CMU Pronouncing Dictionary (CMUdict 0.7b) | EN dictionary layer, 134k+ words | **BSD 2-Clause** | Copyright (C) 1993-2015 Carnegie Mellon University. All rights reserved. Redistribution and use in source and binary forms, with or without modification, are permitted provided the copyright notice, conditions and disclaimer are retained/reproduced. |
| Qwen3-TTS-12Hz-1.7B-Base (Qwen Team, Alibaba Cloud) | TTS back end (synthesis milestone) | **Apache-2.0** | huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base |
| siriusfreak/qwen3-tts-12hz-1.7b-ru-stress-cf | Russian stress fine-tune: follows U+0301 marks, 100% dictionary / 96% counter-dictionary in the author's audio-verified evaluation | **Apache-2.0** | huggingface.co/siriusfreak/qwen3-tts-12hz-1.7b-ru-stress-cf |

Model weights are **not** committed to this repository; the app downloads
them from their publishers on first setup.

## Deliberately excluded (license discipline)

| Source | License | Why excluded |
|---|---|---|
| VESUM (Ukrainian morphological dictionary) | CC BY-**NC**-SA 4.0 | Non-commercial clause |
| OpenRussian / russian-dictionary | CC BY-SA 4.0 | Share-alike |
| Wiktionary / kaikki.org extracts (RU/UA) | CC BY-SA 4.0 (+ GFDL) | Share-alike |
| ua-stress-engine | AGPL-3.0 | Strong copyleft |
| Silero TTS models | Custom license | Not clean for redistribution/bundling; may only ever appear as a user-side optional download |
| Zaliznyak dictionary via odict.ru | Unclear | No bundling until the license is established |
