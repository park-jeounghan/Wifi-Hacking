# coding: utf-8
"""Shared configuration: colors, tool lists, paths and charset tables.

Values here are module-level so the CLI can override them at startup
(for example, --log changes LOG_FILE before any action runs).
"""

import os
import sys

# Make sure the banner's box-drawing characters print on any locale.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

GREEN = "\033[1;32m"
RED = "\033[1;31m"
YELLOW = "\033[1;33m"
RESET = "\033[0m"

# External command-line tools this toolkit relies on.
REQUIRED_TOOLS = [
    "aircrack-ng", "airmon-ng", "airodump-ng", "aireplay-ng",
    "crunch", "reaver", "bully", "pixiewps", "wifite",
]

# Optional tools: used by newer features, warned about only when invoked.
OPTIONAL_TOOLS = ["hashcat", "hcxpcapngtool", "hcxdumptool"]

ROCKYOU = "/usr/share/wordlists/rockyou.txt"

# Project root (parent of this package); default location for the results log.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# File where crack attempts and results are recorded. The CLI may override it.
LOG_FILE = os.path.join(PROJECT_ROOT, "results.log")

# charset number -> (label, characters) for the "crack without wordlist" menu.
CHARSETS = {
    "1":  ("Lowercase", "abcdefghijklmnopqrstuvwxyz"),
    "2":  ("Uppercase", "ABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    "3":  ("Numeric", "0123456789"),
    "4":  ("Symbols", "!#$%/=?{}[]-*:;"),
    "5":  ("Lower+Upper", "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"),
    "6":  ("Lower+Numeric", "abcdefghijklmnopqrstuvwxyz0123456789"),
    "7":  ("Upper+Numeric", "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"),
    "8":  ("Symbol+Numeric", "!#$%/=?{}[]-*:;0123456789"),
    "9":  ("Lower+Upper+Numeric",
           "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"),
    "10": ("Lower+Upper+Symbol",
           "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ!#$%/=?{}[]-*:;"),
    "11": ("Lower+Upper+Numeric+Symbol",
           "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!#$%/=?{}[]-*:;"),
    "12": ("Your own characters", None),  # asked interactively
}
