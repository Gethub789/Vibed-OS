#!/usr/bin/env python3

import configparser
import json
import pathlib
import subprocess
import sys
import tempfile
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
    assert theme["dock"]["panelHeight"] == 96
    assert theme["windows"]["trafficLightSize"] == 14
    assert theme["type"]["uiSize"] == 13
    assert theme["color"]["accent"] == "#0A84FF"
    assert theme["progressiveBlur"]["maximumRadius"] == 18
    assert theme["floatingSidebar"]["inset"] == 8


def test_shell_sources():
    layout_template = (ROOT / "custom/plasma-widgets/layout.js.in").read_text()
    assert "topBar.height = @@MENU_BAR_HEIGHT@@" in layout_template
    assert "dock.height = @@DOCK_PANEL_HEIGHT@@" in layout_template
    assert 'dock.addWidget("org.vibed.dock")' in layout_template
    assert "org.kde.plasma.icontasks" not in layout_template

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

    dock = json.loads(
        (ROOT / "custom/plasma-widgets/vibed-dock/metadata.json").read_text()
    )
    assert dock["KPlugin"]["Id"] == "org.vibed.dock"
    assert 'DOCK_DIR=/usr/share/plasma/plasmoids/org.vibed.dock' in hook
    assert "configure_vibed_dock.py" in hook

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


def test_dock_configuration_generation():
    config_template = ROOT / "custom/plasma-widgets/vibed-dock/contents/config/main.xml.in"
    layout_template = ROOT / "custom/plasma-widgets/layout.js.in"
    generator = ROOT / "custom/plasma-widgets/configure_vibed_dock.py"
    theme_path = ROOT / "custom/theme/vibed-theme.json"

    with tempfile.TemporaryDirectory() as directory:
        config_output = pathlib.Path(directory) / "main.xml"
        layout_output = pathlib.Path(directory) / "layout.js"
        subprocess.run(
            [
                sys.executable,
                str(generator),
                str(theme_path),
                str(config_template),
                str(layout_template),
                str(config_output),
                str(layout_output),
            ],
            check=True,
        )

        config = ET.parse(config_output).getroot()
        namespace = "{http://www.kde.org/standards/kcfg/1.0}"
        defaults = {
            entry.attrib["name"]: entry.find(f"{namespace}default").text
            for entry in config.iter(f"{namespace}entry")
        }
        theme = json.loads(theme_path.read_text())
        assert defaults["reduceMotion"] == str(theme["motion"]["reduceMotion"]).lower()
        assert defaults["bottomOffset"] == str(theme["dock"]["bottomOffset"])
        assert defaults["panelHeight"] == str(theme["dock"]["panelHeight"])
        assert defaults["iconSize"] == str(theme["dock"]["iconSize"])
        assert defaults["iconGap"] == str(theme["dock"]["iconGap"])
        assert defaults["magnification"] == str(theme["dock"]["magnification"])

        layout = layout_output.read_text()
        assert "topBar.height = 30;" in layout
        assert "dock.height = 96;" in layout
        assert 'dock.hiding = "autohide";' in layout
        assert "@@" not in layout


def test_dock_plasma_task_model():
    dock_qml = (
        ROOT / "custom/plasma-widgets/vibed-dock/contents/ui/main.qml"
    ).read_text()
    dock_config = (
        ROOT / "custom/plasma-widgets/vibed-dock/contents/config/main.xml.in"
    ).read_text()
    assert "TaskManager.TasksModel {" in dock_qml
    assert "TaskManager.TasksModel.SortManual" in dock_qml
    assert "onLauncherListChanged: Plasmoid.configuration.launchers = launcherList" in dock_qml
    assert "function onLaunchersChanged()" in dock_qml
    assert "org.kde.plasma.workspace.trianglemousefilter" in dock_qml
    assert "backend.isApplication(url)" in dock_qml
    assert "dockTasks.launcherPosition(url)" in dock_qml
    assert "dockTasks.makeModelIndex(dockItem.index)" in dock_qml
    assert "dockTasks.requestActivate" in dock_qml
    assert "Math.cos(Math.PI * distance / radius)" in dock_qml
    assert "anchors.verticalCenterOffset: -Plasmoid.configuration.bottomOffset" in dock_qml
    assert "StandardPaths.writableLocation(StandardPaths.DownloadLocation)" in dock_qml
    assert 'Qt.openUrlExternally("trash:/")' in dock_qml
    assert dock_qml.index("id: dockTasks") < dock_qml.index("id: downloadsItem")
    assert "taskReorderingEnabled: true" in dock_qml
    assert "model.IsStartup && !Plasmoid.configuration.reduceMotion" in dock_qml
    assert "Easing.OutBounce" in dock_qml
    assert "dockTasks.move(sourceIndex, dockItem.index)" in dock_qml
    assert "dockTasks.syncLaunchers()" in dock_qml
    assert "dockTasks.requestAddLauncher" in dock_qml
    assert "dockTasks.requestRemoveLauncher" in dock_qml
    assert "id: trashDropArea" in dock_qml
    assert "dockTasks.requestRemoveLauncher(source.model.LauncherUrl)" in dock_qml
    assert "dockTasks.requestToggleMinimized" in dock_qml
    assert "dockTasks.requestClose" in dock_qml
    assert "applications:vibed-downloads.desktop" not in dock_config
    assert "applications:vibed-trash.desktop" not in dock_config


def test_glass_preview_matches_spec():
    spec = (ROOT / "Visuals.md").read_text()
    section = spec.split(
        "## 1C. THE REFERENCE PREVIEW (save as `custom/glass/demo.py`)\n", 1
    )[1]
    expected = section.split("```python\n", 1)[1].split("\n```", 1)[0] + "\n"
    demo = (ROOT / "custom/glass/demo.py").read_text()
    assert demo == expected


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
    test_dock_configuration_generation()
    test_dock_plasma_task_model()
    test_glass_preview_matches_spec()
    test_desktop_config()
    print("visual source tests passed")
