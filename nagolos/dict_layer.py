"""Nagolos dictionary-first accentuation (Maksym's addition, 2026-12-03).

Priority, highest first:
  1. manual mark already in the text  — law, never overridden
  2. personal dictionary (custom_dict) — the user's own words/names
  3. open dictionary — deterministic; >1 stress variant = homograph,
     returned as AMBIGUOUS, never guessed silently
  4. model — called ONLY for words no dictionary knows

Dictionaries map: plain lowercase wordform -> list of marked variants
(U+0301 format). One variant = apply; many = ambiguous.
"""
import re
from .stress import ACUTE, strip_marks, plus_to_acute, RU_VOWELS, UA_VOWELS, EN_VOWELS

WORD_RE = re.compile(r"[A-Za-zА-Яа-яЁёІіЇїЄєҐґ]+(?:\u0301[A-Za-zА-Яа-яЁёІіЇїЄєҐґ]*)*")


def _vowel_count(plain: str) -> int:
    return sum(1 for c in plain if c in RU_VOWELS or c in UA_VOWELS or c in EN_VOWELS)


def lookup_word(word, personal, dictionary):
    """Return (status, variants): status in manual/personal/dict/ambiguous/oov.
    `word` is a single token as it appears in text (may carry a mark)."""
    if ACUTE in word:
        return ("manual", [word])
    plain = strip_marks(word).lower()
    if _vowel_count(plain) <= 1:
        return ("oov", [])  # monosyllabic: no stress choice to make; model not needed
    if personal and plain in personal:
        return ("personal", list(personal[plain]))
    if dictionary and plain in dictionary:
        variants = list(dictionary[plain])
        if len(variants) == 1:
            return ("dict", variants)
        return ("ambiguous", variants)
    return ("oov", [])


def _apply_case(original_plain: str, variant: str) -> str:
    """Transfer the case pattern of the original word onto a lowercase variant."""
    if original_plain.isupper():
        return variant.upper().replace(ACUTE.lower(), ACUTE)  # acute unaffected by upper()
    if original_plain[:1].isupper():
        # capitalize first letter of the plain part, keep the mark position
        plain_v = strip_marks(variant)
        stress_pos = None
        seen = -1
        for ch in variant:
            if ch == ACUTE:
                stress_pos = seen
                break
            seen += 1
        cap = plain_v[:1].upper() + plain_v[1:]
        if stress_pos is None:
            return cap
        return cap[: stress_pos + 1] + ACUTE + cap[stress_pos + 1:]
    return variant


def accent_text(text, personal=None, dictionary=None, model_fn=None):
    """Accent a whole text by the layer priority.
    model_fn(plain_word_lower) -> marked variant or None (only called for OOV
    polysyllabic words). Returns (new_text, report) where report counts
    outcomes per layer and lists ambiguous words with their variants.
    """
    personal = personal or {}
    dictionary = dictionary or {}
    report = {"manual": 0, "personal": 0, "dict": 0, "ambiguous": [], "model": 0, "oov_left": 0,
              "unresolved": []}
    out = []
    last = 0
    for m in WORD_RE.finditer(text):
        out.append(text[last:m.start()])
        word = m.group(0)
        status, variants = lookup_word(word, personal, dictionary)
        if status == "manual":
            report["manual"] += 1
            out.append(word)
        elif status in ("personal", "dict"):
            report[status] += 1
            out.append(_apply_case(strip_marks(word), variants[0]))
        elif status == "ambiguous":
            report["ambiguous"].append((strip_marks(word), variants))
            out.append(word)  # left unmarked on purpose: editor highlights it
        else:  # oov
            plain = strip_marks(word)
            if _vowel_count(plain) <= 1:
                out.append(word)
            elif model_fn is not None:
                guess = model_fn(plain.lower())
                if guess:
                    report["model"] += 1
                    out.append(_apply_case(plain, guess))
                else:
                    report["oov_left"] += 1
                    if plain.lower() not in report["unresolved"]:
                        report["unresolved"].append(plain.lower())
                    out.append(word)
            else:
                report["oov_left"] += 1
                if plain.lower() not in report["unresolved"]:
                    report["unresolved"].append(plain.lower())
                out.append(word)
        last = m.end()
    out.append(text[last:])
    return "".join(out), report
