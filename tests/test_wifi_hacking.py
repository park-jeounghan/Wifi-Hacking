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

from wifi_hacking import config, menu, ui, cli, report  # noqa: E402


SAMPLE_CSV = """\
BSSID, First time seen, Last time seen, channel, Speed, Privacy, Cipher, Authentication, Power, # beacons, # IV, LAN IP, ID-length, ESSID, Key
AA:BB:CC:DD:EE:01, 2024-01-01 00:00:00, 2024-01-01 00:01:00, 6, 130, WPA2, CCMP, PSK, -40, 100, 0, 0.0.0.0, 7, HomeNet,
AA:BB:CC:DD:EE:02, 2024-01-01 00:00:00, 2024-01-01 00:01:00, 11, 130, WPA2, CCMP, PSK, -70, 50, 0, 0.0.0.0, 0, ,
AA:BB:CC:DD:EE:03, 2024-01-01 00:00:00, 2024-01-01 00:01:00, 1, 130, OPN, , , -1, 10, 0, 0.0.0.0, 5, Guest,

Station MAC, First time seen, Last time seen, Power, # packets, BSSID, Probed ESSIDs
11:22:33:44:55:66, 2024-01-01 00:00:00, 2024-01-01 00:01:00, -50, 20, AA:BB:CC:DD:EE:01,
"""


class TestAirodumpCsv(unittest.TestCase):
    def test_parses_only_access_points(self):
        aps = report.parse_airodump_csv(SAMPLE_CSV)
        self.assertEqual(len(aps), 3)
        self.assertEqual(aps[0]["bssid"], "AA:BB:CC:DD:EE:01")
        self.assertEqual(aps[0]["essid"], "HomeNet")
        self.assertEqual(aps[0]["power"], -40)
        self.assertEqual(aps[0]["channel"], "6")

    def test_sort_by_power_strongest_first_unknown_last(self):
        aps = report.sort_by_power(report.parse_airodump_csv(SAMPLE_CSV))
        powers = [ap["power"] for ap in aps]
        # -40 (strongest), -70, then -1 (unknown) pushed to the bottom.
        self.assertEqual(powers, [-40, -70, -1])

    def test_format_table_contains_essids(self):
        aps = report.parse_airodump_csv(SAMPLE_CSV)
        table = report.format_ap_table(aps)
        self.assertIn("HomeNet", table)
        self.assertIn("<hidden>", table)  # empty ESSID rendered as hidden

    def test_empty_input(self):
        self.assertEqual(report.parse_airodump_csv(""), [])
        self.assertIn("no access points", report.format_ap_table([]))


class TestPinList(unittest.TestCase):
    def test_parses_digits_only(self):
        text = "12345670\n# comment\n\nabcd\n7654321\n1234  trailing\n"
        self.assertEqual(
            report.parse_pin_list(text), ["12345670", "7654321"])

    def test_strips_inline_comments_and_dedupes(self):
        text = "11111111 # default\n11111111\n22222222\n"
        self.assertEqual(
            report.parse_pin_list(text), ["11111111", "22222222"])

    def test_empty(self):
        self.assertEqual(report.parse_pin_list(""), [])


class TestMacValidation(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(report.is_valid_mac("aa:bb:cc:dd:ee:ff"))
        self.assertTrue(report.is_valid_mac("00:11:22:33:44:55"))
        self.assertTrue(report.is_valid_mac("  AA:BB:CC:DD:EE:FF  "))

    def test_invalid(self):
        for bad in ["aabbccddeeff", "aa:bb:cc:dd:ee", "gg:bb:cc:dd:ee:ff",
                    "aa-bb-cc-dd-ee-ff", "", "aa:bb:cc:dd:ee:ff:00"]:
            self.assertFalse(report.is_valid_mac(bad), bad)


class TestLogSummary(unittest.TestCase):
    LINES = [
        "[2024-01-01 00:00:00] aircrack wordlist attempt on a.cap (wordlist w)",
        "[2024-01-01 00:00:01] hashcat CRACKED b.cap -> secret123",
        "[2024-01-01 00:00:02] Handshake verified OK in c.cap",
        "[2024-01-01 00:00:03] Handshake MISSING in d.cap",
        "[2024-01-01 00:00:04] PMKID capture to e.pcapng (bssid=all)",
        "[2024-01-01 00:00:05] deauth on FF (client=broadcast, count=0)",
        "[2024-01-01 00:00:06] scan saved with prefix scan",
        "",
    ]

    def test_counts_each_category_once(self):
        s = report.summarize_log(self.LINES)
        c = s["counts"]
        self.assertEqual(s["total"], 7)  # blank line ignored
        self.assertEqual(c["crack_attempt"], 1)
        self.assertEqual(c["cracked"], 1)
        self.assertEqual(c["handshake_ok"], 1)
        self.assertEqual(c["handshake_missing"], 1)
        self.assertEqual(c["pmkid"], 1)
        self.assertEqual(c["deauth"], 1)
        self.assertEqual(c["scan"], 1)

    def test_cracked_entries_collected(self):
        s = report.summarize_log(self.LINES)
        self.assertEqual(len(s["cracked"]), 1)
        self.assertIn("secret123", s["cracked"][0])

    def test_format_report_renders_numbers(self):
        text = report.format_report(report.summarize_log(self.LINES))
        self.assertIn("Passwords cracked    : 1", text)
        self.assertIn("secret123", text)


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
        for key in [str(i) for i in range(0, 22)]:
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
