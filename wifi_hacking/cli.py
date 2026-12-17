# coding: utf-8
"""Command-line entry point: argument parsing and startup."""

import argparse
import sys

from . import __version__, config
from .config import RED, RESET
from .ui import check_dependencies, pause, require_root


def build_parser():
    parser = argparse.ArgumentParser(
        prog="wifi-hacking",
        description="WiFi penetration-testing toolkit (menu-driven wrapper "
                    "around aircrack-ng, reaver, bully, crunch, hashcat, ...). "
                    "For authorized testing and educational use only.",
    )
    parser.add_argument(
        "--version", action="version",
        version="wifi-hacking %s" % __version__,
    )
    parser.add_argument(
        "--check", action="store_true",
        help="check that required tools are installed, then exit",
    )
    parser.add_argument(
        "-m", "--menu", metavar="ID",
        help="run a single menu item (e.g. 12) then exit, "
             "instead of showing the interactive menu",
    )
    parser.add_argument(
        "--log", metavar="PATH",
        help="write the results log to PATH (default: %s)" % config.LOG_FILE,
    )
    parser.add_argument(
        "--no-root-check", action="store_true",
        help="skip the root-privilege warning at startup",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.log:
        config.LOG_FILE = args.log

    # Imported here so --log is applied before actions capture config values.
    from . import menu

    if args.check:
        missing = check_dependencies()
        sys.exit(1 if missing else 0)

    if not args.no_root_check:
        require_root()

    if args.menu:
        if not menu.run_action(args.menu):
            print(RED + "Unknown menu id: %s" % args.menu + RESET)
            sys.exit(2)
        return

    check_dependencies()
    pause("\nPress Enter to open the menu...")
    try:
        menu.intro()
    except KeyboardInterrupt:
        print("\nBye.")
        sys.exit(0)


if __name__ == "__main__":
    main()
