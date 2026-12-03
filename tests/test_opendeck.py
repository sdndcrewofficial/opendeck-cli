import tempfile
import unittest

from opendeck import add_card, load_deck, next_card, record_review, save_deck, stats_summary


class TestOpenDeck(unittest.TestCase):
    def test_add_review_and_stats(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            path = f"{tmpdir}/deck.json"
            deck = load_deck(path)
            card = add_card(deck, "What is HTTP 404?", "Not Found", topic="Web")
            self.assertEqual(card["id"], 1)

            record_review(card, knew_it=True)
            record_review(card, knew_it=False)
            save_deck(path, deck)

            reloaded = load_deck(path)
            summary = stats_summary(reloaded)
            self.assertEqual(summary["total_cards"], 1)
            self.assertEqual(summary["total_reviews"], 2)
            self.assertEqual(summary["accuracy_percent"], 50.0)
            self.assertIsNotNone(next_card(reloaded))


if __name__ == "__main__":
    unittest.main()
