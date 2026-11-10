import unittest

from dime_cli.tui.commands import parse_command


class TextualAppCommandTests(unittest.TestCase):
    def test_shortcuts_map_to_feature_commands(self):
        self.assertEqual(parse_command("list"), ("todo", ["list"]))
        self.assertEqual(parse_command("add write tests"), ("todo", ["add", "write", "tests"]))
        self.assertEqual(parse_command("start"), ("focus", ["start"]))
        self.assertEqual(parse_command("tech"), ("news", ["tech"]))
        self.assertEqual(parse_command("open 1"), ("open", ["1"]))
        self.assertEqual(parse_command("git"), ("git", []))
        self.assertEqual(parse_command("git status"), ("git", ["status"]))
        self.assertEqual(parse_command("branches"), ("git", ["branches"]))
        self.assertEqual(parse_command("prs"), ("git", ["prs"]))


if __name__ == "__main__":
    unittest.main()