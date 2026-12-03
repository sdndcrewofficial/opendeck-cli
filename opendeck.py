import argparse
import json
import os
import random
from datetime import datetime, timezone

DEFAULT_DECK_PATH = "decks/sample_deck.json"


def load_deck(path: str) -> dict:
    if not os.path.exists(path):
        return {"title": "New Deck", "cards": []}
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not isinstance(data.get("cards"), list):
        raise ValueError("Invalid deck format: expected an object with a 'cards' list.")
    return data


def save_deck(path: str, deck: dict) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(deck, f, indent=2, ensure_ascii=False)


def add_card(deck: dict, front: str, back: str, topic: str = "General") -> dict:
    front = front.strip()
    back = back.strip()
    if not front or not back:
        raise ValueError("Both front and back of a card must be non-empty.")

    card = {
        "id": len(deck["cards"]) + 1,
        "topic": topic.strip() or "General",
        "front": front,
        "back": back,
        "reviews": 0,
        "correct": 0,
        "last_reviewed": None,
    }
    deck["cards"].append(card)
    return card


def record_review(card: dict, knew_it: bool) -> dict:
    card["reviews"] = int(card.get("reviews", 0)) + 1
    if knew_it:
        card["correct"] = int(card.get("correct", 0)) + 1
    card["last_reviewed"] = datetime.now(timezone.utc).isoformat()
    return card


def next_card(deck: dict) -> dict | None:
    cards = deck.get("cards", [])
    if not cards:
        return None
    # Prioritize least-reviewed cards and lower accuracy
    scored = []
    for c in cards:
        reviews = c.get("reviews", 0)
        correct = c.get("correct", 0)
        accuracy = (correct / reviews) if reviews > 0 else 0.0
        score = (reviews * 10) + (accuracy * 5) + random.uniform(0, 1.5)
        scored.append((score, c))
    scored.sort(key=lambda item: item[0])
    return scored[0][1]


def stats_summary(deck: dict) -> dict:
    cards = deck.get("cards", [])
    total_cards = len(cards)
    total_reviews = sum(c.get("reviews", 0) for c in cards)
    total_correct = sum(c.get("correct", 0) for c in cards)
    accuracy = round((total_correct / total_reviews) * 100, 1) if total_reviews > 0 else 0.0
    return {
        "deck_title": deck.get("title", "Untitled"),
        "total_cards": total_cards,
        "total_reviews": total_reviews,
        "accuracy_percent": accuracy,
    }


def run_cli(argv=None) -> int:
    parser = argparse.ArgumentParser(description="OpenDeck CLI — Plain-JSON study & flashcard tool")
    parser.add_argument("--deck", default=DEFAULT_DECK_PATH, help="Path to JSON deck file")
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_p = subparsers.add_parser("add", help="Add a flashcard")
    add_p.add_argument("--front", required=True, help="Question or prompt")
    add_p.add_argument("--back", required=True, help="Answer or explanation")
    add_p.add_argument("--topic", default="General", help="Topic label")

    subparsers.add_parser("quiz", help="Review the next priority card")
    subparsers.add_parser("stats", help="Show deck statistics")

    args = parser.parse_args(argv)
    deck = load_deck(args.deck)

    if args.command == "add":
        card = add_card(deck, args.front, args.back, args.topic)
        save_deck(args.deck, deck)
        print(f"Added card #{card['id']} [{card['topic']}]: {card['front']}")
        return 0

    if args.command == "quiz":
        card = next_card(deck)
        if not card:
            print("No cards in deck yet. Use 'add' to create one.")
            return 0
        print(f"\n[{card.get('topic', 'General')}] Q: {card['front']}")
        input("Press Enter to reveal answer...")
        print(f"A: {card['back']}\n")
        ans = input("Did you get it right? (y/n): ").strip().lower()
        record_review(card, knew_it=(ans == "y"))
        save_deck(args.deck, deck)
        print("Progress saved.")
        return 0

    if args.command == "stats":
        summary = stats_summary(deck)
        print(json.dumps(summary, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(run_cli())
