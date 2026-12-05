"""Chain tests for the dictionary-first layer priority (GATES D.1/D.2).
Run: python3 -m unittest test_dict_layer -v
"""
import unittest
from nagolos.dict_layer import accent_text, lookup_word

A = "\u0301"

# Mini dictionaries in the real format: plain -> [marked variants]
DICT = {
    "замок": [f"за{A}мок", f"замо{A}к"],          # homograph: 2 variants
    "муки": [f"му{A}ки", f"муки{A}"],
    "кошка": [f"ко{A}шка"],                        # unambiguous
    "стоит": [f"сто{A}ит", f"стои{A}т"],
}
PERSONAL = {
    "нова": [f"Но{A}ва".lower()],                  # user's name, fixed forever
    "замок": [f"замо{A}к"],                        # user always means the lock
}


class CountingModel:
    def __init__(self):
        self.calls = []

    def __call__(self, plain):
        self.calls.append(plain)
        return f"ква{A}нтовый" if plain == "квантовый" else None


class TestPriority(unittest.TestCase):
    def test_manual_beats_everything(self):
        model = CountingModel()
        text, rep = accent_text(f"За{A}мок на горе.", PERSONAL, DICT, model)
        self.assertEqual(text, f"За{A}мок на горе.")
        self.assertEqual(rep["manual"], 1)
        # model consulted ONLY for the OOV word "горе", never for the manual word
        self.assertEqual(model.calls, ["горе"])

    def test_personal_beats_dict_ambiguity(self):
        text, rep = accent_text("Замок на двери.", PERSONAL, DICT, CountingModel())
        self.assertEqual(text, f"Замо{A}к на двери.")  # personal single variant applied
        self.assertEqual(rep["personal"], 1)
        self.assertEqual(rep["ambiguous"], [])

    def test_dict_unambiguous_applied_model_not_called(self):
        model = CountingModel()
        text, rep = accent_text("Кошка спит.", PERSONAL, DICT, model)
        self.assertEqual(text, f"Ко{A}шка спит.")
        self.assertEqual(rep["dict"], 1)
        self.assertEqual(model.calls, [])

    def test_dict_ambiguous_not_guessed(self):
        model = CountingModel()
        text, rep = accent_text("Замок на горе.", {}, DICT, model)  # no personal dict
        self.assertEqual(text, "Замок на горе.")  # left unmarked
        self.assertEqual(len(rep["ambiguous"]), 1)
        self.assertEqual(rep["ambiguous"][0][1], [f"за{A}мок", f"замо{A}к"])
        # model NOT consulted for the ambiguous word; only for OOV "горе"
        self.assertEqual(model.calls, ["горе"])

    def test_model_only_for_oov(self):
        model = CountingModel()
        text, rep = accent_text("Кошка и квантовый замок.", {}, DICT, model)
        self.assertEqual(model.calls, ["квантовый"])
        self.assertEqual(rep["model"], 1)
        self.assertIn(f"ква{A}нтовый", text)

    def test_monosyllabic_never_sent_to_model(self):
        model = CountingModel()
        text, rep = accent_text("Он шёл в дом.", {}, {}, model)
        self.assertEqual(model.calls, [])
        self.assertEqual(text, "Он шёл в дом.")

    def test_lookup_statuses(self):
        self.assertEqual(lookup_word(f"за{A}мок", PERSONAL, DICT)[0], "manual")
        self.assertEqual(lookup_word("нова", PERSONAL, DICT)[0], "personal")
        self.assertEqual(lookup_word("кошка", PERSONAL, DICT)[0], "dict")
        self.assertEqual(lookup_word("замок", {}, DICT)[0], "ambiguous")
        self.assertEqual(lookup_word("абракадабра", PERSONAL, DICT)[0], "oov")


if __name__ == "__main__":
    unittest.main()


class TestUkrainianLetters(unittest.TestCase):
    def test_ua_words_tokenize_whole(self):
        d = {"кішка": ["кі\u0301шка"], "мова": ["мо\u0301ва"]}
        out, rep = accent_text("Кішка і мова.", {}, d, None)
        self.assertIn("Кі\u0301шка", out)
        self.assertIn("мо\u0301ва", out)
