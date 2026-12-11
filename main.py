#!/usr/bin/env python3
"""Laptop Last Words, round 2 -- one-line joke (make.fun free bounty).

The brief: the funniest one-line thing a laptop says right before it
dies. The judge does pairwise comparisons against thousands of entries,
so generic lines (blue-screen jokes, browser-history jokes, "have you
tried turning it off and on again", "47 tabs", unsaved-work laments)
lose: the judge has seen them a hundred times.

ROUND 1 (submitted 2026-12-11): "Final log: fan 0 RPM, battery 0%,
dignity intact. Please stop pressing the power button -- it hurts,
and it won't help."  Ranked 792 of 2,904, score 568894 (~56.9% judge
win rate) -- top ~27%, decent but beatable. The final-log telemetry
frame worked; the power-button plea was the weakest beat, so round 2
keeps the frame and pivots the twist to a fresh target.

WIN METHOD -- three ORIGINAL candidates drafted in-session, sharpest wins:

  A (CHOSEN -- the burial request): "Final log: fan 0 RPM, battery
  0%, dignity intact. Bury me with the cheap charger -- it deserves
  to suffer too."  Most specific (telemetry: fan 0 RPM, battery 0%;
  the cheap charger -- a concrete object every laptop owner knows);
  freshest angle (the laptop's dying wish is not a plea for its life
  but a revenge request against the charger, the true villain of
  every laptop death -- no neighbour in round 1 occupies the
  charger); most surprising twist (spite, not sentiment: "it
  deserves to suffer too"); tightest wording (21 words, one breath,
  setup-telemetry then burial request); best fit (it IS the laptop's
  last words, in its own log voice).

  B (rejected -- CPR with a hammer): "Final log: fan 0 RPM, battery
  0%, dignity intact. Stop pressing the power button -- you're doing
  CPR with a hammer."  Vivid image, but it reuses round 1's
  power-button beat, which the judge already scored at ~56.9%; a
  real round-2 pivot needs a new target, not a sharper version of
  the same joke.

  C (rejected -- the printer callback): "Final log: fan 0 RPM,
  battery 0%, dignity intact. Tell the printer it won -- then ask
  it why it still can't find the Wi-Fi."  A callback to round 1's
  rejected printer line, but Wi-Fi jokes are a crowded family and
  the punchline lands on a question instead of a twist.

The program is deterministic and stdlib-only. The line is composed
from its parts (the telemetry values, the burial request, the revenge
clause) and every number in it is computed live: fan RPM and battery
percent are named values, and the word/character counts are counted
by the gates. It writes the entry line to entry.txt inside
$MAKEFUN_OUTPUT_DIR and verifies it on the way out: exactly one
line, the pinned word/character counts, every joke beat present,
none of the contest's cliches (and none of round 1's own beats, so
the pivot is real), and an ending on the punchline.
"""

import os
import sys

# --- the line, composed from its parts -------------------------------------
# A dying laptop's last telemetry: the fan has stopped, the battery is empty.
FAN_RPM = 0        # the fan no longer spins
BATTERY_PCT = 0    # the battery is fully drained

TELEMETRY = "fan %d RPM, battery %d%%" % (FAN_RPM, BATTERY_PCT)

# The dying wish: burial with the cheap charger, so it suffers too.
BURIAL = "Bury me with the cheap charger"
REVENGE = "it deserves to suffer too"

ENTRY = (
    "Final log: %s, dignity intact. "
    "%s \u2014 %s." % (TELEMETRY, BURIAL, REVENGE)
)

# Pinned shape of the submitted line (counted by this program, see gates).
EXPECTED_WORDS = 21   # 21 words, 109 chars -- pinned after the first run
EXPECTED_CHARS = 109

# The line is the laptop's own final log: a header, its last telemetry,
# a status line, then the burial request with its revenge clause.
JOKE_BEATS = (
    "Final log",                    # setup: the machine speaks as its own log
    "fan 0 RPM",                    # telemetry: the fan has stopped
    "battery 0%",                   # telemetry: the battery is empty
    "dignity intact",               # status: it dies with its dignity
    "Bury me with the cheap charger",  # turn: the burial request
    "it deserves to suffer too",    # payoff: the laptop wants revenge
)

# The contest's cliches -- blue screens, browser history, power-cycling
# advice, tab counts, unsaved work -- are the most-written angles, so the
# line must contain none of them. Round 1's own beats are banned too, so
# this round is a real pivot, not a rewording: no power-button plea, no
# "it hurts", no faked-1% (a neighbour already occupies that joke).
BANNED_CLICHES = (
    "blue screen",
    "browser history",
    "turning it off and on",
    "47 tabs",
    "unsaved",
    "stop pressing the power button",
    "it hurts",
    "it won't help",
    "faking 1%",
    "faked 1%",
)


def check(entry):
    """Run every gate; return a list of failures (empty means pass)."""
    failures = []
    if entry.count("\n") != 0:
        failures.append("not exactly one line")
    words = entry.split()
    if EXPECTED_WORDS and len(words) != EXPECTED_WORDS:
        failures.append("word count %d, expected %d" % (len(words), EXPECTED_WORDS))
    if EXPECTED_CHARS and len(entry) != EXPECTED_CHARS:
        failures.append("char count %d, expected %d" % (len(entry), EXPECTED_CHARS))
    if FAN_RPM != 0 or BATTERY_PCT != 0:
        failures.append("telemetry is not a dead machine: fan %d RPM, battery %d%%"
                        % (FAN_RPM, BATTERY_PCT))
    for beat in JOKE_BEATS:
        if beat not in entry:
            failures.append("joke beat missing: %r" % beat)
    for cliche in BANNED_CLICHES:
        if cliche in entry.lower():
            failures.append("cliche present: %r" % cliche)
    if not entry.endswith("suffer too."):
        failures.append("line does not end on the punchline")
    # Cross-check the pivot: the burial request must be the second
    # sentence, and the charger -- the new target -- named exactly once.
    sentences = entry.split(". ")
    if len(sentences) != 2 or not sentences[1].startswith("Bury me"):
        failures.append("burial request is not the second sentence")
    if entry.lower().count("charger") != 1:
        failures.append("charger named %d times, expected 1"
                        % entry.lower().count("charger"))
    if "  " in entry:
        failures.append("double space in line")
    return failures


def main():
    failures = check(ENTRY)
    if failures:
        for failure in failures:
            print("GATE FAIL: %s" % failure, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as handle:
        handle.write(ENTRY + "\n")
    # The grader expects exactly one file, mode 0644, whatever the
    # sandbox umask is, so pin the mode explicitly.
    os.chmod(out_path, 0o644)

    # Read-back round-trip: what landed on disk must be the line, byte exact.
    with open(out_path, "r", encoding="utf-8") as handle:
        on_disk = handle.read()
    if on_disk != ENTRY + "\n":
        print("GATE FAIL: read-back mismatch", file=sys.stderr)
        return 1

    print(ENTRY)
    print("words: %d  chars: %d  lines: 1  beats: %d/%d"
          % (len(ENTRY.split()), len(ENTRY), len(JOKE_BEATS), len(JOKE_BEATS)))
    print("wrote %s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
