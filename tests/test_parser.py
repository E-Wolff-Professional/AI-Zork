import unittest

from adventure.parser import parse


class ParserTests(unittest.TestCase):
    def test_empty_input(self) -> None:
        command = parse("   ")
        self.assertEqual(command.verb, "empty")

    def test_look_and_examine_synonyms(self) -> None:
        self.assertEqual(parse("look").verb, "look")
        self.assertEqual(parse("l").verb, "look")
        self.assertEqual(parse("examine fountain").noun, "fountain")
        self.assertEqual(parse("x fountain").verb, "examine")
        self.assertEqual(parse("look at the fountain").verb, "examine")
        self.assertEqual(parse("look at the fountain").noun, "fountain")
        self.assertEqual(parse("look in satchel").verb, "examine")
        self.assertEqual(parse("look in satchel").noun, "satchel")
        self.assertEqual(parse("read chalkboard").verb, "examine")

    def test_directions(self) -> None:
        self.assertEqual(parse("n").verb, "go")
        self.assertEqual(parse("n").noun, "north")
        self.assertEqual(parse("go south").noun, "south")
        self.assertEqual(parse("walk e").noun, "east")
        self.assertEqual(parse("WEST").noun, "west")

    def test_take_and_drop(self) -> None:
        take = parse("pick up the lantern")
        self.assertEqual(take.verb, "take")
        self.assertEqual(take.noun, "lantern")
        drop = parse("put down key")
        self.assertEqual(drop.verb, "drop")
        self.assertEqual(drop.noun, "key")
        self.assertEqual(parse("get brass key").noun, "brass key")

    def test_use_with_prepositions(self) -> None:
        use_on = parse("use key on gate")
        self.assertEqual(use_on.verb, "use")
        self.assertEqual(use_on.noun, "key")
        self.assertEqual(use_on.target, "gate")

        use_with = parse("unlock the iron gate with the brass key")
        self.assertEqual(use_with.verb, "unlock")
        self.assertEqual(use_with.noun, "iron gate")
        self.assertEqual(use_with.target, "brass key")

        insert = parse("insert ticket in reader")
        self.assertEqual(insert.verb, "use")
        self.assertEqual(insert.noun, "ticket")
        self.assertEqual(insert.target, "reader")

    def test_inventory_help_quit(self) -> None:
        self.assertEqual(parse("i").verb, "inventory")
        self.assertEqual(parse("help").verb, "help")
        self.assertEqual(parse("?").verb, "help")
        self.assertEqual(parse("q").verb, "quit")
        self.assertEqual(parse("exit").verb, "quit")

    def test_unknown_verb(self) -> None:
        command = parse("fly away")
        self.assertEqual(command.verb, "unknown")


if __name__ == "__main__":
    unittest.main()
