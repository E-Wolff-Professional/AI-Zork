import unittest

from adventure.game import Game


class SmokePathTests(unittest.TestCase):
    def setUp(self) -> None:
        self.game = Game()

    def step(self, line: str) -> str:
        return self.game.step(line).message

    def test_starts_on_the_landing_and_can_move(self) -> None:
        look = self.game.look()
        self.assertIn("Service Landing", look)
        lobby = self.step("south")
        self.assertIn("Marble Lobby", lobby)
        self.assertIn("Exits:", lobby)

    def test_take_inventory_and_drop(self) -> None:
        self.step("s")
        self.step("e")
        taken = self.step("take lantern")
        self.assertIn("Taken", taken)
        inv = self.step("inventory")
        self.assertIn("lantern", inv)
        self.step("drop lantern")
        self.assertIn("lantern", self.step("look").lower())
        self.assertIn("empty-handed", self.step("i"))

    def test_hidden_key_and_locked_gate(self) -> None:
        self.step("s")
        before = self.step("take key")
        self.assertIn("don't see", before.lower())
        examine = self.step("examine fountain")
        self.assertIn("brass key", examine.lower())
        self.assertIn("Taken", self.step("take key"))

        self.step("s")
        self.step("s")
        locked = self.step("east")
        self.assertIn("locked", locked.lower())
        self.assertEqual(self.game.room_id, "dock")

        unlocked = self.step("use key on gate")
        self.assertIn("swings east", unlocked.lower())
        self.assertFalse(self.game.room.exits["east"].locked)

    def test_dark_tunnel_requires_lantern(self) -> None:
        self.step("s")
        self.step("examine fountain")
        self.step("take key")
        self.step("s")
        self.step("s")
        self.step("unlock gate")
        dark = self.step("e")
        self.assertIn("Darkness", dark)
        self.assertEqual(self.game.room_id, "dock")

        self.step("n")
        self.step("n")
        self.step("e")
        self.step("take lantern")
        self.step("w")
        self.step("s")
        self.step("s")
        tunnel = self.step("e")
        self.assertIn("Black Tunnel", tunnel)
        self.assertEqual(self.game.room_id, "tunnel")

    def test_winning_path(self) -> None:
        script = [
            "s",
            "examine fountain",
            "take key",
            "e",
            "take lantern",
            "w",
            "s",
            "read chalkboard",
            "e",
            "open satchel",
            "take ticket",
            "w",
            "s",
            "use key on gate",
            "e",
            "e",
            "insert ticket in reader",
        ]
        result = None
        for line in script:
            result = self.game.step(line)
        assert result is not None
        self.assertTrue(result.won)
        self.assertIn("You have won", result.message)
        self.assertIn("Platform Zero", self.game.room.title)

    def test_help_and_quit(self) -> None:
        help_text = self.step("help")
        self.assertIn("LOOK", help_text)
        self.assertIn("QUIT", help_text)
        quit_result = self.game.step("quit")
        self.assertTrue(quit_result.quit)


if __name__ == "__main__":
    unittest.main()
