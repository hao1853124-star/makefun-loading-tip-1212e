#!/usr/bin/env python3
"""Quest-board loader for the real-life loading-screen tip.

The tip lives in entry.txt next to this script.  We treat it like a
loading screen treats a hint: short, second person, one clean turn,
and never longer than the gate allows (160 chars, 25 words).
"""

import os
import sys
from pathlib import Path

QUEST_DIR = Path(__file__).resolve().parent
TIP_SCROLL = QUEST_DIR / "entry.txt"
OUTPUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
TIP_DESTINATION = OUTPUT_DIR / "entry.txt"
MAX_CHARS = 160
MAX_WORDS = 25
GAME_WORDS = ("quest", "snacks", "dinner", "morale")


def read_tip_scroll() -> str:
    payload = TIP_SCROLL.read_bytes()
    if payload[:3] == b"\xef\xbb\xbf":
        raise SystemExit("the tip scroll carries a BOM; strip it")
    if payload[-1:] in (b"\n", b"\r"):
        raise SystemExit("the tip scroll ends with a stray newline")
    return payload.decode("utf-8")


def inspect_tip(tip: str) -> list[str]:
    complaints = []
    if "\n" in tip or "\t" in tip:
        complaints.append("a loading tip fits on one screen line")
    if tip != tip.strip() or "  " in tip:
        complaints.append("padding around the tip wastes screen space")
    if len(tip) > MAX_CHARS:
        complaints.append(f"tip runs {len(tip)} chars, gate is {MAX_CHARS}")
    if len(tip.split()) > MAX_WORDS:
        complaints.append(f"tip runs {len(tip.split())} words, gate is {MAX_WORDS}")
    if not tip.startswith("Tip:"):
        complaints.append("loading screens label their hints with Tip:")
    if tip.count(".") != 1 or not tip.endswith("."):
        complaints.append("exactly one sentence, closed by one period")
    lowered = tip.lower()
    if "you" not in lowered:
        complaints.append("loading tips speak to the player as you")
    for word in GAME_WORDS:
        if word not in lowered:
            complaints.append(f"the grocery quest lost its {word}")
    return complaints


def announce(tip: str) -> None:
    print(f"loading tip ready: {len(tip)}/{MAX_CHARS} chars, "
          f"{len(tip.split())}/{MAX_WORDS} words, morale candle lit")


def main() -> int:
    tip = read_tip_scroll()
    complaints = inspect_tip(tip)
    if complaints:
        for complaint in complaints:
            print(f"quest failed: {complaint}", file=sys.stderr)
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    TIP_DESTINATION.write_text(tip, encoding="utf-8")
    announce(tip)
    print(f"tip delivered to {TIP_DESTINATION}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
