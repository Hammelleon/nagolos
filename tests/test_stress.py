"""Chain tests for Nagolos PoC stress logic: gesture -> core -> result.
Run: python3 -m unittest test_stress -v
"""
import unittest
from nagolos.stress import (ACUTE, plus_to_acute, strip_marks, move_stress_in_word,
                    word_stress_index, click_to_stress, find_homographs)

A = ACUTE


class TestConverter(unittest.TestCase):
    def test_castle_both_ways(self):
        self.assertEqual(plus_to_acute("з+амок"), f"за{A}мок")   # royal castle
        self.assertEqual(plus_to_acute("зам+ок"), f"замо{A}к")   # lock

    def test_nova_name(self):
        self.assertEqual(plus_to_acute("Н+ова"), f"Но{A}ва")

    def test_sentence_no_loss(self):
        src = "З+амок стоял на гор+е, а зам+ок висел на дв+ери."
        out = plus_to_acute(src)
        self.assertNotIn("+", out)
        self.assertEqual(out.count(A), 4)
        self.assertEqual(strip_marks(out), "Замок стоял на горе, а замок висел на двери.")

    def test_plus_not_before_vowel_untouched(self):
        self.assertEqual(plus_to_acute("2+2=4"), "2+2=4")
        self.assertEqual(plus_to_acute("C++"), "C++")

    def test_no_double_mark(self):
        self.assertEqual(plus_to_acute(f"з+а{A}мок"), f"за{A}мок")


class TestMoveAndToggle(unittest.TestCase):
    def test_move(self):
        self.assertEqual(move_stress_in_word(f"за{A}мок", 3), f"замо{A}к")

    def test_toggle_off(self):
        self.assertEqual(move_stress_in_word(f"за{A}мок", 1), "замок")

    def test_consonant_rejected(self):
        with self.assertRaises(ValueError):
            move_stress_in_word("замок", 0)  # 'з' is not a vowel

    def test_stress_index(self):
        self.assertEqual(word_stress_index(f"мук{A}и"), 2)
        self.assertIsNone(word_stress_index("муки"))


class TestClickGesture(unittest.TestCase):
    def test_click_moves_stress(self):
        text = f"На горе стоял з{A}амок."
        # click on 'о' in замок (second vowel)
        pos = text.index("мо") + 1  # position of 'о' char... compute plainly:
        # find the 'о' after 'м'
        pos = text.index("м", text.index("з")) + 1
        out = click_to_stress(text, pos)
        self.assertEqual(out, f"На горе стоял замо{A}к.")

    def test_click_same_vowel_toggles_off(self):
        text = f"Но{A}ва пришла."
        pos = text.index("о")  # the stressed 'о' (first vowel of Нова)
        out = click_to_stress(text, pos)
        self.assertEqual(out, "Нова пришла.")

    def test_click_on_consonant_noop(self):
        text = f"за{A}мок"
        out = click_to_stress(text, 0)  # 'з'
        self.assertEqual(out, text)

    def test_click_on_mark_acts_on_vowel(self):
        text = f"му{A}ки"
        pos = text.index(A)
        out = click_to_stress(text, pos)
        self.assertEqual(out, "муки")  # toggled off


class TestHomographs(unittest.TestCase):
    def test_found_once_each(self):
        text = "Замок и замок, муки и муки, record the record."
        found = [w for _, w in find_homographs(text)]
        self.assertEqual(found, ["замок", "замок", "муки", "муки", "record", "record"])

    def test_plain_words_not_flagged(self):
        self.assertEqual(find_homographs("Кошка спит на ковре."), [])


if __name__ == "__main__":
    unittest.main()
