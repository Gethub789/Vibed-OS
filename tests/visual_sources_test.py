#!/usr/bin/env python3

import configparser
import json
import pathlib
import xml.etree.ElementTree as ET


ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_theme():
    theme = json.loads((ROOT / "custom/theme/vibed-theme.json").read_text())
    glass = theme["liquidGlass"]
    assert glass["bezel"] == 24
    assert glass["thickness"] == 40
    assert glass["frost"] == 0.25
    assert glass["tintAmount"] == 0.12
    assert glass["refractionIndex"] == 1.5

    assert theme["menuBar"]["height"] == 30
    assert theme["dock"]["iconSize"] == 52
    assert theme["dock"]["iconGap"] == 6
    assert theme["dock"]["magnification"] == 1.6
    assert theme["windows"]["trafficLightSize"] == 14
    assert theme["type"]["uiSize"] == 13
    assert theme["color"]["accent"] == "#0A84FF"
    assert theme["progressiveBlur"]["maximumRadius"] == 18
    assert theme["floatingSidebar"]["inset"] == 8


def test_shell_sources():
    layout = (ROOT / "custom/plasma-widgets/layout.js").read_text()
    assert 'topBar.height = 30' in layout
    assert 'dock.height = 68' in layout
    assert 'tasks.writeConfig("iconSize", 52)' in layout
    assert 'tasks.writeConfig("iconSpacing", 6)' in layout
    assert '"applications:vibed-stacks.desktop"' in layout
    assert '"applications:vibed-downloads.desktop"' not in layout

    hook = (ROOT / "config/hooks/normal/050-vibed-install.hook.chroot").read_text()
    assert ": <<'VIBED_ALIASES_REMOVED'" in hook
    assert "VIBED_ALIASES_REMOVED" in hook
    assert "Liquid Glass KWin plugin build failed; Plasma will fall back" not in hook
    assert 'test -f "${SRC}/kwin-liquid-glass/CMakeLists.txt"' in hook
    assert "cmake --install /tmp/build-liquidglass" in hook
    assert 'test -f "${SRC}/kwin-stock-blur-fork/CMakeLists.txt"' in hook
    assert "cmake --install /tmp/build-stock-blur" in hook

    packages = (ROOT / "config/package-lists/05-apps.list.chroot").read_text()
    assert "gnome-font-viewer" in packages
    assert "kfontview" not in packages
    assert "Exec=kfontview" not in hook
    build_packages = (ROOT / "config/package-lists/06-dev-build.list.chroot").read_text()
    assert "libkdecorations3-dev" in build_packages
    assert "libxcb-composite0-dev" in build_packages

    kdeglobals = (ROOT / "config/includes.chroot/etc/xdg/kdeglobals").read_text()
    assert "breeze" not in kdeglobals.lower()

    icon_theme = (ROOT / "custom/theme/icons/VibedIcons/index.theme").read_text()
    assert "Inherits=breeze" not in icon_theme


def test_menu_uses_theme_tokens():
    menu = (ROOT / "custom/plasma-widgets/vibed_menu.py").read_text()
    assert 'json.load(theme_file)["menuBar"]' in menu
    assert '{menu_theme["menuRadius"]}px' in menu
    assert '{menu_theme["menuHoverAccent"]}' in menu
    assert "#2563eb" not in menu.lower()

    icon_names = [
        "vibed-about",
        "vibed-settings-menu",
        "vibed-app-store",
        "vibed-profiler",
        "vibed-recent",
        "vibed-applications",
        "vibed-locations",
        "vibed-downloads",
        "vibed-documents",
        "vibed-control-center-menu",
        "vibed-widgets-menu",
        "vibed-force-quit",
        "vibed-power",
        "vibed-sleep",
        "vibed-restart",
        "vibed-shutdown",
        "vibed-lock",
        "vibed-logout",
    ]
    icon_dir = ROOT / "custom/theme/icons/VibedIcons/scalable/actions"
    for icon_name in icon_names:
        assert f'"{icon_name}"' in menu
        ET.parse(icon_dir / f"{icon_name}.svg")
    assert "action.setShortcut(QKeySequence(shortcut))" in menu
    assert 'menu.addMenu(menu_icon("vibed-locations"), "Locations")' in menu
    assert 'menu.addMenu(menu_icon("vibed-power"), "Power")' in menu


def test_desktop_config():
    kwin = configparser.ConfigParser(interpolation=None)
    kwin.read(ROOT / "config/includes.chroot/etc/xdg/kwinrc")
    glass = kwin["Effect-liquidglass"]
    assert glass["Bezel"] == "24"
    assert glass["Thickness"] == "40"
    assert glass["CornerRadius"] == "22"
    assert kwin["Plugins"]["vibed-liquid-glassEnabled"] == "true"
    assert kwin["Plugins"]["vibed-stock-blurEnabled"] == "true"
    assert kwin["Plugins"]["blurEnabled"] == "false"

    effect = (ROOT / "custom/kwin-liquid-glass/src/liquidglasseffect.cpp").read_text()
    assert 'QStringLiteral("kwin/effects/vibed-liquid-glass/shaders")' in effect


if __name__ == "__main__":
    test_theme()
    test_shell_sources()
    test_menu_uses_theme_tokens()
    test_desktop_config()
    print("visual source tests passed")
