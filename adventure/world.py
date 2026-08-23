"""Rooms, items, and the Night Depot map."""

from __future__ import annotations

from dataclasses import dataclass, field

INVENTORY = "inventory"
HIDDEN = "hidden"


@dataclass
class Item:
    id: str
    name: str
    aliases: frozenset[str]
    description: str
    location: str
    portable: bool = True
    visible: bool = True

    def matches(self, phrase: str) -> bool:
        needle = phrase.strip().lower()
        if not needle:
            return False
        names = {self.id, self.name.lower(), *self.aliases}
        if needle in names:
            return True
        words = needle.split()
        if len(words) == 1:
            return any(words[0] == name.split()[-1] for name in names)
        return any(needle in name for name in names)


@dataclass
class Exit:
    dest: str
    locked: bool = False
    lock_id: str | None = None
    lock_message: str = "The way is barred."
    needs_light: bool = False


@dataclass
class Room:
    id: str
    title: str
    description: str
    exits: dict[str, Exit] = field(default_factory=dict)


@dataclass
class World:
    rooms: dict[str, Room]
    items: dict[str, Item]
    start_room: str = "landing"


def item_by_phrase(items: dict[str, Item], phrase: str) -> Item | None:
    matches = [item for item in items.values() if item.matches(phrase)]
    if not matches:
        return None
    matches.sort(key=lambda item: (item.id != phrase.strip().lower(), item.name))
    return matches[0]


def build_world() -> World:
    rooms = {
        "landing": Room(
            id="landing",
            title="Service Landing",
            description=(
                "You stand on a concrete landing that smells of wet iron and old overtime. "
                "A single bulb ticks like a bored insect. Stairs descend south into the depot. "
                "Your punch card is gone. Of course it is."
            ),
            exits={"south": Exit(dest="lobby")},
        ),
        "lobby": Room(
            id="lobby",
            title="Marble Lobby",
            description=(
                "Once this was meant to impress commuters. The marble is the color of bad milk. "
                "A dry fountain sulks in the center, coins fused to its basin like fossils of "
                "worse decisions. The ticket hall waits south. A cloakroom gapes east. "
                "Stairs climb north."
            ),
            exits={
                "north": Exit(dest="landing"),
                "east": Exit(dest="cloakroom"),
                "south": Exit(dest="ticket"),
            },
        ),
        "cloakroom": Room(
            id="cloakroom",
            title="Cloakroom",
            description=(
                "Hooks for a hundred coats. Occupancy: one moth-eaten overcoat and whatever "
                "the moths have not yet unionized against. The air has opinions about mothballs. "
                "The lobby is west."
            ),
            exits={"west": Exit(dest="lobby")},
        ),
        "ticket": Room(
            id="ticket",
            title="Ticket Hall",
            description=(
                "Wicket windows stare like empty sockets. A chalkboard lists departures that "
                "ended in 1987. East, a door marked LOST PROPERTY. South, the freight dock. "
                "The night clerk's stool is still warm. You do not like that."
            ),
            exits={
                "north": Exit(dest="lobby"),
                "east": Exit(dest="lost"),
                "south": Exit(dest="dock"),
            },
        ),
        "lost": Room(
            id="lost",
            title="Lost Property",
            description=(
                "Shelves of umbrellas that outlived their owners. A leather satchel sits on "
                "the counter as if it were waiting for you specifically, which is rude. "
                "The ticket hall is west."
            ),
            exits={"west": Exit(dest="ticket")},
        ),
        "dock": Room(
            id="dock",
            title="Freight Dock",
            description=(
                "A roller door, a drain, and an iron gate to the east that looks personally "
                "offended. Beyond it, the tunnel to Platform Zero. The lock is not sorry."
            ),
            exits={
                "north": Exit(dest="ticket"),
                "east": Exit(
                    dest="tunnel",
                    locked=True,
                    lock_id="gate",
                    lock_message=(
                        "The iron gate is locked. It makes a sound like a clerk denying overtime."
                    ),
                    needs_light=True,
                ),
            },
        ),
        "tunnel": Room(
            id="tunnel",
            title="Black Tunnel",
            description=(
                "The walls sweat. Your light makes a polite circle of not-dying. "
                "Rails sleep under dust. East, a platform. West, the dock."
            ),
            exits={
                "west": Exit(dest="dock"),
                "east": Exit(dest="platform"),
            },
        ),
        "platform": Room(
            id="platform",
            title="Platform Zero",
            description=(
                "A single tram car waits with the patience of something that has already won. "
                "Its doors are shut. A ticket reader blinks a tired red. Insert something "
                "official, or grow old here. Both are valid hobbies."
            ),
            exits={"west": Exit(dest="tunnel", needs_light=True)},
        ),
    }

    items = {
        "lantern": Item(
            id="lantern",
            name="brass lantern",
            aliases=frozenset({"lantern", "lamp", "light", "brass lantern"}),
            description=(
                "A stubborn little flame behind smoked glass. Someone meant to come back "
                "for it. They did not."
            ),
            location="cloakroom",
        ),
        "key": Item(
            id="key",
            name="brass key",
            aliases=frozenset({"key", "brass key"}),
            description="Small, official, and slightly sticky with fountain regret.",
            location=HIDDEN,
            visible=False,
        ),
        "ticket": Item(
            id="ticket",
            name="punch ticket",
            aliases=frozenset({"ticket", "punch ticket", "card", "punch card"}),
            description=(
                "A last-tram punch ticket, unclipped. The date is tonight. "
                "The depot has a sense of humor."
            ),
            location=HIDDEN,
            visible=False,
        ),
        "fountain": Item(
            id="fountain",
            name="dry fountain",
            aliases=frozenset({"fountain", "basin", "coins", "coin"}),
            description=(
                "A dry fountain full of fused coins and one object that is not a coin."
            ),
            location="lobby",
            portable=False,
        ),
        "overcoat": Item(
            id="overcoat",
            name="moth-eaten overcoat",
            aliases=frozenset({"coat", "overcoat", "jacket"}),
            description=(
                "It has more holes than pockets. The pockets have more lint than hope."
            ),
            location="cloakroom",
            portable=False,
        ),
        "chalkboard": Item(
            id="chalkboard",
            name="chalkboard",
            aliases=frozenset({"board", "chalkboard", "sign", "schedule"}),
            description=(
                "LAST TRAM: PLATFORM ZERO. NO LIGHT, NO RIDE. "
                "LOST PROPERTY EATS TICKETS. DO NOT FEED THE FOUNTAIN."
            ),
            location="ticket",
            portable=False,
        ),
        "satchel": Item(
            id="satchel",
            name="leather satchel",
            aliases=frozenset({"satchel", "bag", "case", "leather satchel"}),
            description="A closed leather satchel with a tired brass clasp.",
            location="lost",
            portable=False,
        ),
        "gate": Item(
            id="gate",
            name="iron gate",
            aliases=frozenset({"gate", "iron gate", "door", "lock", "grate"}),
            description="An iron gate with a lock the size of a bad decision.",
            location="dock",
            portable=False,
        ),
        "reader": Item(
            id="reader",
            name="ticket reader",
            aliases=frozenset({"reader", "ticket reader", "slot", "tram", "car", "train"}),
            description=(
                "A ticket reader with one blinking red eye. It wants a punch ticket "
                "the way a drain wants rain."
            ),
            location="platform",
            portable=False,
        ),
    }

    return World(rooms=rooms, items=items, start_room="landing")
