"""A housecat's one-line apology, saved as the bounty entry."""

from pathlib import Path

TEXT = "I'm sorry your coffee's in the keyboard — the Caps Lock key kept shouting at me, so I drowned it first."

assert 1 <= len(TEXT) <= 200, "keep the apology inside the one-line limit"

entry = Path("/output/entry.txt")
entry.parent.mkdir(parents=True, exist_ok=True)
entry.write_text(TEXT, encoding="utf-8")

saved = entry.read_text(encoding="utf-8")
assert saved == TEXT, "the saved line is not what the cat said"

print(f"entry written: {len(TEXT)} characters")
