# OpenDeck CLI

A lightweight, open-source Python CLI tool for creating and reviewing study flashcards stored in human-readable JSON files.

## Features
- Zero heavy dependencies (Python standard library)
- Plain-text JSON decks easy to version-control or share
- Priority selection favoring less-reviewed and lower-accuracy cards
- Deck statistics tracking

## Usage
```bash
python opendeck.py add --front "What is Big-O notation?" --back "Describes upper-bound growth rate" --topic "CS"
python opendeck.py quiz
python opendeck.py stats
python -m unittest discover -s tests
