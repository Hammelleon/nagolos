"""Nagolos — dictionary-first word stress for Russian & Ukrainian text,
built for local TTS voice-over. See docs/DESIGN.md."""
from .stress import plus_to_acute, strip_marks, move_stress_in_word, click_to_stress, find_homographs
from .dict_layer import accent_text, lookup_word
from .dict_queue import UnresolvedQueue, build_db, SqliteStressDict

__version__ = "0.1.0"
__all__ = [
    "plus_to_acute", "strip_marks", "move_stress_in_word", "click_to_stress",
    "find_homographs", "accent_text", "lookup_word",
    "UnresolvedQueue", "build_db", "SqliteStressDict",
]
