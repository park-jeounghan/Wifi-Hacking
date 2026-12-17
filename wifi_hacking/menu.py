# coding: utf-8
"""The main menu: dispatch table, banner and interactive loop."""

import sys

from . import actions
from .config import GREEN, RED, RESET
from .ui import ask, run

# Menu id -> action function.
MENU = {
    "1": actions.start_monitor,
    "2": actions.stop_monitor,
    "3": actions.scan_networks,
    "4": actions.get_handshake,
    "5": actions.install_tools,
    "6": actions.crack_with_rockyou,
    "7": actions.crack_with_wordlist,
    "8": actions.crack_without_wordlist,
    "9": actions.create_wordlist,
    "10": actions.wps_attacks,
    "11": actions.scan_wps,
    "12": actions.verify_handshake,
    "13": actions.crack_with_hashcat,
    "14": actions.deauth_attack,
    "15": actions.pmkid_attack,
    "16": actions.scan_and_save,
    "17": actions.show_scan_results,
    "18": actions.generate_report,
    "19": actions.wps_pin_dictionary,
    "20": actions.guided_attack,
    "21": actions.change_mac,
    "0": actions.about,
}

EXIT_CHOICES = ("00", "exit", "quit", "q")


def banner(with_clear=True):
    if with_clear:
        from .ui import clear
        clear()
    print(GREEN + """
---------------------------------------------------------------------------------------
██╗    ██╗██╗███████╗██╗       ██████╗██████╗  █████╗  ██████╗██╗  ██╗███████╗██████╗
██║    ██║██║██╔════╝██║      ██╔════╝██╔══██╗██╔══██╗██╔════╝██║ ██╔╝██╔════╝██╔══██╗
██║ █╗ ██║██║█████╗  ██║█████╗██║     ██████╔╝███████║██║     █████╔╝ █████╗  ██████╔╝
██║███╗██║██║██╔══╝  ██║╚════╝██║     ██╔══██╗██╔══██║██║     ██╔═██╗ ██╔══╝  ██╔══██╗
╚███╔███╔╝██║██║     ██║      ╚██████╗██║  ██║██║  ██║╚██████╗██║  ██╗███████╗██║  ██╗
 ╚══╝╚══╝ ╚═╝╚═╝     ╚═╝       ╚═════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
---------------------------------------------------------------------------------------
(1)  Start monitor mode
(2)  Stop monitor mode
(3)  Scan Networks
(4)  Getting Handshake (monitor mode needed)
(5)  Install Wireless tools
(6)  Crack Handshake with rockyou.txt (handshake needed)
(7)  Crack Handshake with wordlist (handshake needed)
(8)  Crack Handshake without wordlist (handshake, essid needed)
(9)  Create wordlist
(10) WPS Networks attacks (bssid, monitor mode needed)
(11) Scan for WPS Networks
(12) Verify handshake capture (checks .cap for a valid handshake)
(13) Crack Handshake with hashcat / GPU (fast; handshake needed)
(14) Deauth attack (monitor mode, bssid needed)
(15) PMKID attack / capture (clientless; crack with menu 13)
(16) Scan networks and save to CSV (monitor mode needed)
(17) Show scan results (parse an airodump CSV, sorted by signal)
(18) Generate session report (summarise results.log)
(19) WPS PIN dictionary attack (reaver, PIN list needed)
(20) Guided attack (scan -> pick -> capture -> verify -> crack)
(21) Change MAC address (macchanger: random / set / restore)

(0)  About
(00) Exit
---------------------------------------------------------------------------------------
""" + RESET)


def run_action(choice):
    """Run a single menu action by id. Returns False if the id is unknown."""
    action = MENU.get(choice)
    if action is None:
        return False
    action()
    return True


def intro():
    """Interactive menu loop."""
    while True:
        banner()
        choice = ask("Enter your choice here : !# ")

        if choice in EXIT_CHOICES:
            print("Bye.")
            sys.exit(0)

        if not MENU.get(choice):
            print(RED + "Not found" + RESET)
            run("sleep 1")
            continue
        try:
            run_action(choice)
        except KeyboardInterrupt:
            print("\n(interrupted, returning to menu)")
            run("sleep 1")
