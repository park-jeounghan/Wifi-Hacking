# coding: utf-8
"""Unit tests for the wifi_hacking package.

Dependency-free (stdlib unittest). Run from the project root with:

    python -m unittest discover -s tests -v
"""

import os
import sys
import unittest
from unittest import mock

# Make the package importable when tests are run from the project root.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from wifi_hacking import config, menu, ui, cli  # noqa: E402


class TestCharsets(unittest.TestCase):
    def test_has_twelve_options(self):
        self.assertEqual(len(config.CHARSETS), 12)
        for key in map(str, range(1, 13)):
            self.assertIn(key, config.CHARSETS)

    def test_option_12_is_interactive(self):
        label, charset = config.CHARSETS["12"]
        self.assertIsNone(charset)

    def test_other_options_have_real_charsets(self):
        for key, (label, charset) in config.CHARSETS.items():
            self.assertTrue(label)
            if key != "12":
                self.assertIsInstance(charset, str)
                self.assertTrue(charset)


class TestMenu(unittest.TestCase):
    def test_expected_ids_present(self):
        for key in [str(i) for i in range(0, 14)]:
            self.assertIn(key, menu.MENU)

    def test_all_actions_callable(self):
        for action in menu.MENU.values():
            self.assertTrue(callable(action))

    def test_run_action_unknown_returns_false(self):
        self.assertFalse(menu.run_action("999"))

    def test_run_action_known_invokes_function(self):
        called = []
        with mock.patch.dict(menu.MENU, {"1": lambda: called.append(True)}):
            self.assertTrue(menu.run_action("1"))
        self.assertEqual(called, [True])

    def test_exit_choices(self):
        self.assertIn("00", menu.EXIT_CHOICES)
        self.assertIn("q", menu.EXIT_CHOICES)


class TestAskInt(unittest.TestCase):
    def test_rejects_non_numbers_then_accepts(self):
        with mock.patch("builtins.input", side_effect=["abc", "", "7"]):
            self.assertEqual(ui.ask_int("> "), 7)

    def test_enforces_bounds(self):
        # below min, above max, then a valid value
        with mock.patch("builtins.input", side_effect=["0", "99", "12"]):
            self.assertEqual(ui.ask_int("> ", minimum=1, maximum=64), 12)


class TestAskNonempty(unittest.TestCase):
    def test_skips_empty_values(self):
        with mock.patch("builtins.input", side_effect=["", "   ", "wlan0"]):
            self.assertEqual(ui.ask_nonempty("> "), "wlan0")


class TestEnsureTools(unittest.TestCase):
    def test_returns_true_when_all_present(self):
        with mock.patch("wifi_hacking.ui.shutil.which", return_value="/usr/bin/x"):
            self.assertTrue(ui.ensure_tools("aircrack-ng"))

    def test_returns_false_and_warns_when_missing(self):
        with mock.patch("wifi_hacking.ui.shutil.which", return_value=None), \
                mock.patch("wifi_hacking.ui.pause"):
            self.assertFalse(ui.ensure_tools("hashcat"))


class TestCheckDependencies(unittest.TestCase):
    def test_reports_missing(self):
        with mock.patch("wifi_hacking.ui.shutil.which", return_value=None):
            missing = ui.check_dependencies()
        self.assertEqual(missing, config.REQUIRED_TOOLS)

    def test_reports_none_missing(self):
        with mock.patch("wifi_hacking.ui.shutil.which", return_value="/usr/bin/x"):
            self.assertEqual(ui.check_dependencies(), [])


class TestLogResult(unittest.TestCase):
    def test_writes_timestamped_line(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            logpath = os.path.join(tmp, "results.log")
            with mock.patch.object(config, "LOG_FILE", logpath):
                ui.log_result("hello world")
                ui.log_result("second line")
            with open(logpath, encoding="utf-8") as fh:
                content = fh.read()
        self.assertEqual(content.count("\n"), 2)
        self.assertIn("hello world", content)
        self.assertIn("second line", content)
        self.assertRegex(content, r"\[\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\]")


class TestCliParser(unittest.TestCase):
    def test_defaults(self):
        args = cli.build_parser().parse_args([])
        self.assertFalse(args.check)
        self.assertIsNone(args.menu)
        self.assertIsNone(args.log)
        self.assertFalse(args.no_root_check)

    def test_menu_and_log(self):
        args = cli.build_parser().parse_args(["-m", "13", "--log", "/tmp/x.log"])
        self.assertEqual(args.menu, "13")
        self.assertEqual(args.log, "/tmp/x.log")

    def test_check_and_no_root(self):
        args = cli.build_parser().parse_args(["--check", "--no-root-check"])
        self.assertTrue(args.check)
        self.assertTrue(args.no_root_check)

    def test_version_exits(self):
        with self.assertRaises(SystemExit):
            cli.build_parser().parse_args(["--version"])


class TestCliMain(unittest.TestCase):
    def test_check_exits_nonzero_when_missing(self):
        with mock.patch("wifi_hacking.ui.shutil.which", return_value=None):
            with self.assertRaises(SystemExit) as ctx:
                cli.main(["--check"])
        self.assertEqual(ctx.exception.code, 1)

    def test_check_exits_zero_when_present(self):
        with mock.patch("wifi_hacking.ui.shutil.which", return_value="/usr/bin/x"):
            with self.assertRaises(SystemExit) as ctx:
                cli.main(["--check"])
        self.assertEqual(ctx.exception.code, 0)

    def test_unknown_menu_exits_two(self):
        with self.assertRaises(SystemExit) as ctx:
            cli.main(["--menu", "999", "--no-root-check"])
        self.assertEqual(ctx.exception.code, 2)

    def test_menu_runs_single_action(self):
        marker = []
        with mock.patch.dict(menu.MENU, {"1": lambda: marker.append(True)}):
            cli.main(["--menu", "1", "--no-root-check"])
        self.assertEqual(marker, [True])

    def test_log_override_sets_config(self):
        with mock.patch.dict(menu.MENU, {"1": lambda: None}):
            cli.main(["--menu", "1", "--log", "/tmp/override.log",
                      "--no-root-check"])
        self.assertEqual(config.LOG_FILE, "/tmp/override.log")


if __name__ == "__main__":
    unittest.main()
