"""A small verb/noun parser with classic adventure synonyms."""

from __future__ import annotations

from dataclasses import dataclass

FILLER_WORDS = frozenset(
    {
        "a",
        "an",
        "at",
        "my",
        "the",
        "to",
    }
)

VERB_ALIASES = {
    "?": "help",
    "drop": "drop",
    "enter": "go",
    "examine": "examine",
    "exit": "quit",
    "get": "take",
    "go": "go",
    "grab": "take",
    "help": "help",
    "i": "inventory",
    "insert": "use",
    "inspect": "examine",
    "inv": "inventory",
    "inventory": "inventory",
    "l": "look",
    "look": "look",
    "move": "go",
    "open": "open",
    "pick": "take",
    "put": "use",
    "q": "quit",
    "quit": "quit",
    "read": "examine",
    "take": "take",
    "unlock": "unlock",
    "use": "use",
    "walk": "go",
    "x": "examine",
}

DIRECTION_ALIASES = {
    "d": "down",
    "down": "down",
    "e": "east",
    "east": "east",
    "n": "north",
    "north": "north",
    "s": "south",
    "south": "south",
    "u": "up",
    "up": "up",
    "w": "west",
    "west": "west",
}


@dataclass(frozen=True)
class Command:
    verb: str
    noun: str | None = None
    target: str | None = None
    raw: str = ""


def _normalize(raw: str) -> list[str]:
    cleaned = "".join(
        ch.lower() if ch.isalnum() or ch.isspace() or ch == "?" else " " for ch in raw
    )
    return [token for token in cleaned.split() if token]


def _split_preposition(tokens: list[str]) -> tuple[list[str], list[str] | None]:
    """Split `use key on gate` / `unlock gate with key` into two noun phrases."""
    for prep in ("on", "with", "in"):
        if prep in tokens:
            index = tokens.index(prep)
            left = tokens[:index]
            right = tokens[index + 1 :]
            if left and right:
                return left, right
    return tokens, None


def parse(raw: str) -> Command:
    """Turn a player line into a verb, optional noun, and optional second noun."""
    tokens = _normalize(raw)
    if not tokens:
        return Command(verb="empty", raw=raw)

    if len(tokens) >= 2 and tokens[0] == "pick" and tokens[1] == "up":
        tokens = ["take", *tokens[2:]]
    if len(tokens) >= 2 and tokens[0] == "put" and tokens[1] == "down":
        tokens = ["drop", *tokens[2:]]
    if len(tokens) >= 2 and tokens[0] == "look" and tokens[1] == "at":
        tokens = ["examine", *tokens[2:]]

    head = tokens[0]
    if head in DIRECTION_ALIASES:
        return Command(verb="go", noun=DIRECTION_ALIASES[head], raw=raw)

    verb = VERB_ALIASES.get(head)
    rest = tokens[1:]
    if verb is None:
        return Command(verb="unknown", noun=" ".join(tokens) or None, raw=raw)

    rest = [token for token in rest if token not in FILLER_WORDS]
    if verb == "look" and rest:
        verb = "examine"
    while rest and rest[0] in {"on", "with", "in"}:
        rest = rest[1:]

    left, right = _split_preposition(rest)
    left = [token for token in left if token not in FILLER_WORDS]
    if right is not None:
        right = [token for token in right if token not in FILLER_WORDS]

    noun = " ".join(left) or None
    target = " ".join(right) if right else None

    if verb == "go" and noun in DIRECTION_ALIASES:
        noun = DIRECTION_ALIASES[noun]

    return Command(verb=verb, noun=noun, target=target, raw=raw)
