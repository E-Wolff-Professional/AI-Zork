"""Game loop and command handlers for The Night Depot."""

from __future__ import annotations

from dataclasses import dataclass

from adventure.parser import Command, parse
from adventure.world import HIDDEN, INVENTORY, Item, Room, World, build_world, item_by_phrase

HELP_TEXT = """Available commands:
  LOOK / L                 Describe the room again.
  EXAMINE <thing> / X      Inspect something more closely.
  GO <dir> / N S E W       Move. NORTH, SOUTH, EAST, WEST also work.
  TAKE / GET <item>        Pick something up.
  DROP <item>              Put something down.
  INVENTORY / I            List what you are carrying.
  USE <item> [ON <thing>]  Apply an item, or unlock something.
  OPEN <thing>             Open containers, gates, and other stubborn objects.
  HELP                     This list.
  QUIT                     Leave the depot to its own devices.

Useful extras: LOOK AT, PICK UP, UNLOCK, INSERT.
The depot rewards curiosity more than speed."""

BANNER = """THE NIGHT DEPOT
A text adventure in the spirit of Zork.

You clocked out twenty years late. The night depot does not refund hours,
and it certainly does not refund people.

Type HELP if you have forgotten how to be a person with a keyboard."""

WIN_TEXT = (
    "The reader coughs. The tram doors sigh open like a concession. "
    "You step aboard. Somewhere above, a city continues without you, "
    "which is fine. You have escaped the Night Depot.\n\n"
    "*** You have won ***"
)


@dataclass
class Result:
    message: str
    won: bool = False
    quit: bool = False


class Game:
    def __init__(self, world: World | None = None) -> None:
        self.world = world or build_world()
        self.room_id = self.world.start_room
        self.won = False

    @property
    def room(self) -> Room:
        return self.world.rooms[self.room_id]

    def visible_items(self, room_id: str | None = None) -> list[Item]:
        here = room_id or self.room_id
        return [
            item
            for item in self.world.items.values()
            if item.location == here and item.visible
        ]

    def inventory_items(self) -> list[Item]:
        return [item for item in self.world.items.values() if item.location == INVENTORY]

    def has_light_for(self, dest_id: str) -> bool:
        lantern = self.world.items["lantern"]
        return lantern.location in {INVENTORY, dest_id}

    def look(self) -> str:
        room = self.room
        lines = [room.title, room.description]
        extras = [item.name for item in self.visible_items() if item.portable]
        if extras:
            if len(extras) == 1:
                lines.append(f"You can see {extras[0]} here.")
            else:
                listed = ", ".join(extras[:-1]) + f", and {extras[-1]}"
                lines.append(f"You can see {listed} here.")
        exits = ", ".join(sorted(room.exits))
        lines.append(f"Exits: {exits}.")
        return "\n".join(lines)

    def step(self, raw: str) -> Result:
        if self.won:
            return Result(message="The tram has already claimed you.", won=True)

        command = parse(raw)
        handler = {
            "empty": self._empty,
            "unknown": self._unknown,
            "look": self._look,
            "examine": self._examine,
            "go": self._go,
            "take": self._take,
            "drop": self._drop,
            "inventory": self._inventory,
            "use": self._use,
            "unlock": self._unlock,
            "open": self._open,
            "help": self._help,
            "quit": self._quit,
        }.get(command.verb)

        if handler is None:
            return Result(message="I don't understand that.")
        return handler(command)

    def _empty(self, command: Command) -> Result:
        del command
        return Result(message="Beg pardon?")

    def _unknown(self, command: Command) -> Result:
        del command
        return Result(
            message="I don't understand that. Type HELP if you are lost, which you are."
        )

    def _look(self, command: Command) -> Result:
        del command
        return Result(message=self.look())

    def _help(self, command: Command) -> Result:
        del command
        return Result(message=HELP_TEXT)

    def _quit(self, command: Command) -> Result:
        del command
        return Result(message="The depot keeps your hours. Farewell.", quit=True)

    def _inventory(self, command: Command) -> Result:
        del command
        held = self.inventory_items()
        if not held:
            return Result(message="You are empty-handed, and the depot notices.")
        names = ", ".join(item.name for item in held)
        return Result(message=f"You are carrying: {names}.")

    def _find_present(self, phrase: str) -> Item | None:
        item = item_by_phrase(self.world.items, phrase)
        if item is None:
            return None
        if item.location in {self.room_id, INVENTORY} and item.visible:
            return item
        return None

    def _reveal_key(self) -> str:
        key = self.world.items["key"]
        if key.location != HIDDEN:
            return "The fountain has already given up its only secret."
        key.location = "lobby"
        key.visible = True
        return (
            "You rake the fused coins aside. A brass key winks up at you, "
            "as if it had been waiting for a worse employee."
        )

    def _reveal_ticket(self) -> str:
        ticket = self.world.items["ticket"]
        satchel = self.world.items["satchel"]
        if ticket.location != HIDDEN:
            return "The satchel hangs open, its one useful thought already removed."
        ticket.location = "lost"
        ticket.visible = True
        satchel.description = "An open leather satchel. It looks disappointed in you."
        return (
            "The clasp yields. Inside: a punch ticket, unclipped, dated tonight. "
            "Lost property has a sense of timing."
        )

    def _examine(self, command: Command) -> Result:
        if not command.noun:
            return Result(message="Examine what?")
        if command.noun in {"room", "around", "here"}:
            return Result(message=self.look())

        item = self._find_present(command.noun)
        if item is None:
            return Result(message="You don't see that here.")

        if item.id == "fountain" and self.world.items["key"].location == HIDDEN:
            return Result(message=f"{item.description}\n{self._reveal_key()}")
        if item.id == "satchel" and self.world.items["ticket"].location == HIDDEN:
            return Result(message=f"{item.description}\n{self._reveal_ticket()}")
        if item.id == "gate":
            locked = self.room.exits["east"].locked if self.room_id == "dock" else False
            state = "It is locked." if locked else "It stands open, grudgingly."
            return Result(message=f"{item.description} {state}")
        return Result(message=item.description)

    def _take(self, command: Command) -> Result:
        if not command.noun:
            return Result(message="Take what?")
        item = self._find_present(command.noun)
        if item is None:
            hidden_key = self.world.items["key"]
            hidden_ticket = self.world.items["ticket"]
            if hidden_key.matches(command.noun) and hidden_key.location == HIDDEN:
                return Result(message="You don't see a key. Not yet.")
            if hidden_ticket.matches(command.noun) and hidden_ticket.location == HIDDEN:
                return Result(message="You don't see a ticket. Someone filed it under 'later'.")
            return Result(message="You don't see that here.")
        if item.location == INVENTORY:
            return Result(message=f"You already have the {item.name}.")
        if not item.portable:
            return Result(message=f"The {item.name} is staying. It has seniority.")
        item.location = INVENTORY
        return Result(message=f"Taken: {item.name}.")

    def _drop(self, command: Command) -> Result:
        if not command.noun:
            return Result(message="Drop what?")
        item = item_by_phrase(self.world.items, command.noun)
        if item is None or item.location != INVENTORY:
            return Result(message="You aren't carrying that.")
        item.location = self.room_id
        return Result(message=f"Dropped: {item.name}.")

    def _go(self, command: Command) -> Result:
        if not command.noun:
            return Result(message="Go where?")
        direction = command.noun
        exit_ = self.room.exits.get(direction)
        if exit_ is None:
            return Result(message="You can't go that way. The depot is small, and so are your options.")
        if exit_.locked:
            return Result(message=exit_.lock_message)
        if exit_.needs_light and not self.has_light_for(exit_.dest):
            return Result(
                message=(
                    "Darkness swallows the first step. You think better of becoming "
                    "a cautionary tale and step back."
                )
            )
        self.room_id = exit_.dest
        return Result(message=self.look())

    def _open(self, command: Command) -> Result:
        if not command.noun:
            return Result(message="Open what?")
        item = self._find_present(command.noun)
        if item is None:
            return Result(message="You don't see that here.")
        if item.id == "satchel":
            return Result(message=self._reveal_ticket())
        if item.id == "fountain":
            return Result(message=self._reveal_key())
        if item.id == "gate":
            return self._try_unlock_gate()
        if item.id == "reader":
            return Result(message="The reader does not open. It only accepts.")
        return Result(message=f"The {item.name} does not open. It has principles.")

    def _unlock(self, command: Command) -> Result:
        phrases = [part for part in (command.noun, command.target) if part]
        if not phrases:
            return Result(message="Unlock what?")
        for phrase in phrases:
            item = item_by_phrase(self.world.items, phrase)
            if item is not None and item.id == "gate":
                return self._try_unlock_gate()
            if any(word in phrase.split() for word in ("gate", "door", "lock")):
                return self._try_unlock_gate()
        return Result(message="That doesn't unlock.")

    def _use(self, command: Command) -> Result:
        phrases = [part for part in (command.noun, command.target) if part]
        if not phrases:
            return Result(message="Use what?")

        ids = []
        for phrase in phrases:
            item = self._find_present(phrase)
            if item is None:
                return Result(message="You don't see that here.")
            ids.append(item.id)

        if "key" in ids:
            if "gate" in ids or (len(ids) == 1 and self.room_id == "dock"):
                return self._try_unlock_gate()
            return Result(message="The key twitches, unimpressed. Use it on a lock.")

        if "ticket" in ids:
            if "reader" in ids or (len(ids) == 1 and self.room_id == "platform"):
                return self._insert_ticket()
            return Result(message="There's nothing here that wants a ticket. Lucky ticket.")

        if "lantern" in ids:
            return Result(message="The lantern is already doing the one job it has.")

        return Result(message="Nothing happens, which is the depot's favorite result.")

    def _try_unlock_gate(self) -> Result:
        if self.room_id != "dock":
            return Result(message="There is no gate here. Only the memory of one.")
        key = self.world.items["key"]
        if key.location != INVENTORY:
            return Result(message="The gate wants a key. You are not currently a key.")
        exit_ = self.room.exits["east"]
        if not exit_.locked:
            return Result(message="The gate is already open. It remains bitter.")
        exit_.locked = False
        return Result(
            message=(
                "The brass key turns with a sigh of someone approving a form. "
                "The iron gate swings east."
            )
        )

    def _insert_ticket(self) -> Result:
        ticket = self.world.items["ticket"]
        if ticket.location != INVENTORY:
            return Result(message="You need a punch ticket in hand, not in theory.")
        if self.room_id != "platform":
            return Result(message="There is no reader here. The ticket looks relieved.")
        ticket.location = "reader"
        self.won = True
        return Result(message=WIN_TEXT, won=True)


def main() -> None:
    game = Game()
    print(BANNER)
    print()
    print(game.look())
    while True:
        try:
            raw = input("\n> ")
        except (EOFError, KeyboardInterrupt):
            print("\nThe depot keeps your hours.")
            return
        result = game.step(raw)
        print()
        print(result.message)
        if result.quit or result.won:
            return
