#!/usr/bin/env python3
"""Vibed OS — Automatic time-of-day Light/Dark theme and dynamic wallpaper switcher."""

import datetime
import shutil
import subprocess
from pathlib import Path

CONFIG = Path.home() / ".config" / "vibed-autotheme"
WALL_DIR = Path("/usr/share/wallpapers/VibedGlass/contents/images")


def run(args: list[str]) -> None:
    if shutil.which(args[0]):
        subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def pick_phase(hour: int) -> tuple[str, str]:
    if 6 <= hour < 9:
        return "dawn.svg", "VibedGlassDark"
    if 9 <= hour < 17:
        return "day.svg", "VibedGlassLight"
    if 17 <= hour < 20:
        return "sunset.svg", "VibedGlassDark"
    return "dark.svg", "VibedGlassDark"


def main() -> int:
    if CONFIG.exists() and CONFIG.read_text(encoding="utf-8").strip().lower() == "off":
        return 0
    img, scheme = pick_phase(datetime.datetime.now().hour)
    wall = WALL_DIR / img
    if not wall.exists():
        wall = WALL_DIR / ("light.svg" if "Light" in scheme else "dark.svg")
    run(["plasma-apply-colorscheme", scheme])
    run(["plasma-apply-wallpaperimage", str(wall)])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
