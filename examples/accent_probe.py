"""Nagolos PoC P.2: live accentor probe — run on Maksym's PC.

Tests the PRIMARY candidate, Den4ikAI/ruaccent (pip package `ruaccent`),
on the control set and prints a table: sentence -> accented (+ format)
-> converted (U+0301). Run in its OWN venv: the rival package
ruaccent-predictor installs a module with the SAME name `ruaccent`,
so the two candidates can never share one environment.

Usage (run_poc.bat style, no manual steps planned for the product):
    python accent_probe.py
Writes accent_probe_result.json next to itself.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent

CONTROL = [
    "На двери висит замок.",            # lock -> zamOk
    "На горе стоит замок.",             # castle -> zAmok
    "Муки закончились, началась мука.",  # flour vs torment (context pair)
    "Нова пришла домой.",               # name -> NOva
    "Орган в соборе и орган чувств — разные вещи.",
    "Это стоит дорого, и он стоит у двери.",
    "Мама мыла раму, а папа читал газету.",  # plain prose
]

# Expected stressed forms (plain word -> expected accented word, + format)
EXPECTED = {
    "На двери висит замок.": "зам+ок",
    "На горе стоит замок.": "з+амок",
    "Нова пришла домой.": "Н+ова",
}


def main():
    from ruaccent import RUAccent
    import sys
    sys.path.insert(0, str(HERE))
    from stress import plus_to_acute

    acc = RUAccent()
    acc.load(omograph_model_size="turbo3.1", use_dictionary=True, tiny_mode=False)
    rows = []
    for s in CONTROL:
        marked = acc.process_all(s)
        rows.append({
            "input": s,
            "plus": marked,
            "acute": plus_to_acute(marked),
            "expected_word": EXPECTED.get(s),
            "expected_hit": (EXPECTED.get(s) in marked) if s in EXPECTED else None,
        })
        print(f"{s}\n  + : {marked}\n  U+: {rows[-1]['acute']}")
    (HERE / "accent_probe_result.json").write_text(
        json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    hits = [r["expected_hit"] for r in rows if r["expected_hit"] is not None]
    print(f"\nExpected-word hits: {sum(hits)}/{len(hits)}")


if __name__ == "__main__":
    main()
