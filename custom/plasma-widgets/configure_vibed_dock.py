#!/usr/bin/env python3

import json
import re
import sys
from pathlib import Path


TOKEN_PATTERN = re.compile(r"@@[A-Z_]+@@")


def render(template_path, output_path, values):
    template = Path(template_path).read_text(encoding="utf-8")
    for token, value in values.items():
        template = template.replace(f"@@{token}@@", str(value))
    unresolved = TOKEN_PATTERN.search(template)
    if unresolved:
        raise ValueError(f"Unresolved dock template token: {unresolved.group(0)}")
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(template, encoding="utf-8")


def main(argv):
    if len(argv) != 6:
        raise SystemExit(
            "usage: configure_vibed_dock.py THEME CONFIG_TEMPLATE "
            "LAYOUT_TEMPLATE CONFIG_OUTPUT LAYOUT_OUTPUT"
        )

    theme = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    dock = theme["dock"]
    values = {
        "MENU_BAR_HEIGHT": theme["menuBar"]["height"],
        "DOCK_PANEL_HEIGHT": dock["panelHeight"],
        "DOCK_BOTTOM_OFFSET": dock["bottomOffset"],
        "DOCK_ICON_SIZE": dock["iconSize"],
        "DOCK_ICON_GAP": dock["iconGap"],
        "DOCK_MAGNIFICATION": dock["magnification"],
        "REDUCE_MOTION": str(theme["motion"]["reduceMotion"]).lower(),
    }

    render(argv[2], argv[4], values)
    render(argv[3], argv[5], values)


if __name__ == "__main__":
    main(sys.argv)
