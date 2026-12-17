#!/usr/bin/env python3
# coding: utf-8
"""
Wifi-Hacking.py - backward-compatible launcher.

The toolkit now lives in the `wifi_hacking` package. This shim keeps the
documented `python3 Wifi-Hacking.py` command working and forwards any
command-line arguments to the package CLI.

For authorized penetration testing and educational use only.
Use it only on networks you own or are explicitly authorized to test.
"""

import os
import sys

# Make sure the package is importable when run from any directory.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from wifi_hacking.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
