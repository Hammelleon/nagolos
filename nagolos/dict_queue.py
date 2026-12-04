"""Unresolved-words queue + one-time dictionary DB build (Maksym, 2026-12-03).

Queue: a word no layer could resolve is listed ONCE, with the sentence it
was seen in. The user clicks the right vowel -> the fix lands in the
personal dictionary -> the word is never asked about again.

Build: open dictionaries are downloaded once by the app, then imported
and indexed into the app's OWN local SQLite stress DB. Import+indexing,
not ML training.
"""
import re
import sqlite3
from pathlib import Path

from .dict_layer import accent_text
from .stress import ACUTE, strip_marks, plus_to_acute

SENT_SPLIT = re.compile(r"(?<=[.!?…])\s+")


class UnresolvedQueue:
    def __init__(self, personal: dict):
        self.personal = personal          # shared reference: fixes land here
        self._items = {}                  # plain word -> {"word":..., "contexts":[...]}

    def add_text(self, text, dictionary=None, model_fn=None):
        """Run the layer pipeline; collect unresolved words with context."""
        _, report = accent_text(text, self.personal, dictionary or {}, model_fn)
        sentences = SENT_SPLIT.split(text)
        for plain in report["unresolved"]:
            ctx = next((s for s in sentences if plain in strip_marks(s).lower()), text)
            item = self._items.setdefault(plain, {"word": plain, "contexts": []})
            if ctx not in item["contexts"]:
                item["contexts"].append(ctx)
        return report

    def items(self):
        return list(self._items.values())

    def __len__(self):
        return len(self._items)

    def resolve(self, plain: str, marked: str):
        """User's one-click fix. `marked` may be '+'-format or U+0301 format.
        Stores into the personal dictionary and drops the word from the queue."""
        plain = plain.lower()
        variant = plus_to_acute(marked) if "+" in marked else marked
        if ACUTE not in variant:
            raise ValueError("marked variant carries no stress mark")
        if strip_marks(variant).lower() != plain:
            raise ValueError("marked variant is a different word")
        self.personal[plain] = [variant.lower()]
        self._items.pop(plain, None)
        return variant.lower()


# ---------------- one-time DB build ----------------

def _parse_source_line(line: str):
    """One dictionary source line -> (plain, variant) or None.
    Accepts: 'з+амок', 'за́мок' (U+0301), or 'замок за́мок' (plain + marked)."""
    line = line.strip()
    if not line or line.startswith("#"):
        return None
    parts = line.split()
    marked = None
    for p in parts:
        if "+" in p or ACUTE in p:
            marked = p
            break
    if marked is None:
        return None
    variant = plus_to_acute(marked) if "+" in marked else marked
    plain = strip_marks(variant).lower()
    if not plain.isalpha():
        return None
    return plain, variant.lower()


def build_db(source_paths, out_path):
    """Import dictionary text files into a fresh SQLite stress DB.
    Returns {source_name: rows_added, ..., 'total_forms': n, 'total_variants': m}.
    Conflicting variants for one wordform are ALL kept (homographs)."""
    out = Path(out_path)
    if out.exists():
        out.unlink()
    con = sqlite3.connect(str(out))
    con.execute("CREATE TABLE forms (plain TEXT NOT NULL, variant TEXT NOT NULL, source TEXT, UNIQUE(plain, variant))")
    stats = {}
    for src in source_paths:
        src = Path(src)
        added = 0
        for line in src.read_text(encoding="utf-8").splitlines():
            parsed = _parse_source_line(line)
            if not parsed:
                continue
            plain, variant = parsed
            cur = con.execute(
                "INSERT OR IGNORE INTO forms(plain, variant, source) VALUES (?,?,?)",
                (plain, variant, src.name))
            added += cur.rowcount
        stats[src.name] = added
    con.execute("CREATE INDEX idx_forms_plain ON forms(plain)")
    con.commit()
    stats["total_forms"] = con.execute("SELECT COUNT(DISTINCT plain) FROM forms").fetchone()[0]
    stats["total_variants"] = con.execute("SELECT COUNT(*) FROM forms").fetchone()[0]
    con.close()
    return stats


class SqliteStressDict:
    """Mapping adapter over the built DB, compatible with dict_layer lookups:
    `plain in d` and `d[plain] -> [variants]`."""

    def __init__(self, db_path):
        self.con = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)

    def __contains__(self, plain):
        return self.con.execute(
            "SELECT 1 FROM forms WHERE plain=? LIMIT 1", (plain,)).fetchone() is not None

    def __getitem__(self, plain):
        rows = self.con.execute(
            "SELECT variant FROM forms WHERE plain=? ORDER BY variant", (plain,)).fetchall()
        if not rows:
            raise KeyError(plain)
        return [r[0] for r in rows]

    def close(self):
        self.con.close()
