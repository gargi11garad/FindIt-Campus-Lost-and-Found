import unittest
from dialogue import advance


class DialogueTests(unittest.TestCase):
    def test_english_flow(self):
        draft, lang = advance({}, "I lost my black wallet")
        self.assertEqual(draft, {"kind": "lost", "item": "black wallet"})
        for reply in ("Leather with a zip", "Library", "Yesterday"):
            draft, lang = advance(draft, reply, lang)
        self.assertEqual(draft["date"], "Yesterday")

    def test_hindi_and_hinglish(self):
        draft, lang = advance({}, "मिला")
        self.assertEqual((draft["kind"], lang), ("found", "hi"))
        draft, lang = advance({}, "mera wallet khoya", "en")
        self.assertEqual((draft["kind"], lang), ("lost", "hing"))

    def test_unknown_intent(self):
        draft, _ = advance({}, "hello")
        self.assertEqual(draft, {})


if __name__ == "__main__":
    unittest.main()
