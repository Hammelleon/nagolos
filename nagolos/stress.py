"""Nagolos PoC core: stress markup logic (pure python, no Qt, no models).

Internal format: U+0301 combining acute AFTER the stressed vowel.
Accentor (ruaccent) format: '+' BEFORE the stressed vowel.
Manual marks are law: functions here never invent stress, they only
convert / move / strip exactly what they are told.
"""
import re
import unicodedata

ACUTE = "\u0301"
RU_VOWELS = "аеёиоуыэюяАЕЁИОУЫЭЮЯ"
UA_VOWELS = "аеєиіїоуюяАЕЄИІЇОУЮЯ"
EN_VOWELS = "aeiouyAEIOUY"

# Homographs to highlight in the editor ("check me"), RU + EN.
RU_HOMOGRAPHS = {
    "замок", "муки", "орган", "стоит", "плачу", "белки", "пропасть",
    "среда", "духи", "хлопок", "стрелки", "полки", "вина", "дома",
    "воды", "земли", "руки", "ноги", "лица", "слова", "дела",
}
EN_HOMOGRAPHS = {
    "record", "present", "object", "subject", "permit", "conduct",
    "read", "lead", "live", "wind", "bow", "close", "minute", "refuse",
}


def plus_to_acute(text: str) -> str:
    """Convert accentor '+'-before-vowel markup to U+0301-after-vowel.

    '+а' -> 'а\\u0301'. A '+' not followed by a vowel is left untouched
    (it is punctuation/math, not a stress mark). Existing U+0301 marks
    are preserved; a word never gains a second mark from a stray '+' if
    it already carries one right after that vowel.
    """
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "+" and i + 1 < len(text) and (text[i + 1] in RU_VOWELS or text[i + 1] in EN_VOWELS):
            vowel = text[i + 1]
            out.append(vowel)
            # do not double-mark
            if not (i + 2 < len(text) and text[i + 2] == ACUTE):
                out.append(ACUTE)
            i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def strip_marks(text: str) -> str:
    """Remove all U+0301 marks (plain text)."""
    return text.replace(ACUTE, "")


def word_stress_index(word: str):
    """Return index (in the plain, mark-free word) of the stressed vowel, or None."""
    plain_pos = -1
    chars = list(word)
    for i, ch in enumerate(chars):
        if ch == ACUTE:
            return plain_pos  # mark sits after plain_pos
        plain_pos += 1
    return None


def _split_token(token: str):
    """Split a token into (prefix, word, suffix) by non-letter edges."""
    m = re.match(r"^([^A-Za-zА-Яа-яЁё]*)([A-Za-zА-Яа-яЁё\u0301+]*)(.*)$", token, re.DOTALL)
    return m.group(1), m.group(2), m.group(3)


def move_stress_in_word(word: str, plain_vowel_index: int) -> str:
    """Move/set the stress mark to the vowel at plain_vowel_index
    (index into the mark-free word, counting ALL letters; must point at a vowel).
    If that vowel already carries the mark, the mark is REMOVED (toggle off) —
    this is the editor's one-click behaviour.
    """
    plain = strip_marks(word)
    if plain_vowel_index < 0 or plain_vowel_index >= len(plain):
        raise ValueError("index out of range")
    if plain[plain_vowel_index] not in RU_VOWELS and plain[plain_vowel_index] not in UA_VOWELS and plain[plain_vowel_index] not in EN_VOWELS:
        raise ValueError("stress can only sit on a vowel")
    if word_stress_index(word) == plain_vowel_index:
        return plain  # toggle off
    return plain[: plain_vowel_index + 1] + ACUTE + plain[plain_vowel_index + 1:]


def click_to_stress(text: str, char_offset: int) -> str:
    """Editor gesture: a click at char_offset in the DISPLAYED text (marks included
    in offsets as zero-width? No — in our model offsets count real string chars,
    U+0301 occupies one position). If the click lands on a vowel letter, move the
    word's stress there (or toggle off). If it lands exactly on a U+0301, treat it
    as a click on the preceding vowel. Clicks elsewhere change nothing.
    """
    if char_offset < 0 or char_offset >= len(text):
        return text
    # find token boundaries (whitespace-separated)
    start = char_offset
    while start > 0 and not text[start - 1].isspace():
        start -= 1
    end = char_offset
    while end < len(text) and not text[end].isspace():
        end += 1
    token = text[start:end]
    pos_in_token = char_offset - start
    if pos_in_token < len(token) and token[pos_in_token] == ACUTE:
        pos_in_token -= 1
    # map displayed position to plain-letter index inside the word part
    prefix, word, suffix = _split_token(token)
    if pos_in_token < len(prefix):
        return text
    wpos = pos_in_token - len(prefix)
    if wpos >= len(word):
        return text
    # count plain letters up to wpos
    plain_idx = -1
    hit = False
    for i, ch in enumerate(word):
        if ch == ACUTE:
            continue
        plain_idx += 1
        if i == wpos:
            hit = True
            break
    if not hit:
        return text
    plain_word = strip_marks(word)
    if plain_word[plain_idx] not in RU_VOWELS and plain_word[plain_idx] not in UA_VOWELS and plain_word[plain_idx] not in EN_VOWELS:
        return text
    new_word = move_stress_in_word(word, plain_idx)
    return text[:start] + prefix + new_word + suffix + text[end:]


def find_homographs(text: str):
    """Return [(start, plain_word_lower)] for highlighted homograph tokens."""
    found = []
    for m in re.finditer(r"\S+", text):
        token = m.group(0)
        _, word, _ = _split_token(token)
        plain = strip_marks(word).lower()
        if plain in RU_HOMOGRAPHS or plain in EN_HOMOGRAPHS:
            found.append((m.start(), plain))
    return found


def normalize(text: str) -> str:
    return unicodedata.normalize("NFC", text)
