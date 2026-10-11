import unittest
from unittest.mock import patch

from dime_cli.main import build_parser, main


class MainEntryPointTests(unittest.TestCase):
    def test_no_args_launches_textual_app(self):
        with patch("dime_cli.main.run_textual_app") as run_textual_app:
            main([])

        run_textual_app.assert_called_once_with()

    def test_root_help_includes_examples_and_app_hint(self):
        help_text = build_parser().format_help()

        self.assertIn("Open the full-screen Textual app", help_text)
        self.assertIn("Examples:", help_text)
        self.assertIn("dime todo add Buy groceries", help_text)


if __name__ == "__main__":
    unittest.main()