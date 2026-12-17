# coding: utf-8
"""Input/output helpers shared by all menu actions."""

import os
import shutil
from datetime import datetime

from . import config
from .config import GREEN, RED, YELLOW, RESET


def clear():
    os.system("clear")


def run(command):
    """Run a shell command, returning its exit status."""
    return os.system(command)


def ask(prompt):
    """Prompt for a line of input, stripped."""
    return input(prompt).strip()


def ask_int(prompt, minimum=None, maximum=None):
    """Prompt until the user enters a valid integer within optional bounds."""
    while True:
        raw = ask(prompt)
        try:
            value = int(raw)
        except ValueError:
            print(RED + "Please enter a number." + RESET)
            continue
        if minimum is not None and value < minimum:
            print(RED + "Value too small (min %d)." % minimum + RESET)
            continue
        if maximum is not None and value > maximum:
            print(RED + "Value too large (max %d)." % maximum + RESET)
            continue
        return value


def ask_nonempty(prompt):
    """Prompt until the user enters a non-empty value."""
    while True:
        value = ask(prompt)
        if value:
            return value
        print(RED + "This value cannot be empty." + RESET)


def pause(message="\nPress Enter to continue..."):
    try:
        input(message)
    except EOFError:
        pass


def check_dependencies():
    """Report which required external tools are missing."""
    missing = [t for t in config.REQUIRED_TOOLS if shutil.which(t) is None]
    if missing:
        print(YELLOW + "\n[!] Missing tools: " + ", ".join(missing) + RESET)
        print("    Install them via menu 5 (Install Wireless tools) "
              "or your package manager.")
    else:
        print(GREEN + "\n[+] All required tools are installed." + RESET)
    return missing


def log_result(message):
    """Append a timestamped line to the results log (config.LOG_FILE)."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    try:
        with open(config.LOG_FILE, "a", encoding="utf-8") as fh:
            fh.write("[%s] %s\n" % (stamp, message))
    except OSError as exc:
        print(YELLOW + "[!] Could not write log: %s" % exc + RESET)


def ensure_tools(*names):
    """Return True if all named tools exist, else warn and return False."""
    missing = [n for n in names if shutil.which(n) is None]
    if missing:
        print(RED + "[!] Required tool(s) not found: "
              + ", ".join(missing) + RESET)
        print("    Install them first (e.g. apt-get install "
              + " ".join(missing) + ").")
        pause()
        return False
    return True


def require_root():
    """Warn if not running as root; most operations need it."""
    if hasattr(os, "geteuid") and os.geteuid() != 0:
        print(YELLOW + "[!] Warning: not running as root. "
              "Most features need sudo/root." + RESET)
