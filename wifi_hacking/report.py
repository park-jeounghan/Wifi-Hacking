# coding: utf-8
"""Pure parsing/aggregation helpers (no I/O, no external tools).

Kept separate from actions.py so they can be unit-tested directly.
"""

import csv
import io
import re

_MAC_RE = re.compile(r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")


def is_valid_mac(value):
    """Return True if value looks like aa:bb:cc:dd:ee:ff."""
    return bool(_MAC_RE.match(value.strip()))


def parse_airodump_csv(text):
    """Parse an airodump-ng CSV dump into a list of access-point dicts.

    airodump CSV has two sections separated by a blank line: the access
    points first, then the associated stations/clients. Only the access
    points are returned, each as a dict with keys:
    bssid, channel, privacy, power, essid.
    """
    aps = []
    reader = csv.reader(io.StringIO(text))
    for row in reader:
        if not row:
            continue
        first = row[0].strip()
        # Stop at the client section header.
        if first == "Station MAC":
            break
        # Skip the AP header row.
        if first == "BSSID":
            continue
        # A valid AP row has at least 14 columns (through ESSID).
        if len(row) < 14:
            continue
        aps.append({
            "bssid": first,
            "channel": row[3].strip(),
            "privacy": row[5].strip(),
            "power": _to_int(row[8].strip()),
            "essid": row[13].strip(),
        })
    return aps


def _to_int(value):
    try:
        return int(value)
    except (ValueError, TypeError):
        return 0


def sort_by_power(aps):
    """Return APs sorted by signal strength, strongest first.

    airodump reports power as a negative dBm (closer to 0 = stronger); a
    value of -1 means "unknown" and is pushed to the bottom.
    """
    def key(ap):
        pwr = ap["power"]
        return (pwr == -1, -pwr)
    return sorted(aps, key=key)


def format_ap_table(aps):
    """Render a list of AP dicts as a fixed-width text table."""
    header = "%-19s %3s %-10s %4s  %s" % (
        "BSSID", "CH", "ENC", "PWR", "ESSID")
    lines = [header, "-" * len(header)]
    for ap in aps:
        essid = ap["essid"] or "<hidden>"
        lines.append("%-19s %3s %-10s %4s  %s" % (
            ap["bssid"], ap["channel"], ap["privacy"],
            ap["power"], essid))
    if not aps:
        lines.append("(no access points found)")
    return "\n".join(lines)


# Categories recognised in the results log, matched by substring.
_LOG_CATEGORIES = [
    ("cracked", "CRACKED"),
    ("handshake_ok", "Handshake verified OK"),
    ("handshake_missing", "Handshake MISSING"),
    ("pmkid", "PMKID"),
    ("deauth", "deauth"),
    ("scan", "scan saved"),
    ("crack_attempt", "attempt on"),
]


def parse_pin_list(text):
    """Parse a WPS PIN list: one PIN per line, '#' comments and blanks ignored.

    Keeps only all-digit tokens (typical WPS PINs are 4, 7 or 8 digits) and
    drops duplicates while preserving order.
    """
    pins = []
    seen = set()
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or not line.isdigit():
            continue
        if line not in seen:
            seen.add(line)
            pins.append(line)
    return pins


def summarize_log(lines):
    """Aggregate results.log lines into counts and the cracked entries.

    Returns a dict: {"counts": {category: n, ...}, "cracked": [line, ...],
    "total": n}. Each line is counted under the first category it matches.
    """
    counts = {name: 0 for name, _ in _LOG_CATEGORIES}
    cracked = []
    total = 0
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        total += 1
        for name, needle in _LOG_CATEGORIES:
            if needle in line:
                counts[name] += 1
                if name == "cracked":
                    cracked.append(line)
                break
    return {"counts": counts, "cracked": cracked, "total": total}


def format_report(summary):
    """Render a summarize_log() result as a human-readable report."""
    c = summary["counts"]
    lines = [
        "===== Wifi-Hacking session report =====",
        "Total logged events : %d" % summary["total"],
        "",
        "Crack attempts       : %d" % c["crack_attempt"],
        "Passwords cracked    : %d" % c["cracked"],
        "Handshakes verified  : %d" % c["handshake_ok"],
        "Handshakes missing   : %d" % c["handshake_missing"],
        "PMKID captures       : %d" % c["pmkid"],
        "Deauth runs          : %d" % c["deauth"],
        "Scans saved          : %d" % c["scan"],
    ]
    if summary["cracked"]:
        lines.append("")
        lines.append("Cracked:")
        for entry in summary["cracked"]:
            lines.append("  - %s" % entry)
    lines.append("=======================================")
    return "\n".join(lines)
