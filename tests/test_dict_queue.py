"""Chain tests: DB build (D.6 mechanics) + unresolved queue (D.7).
Run: python3 -m unittest test_dict_queue -v
"""
import tempfile
import json
import unittest
from pathlib import Path

from nagolos.dict_layer import accent_text
from nagolos.dict_queue import UnresolvedQueue, build_db, SqliteStressDict

A = "\u0301"


class TestBuildDb(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=".")
        d = Path(self.tmp.name)
        (d / "src_plus.txt").write_text(
            "з+амок\nзам+ок\nк+ошка\n# comment\nпросто слово без знака\n", encoding="utf-8")
        (d / "src_acute.txt").write_text(
            f"му{A}ки\nмуки{A}\nза{A}мок\n", encoding="utf-8")  # за́мок duplicates src1 variant
        self.stats = build_db([d / "src_plus.txt", d / "src_acute.txt"], d / "stress.db")
        self.db = SqliteStressDict(d / "stress.db")

    def tearDown(self):
        self.db.close()
        self.tmp.cleanup()

    def test_counts_and_dedup(self):
        self.assertEqual(self.stats["total_forms"], 3)      # замок, кошка, муки
        self.assertEqual(self.stats["total_variants"], 5)   # замок x2, кошка x1, муки x2; дубль за́мок из второго источника отсечён

    def test_lookup_variants(self):
        self.assertEqual(self.db["замок"], [f"за{A}мок", f"замо{A}к"])
        self.assertEqual(self.db["муки"], [f"му{A}ки", f"муки{A}"])
        self.assertIn("кошка", self.db)
        self.assertNotIn("собака", self.db)

    def test_db_drives_accent_text(self):
        text, rep = accent_text("Кошка и замок.", {}, self.db, None)
        self.assertEqual(text, f"Ко{A}шка и замок.")  # кошка applied, замок ambiguous
        self.assertEqual(len(rep["ambiguous"]), 1)


class TestQueue(unittest.TestCase):
    def test_full_cycle(self):
        personal = {}
        q = UnresolvedQueue(personal)
        model = lambda plain: None  # model knows nothing
        q.add_text("Глокая куздра штеко будланула бокра. Глокая куздра снова тут.", {}, model)
        self.assertEqual(len(q), 6)  # глокая, куздра, штеко, будланула, бокра, снова — каждое один раз, повторы не плодят записей
        words = {i["word"] for i in q.items()}
        self.assertIn("куздра", words)
        # context is kept
        kuzdra = next(i for i in q.items() if i["word"] == "куздра")
        self.assertTrue(any("куздра" in c for c in kuzdra["contexts"]))
        # user fixes one word in one click ('+' format, as Maksym described)
        q.resolve("куздра", "к+уздра")
        self.assertEqual(personal["куздра"], [f"ку{A}здра"])
        self.assertNotIn("куздра", {i["word"] for i in q.items()})
        # second run: the fixed word is never asked again, stress comes from personal
        text, rep = accent_text("Куздра спит.", personal, {}, model)
        self.assertEqual(text, f"Ку{A}здра спит.")
        self.assertEqual(rep["personal"], 1)
        q2 = UnresolvedQueue(personal)
        q2.add_text("Куздра спит.", {}, model)
        self.assertNotIn("куздра", {i["word"] for i in q2.items()})

    def test_resolve_rejects_other_word(self):
        q = UnresolvedQueue({})
        with self.assertRaises(ValueError):
            q.resolve("куздра", "соб+ака")


if __name__ == "__main__":
    unittest.main()


class TestRealFormats(unittest.TestCase):
    def test_koziev_caret_and_json_source(self):
        import gzip as _gz
        tmp = tempfile.TemporaryDirectory(dir=".")
        d = Path(tmp.name)
        (d / "koziev.tsv").write_text(
            "замок\tз+амок\nзамок\tзам^ок\n-де\t-д^е\n", encoding="utf-8")
        with _gz.open(d / "accents.json.gz", "wt", encoding="utf-8") as f:
            json.dump({"кошка": "к+ошка", "нова": "н+ова"}, f, ensure_ascii=False)
        build_db([d / "koziev.tsv", d / "accents.json.gz"], d / "s.db")
        db = SqliteStressDict(d / "s.db")
        try:
            self.assertEqual(db["замок"], [f"за{A}мок", f"замо{A}к"])
            self.assertEqual(db["кошка"], [f"ко{A}шка"])
            self.assertEqual(db["нова"], [f"но{A}ва"])
        finally:
            db.close(); tmp.cleanup()
