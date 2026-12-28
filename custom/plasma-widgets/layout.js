// Vibed OS Plasma 6.3 Default Desktop Layout
// Top translucent global menu bar + centered floating dock + original Vibed Glass wallpaper

// 1. Top Menu Bar (30px, transparent, Vibed menu, global app menu, status items and clock)
var topBar = new Panel("org.kde.panel");
topBar.location = "top";
topBar.height = 30;
topBar.floating = false;
topBar.hiding = "none";

var vibedMenu = topBar.addWidget("org.kde.plasma.quicklaunch");
vibedMenu.currentConfigGroup = ["General"];
vibedMenu.writeConfig("launcherUrls", ["file:///usr/share/applications/vibed-menu.desktop"]);

topBar.addWidget("org.kde.plasma.appmenu");
topBar.addWidget("org.kde.plasma.panelspacer");

// Search trigger (Super+Space)
var spot = topBar.addWidget("org.kde.plasma.quicklaunch");
spot.currentConfigGroup = ["General"];
spot.writeConfig("launcherUrls", ["file:///usr/share/applications/vibed-spotlight.desktop"]);

topBar.addWidget("org.kde.plasma.systemtray");
var cc = topBar.addWidget("org.kde.plasma.quicklaunch");
cc.currentConfigGroup = ["General"];
cc.writeConfig("launcherUrls", ["file:///usr/share/applications/vibed-control-center.desktop"]);
var clk = topBar.addWidget("org.kde.plasma.digitalclock");
clk.currentConfigGroup = ["Appearance"];
clk.writeConfig("showDate", true);
clk.writeConfig("dateFormat", "custom");
clk.writeConfig("customDateFormat", "ddd d MMM");

// 2. Centered Floating Glass Dock
var dock = new Panel("org.kde.panel");
dock.location = "bottom";
dock.height = 68;
dock.lengthMode = "fit";
dock.alignment = "center";
dock.floating = true;
dock.hiding = "dodgewindows";
dock.distance = 8;

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:vibed-launcher.desktop",
    "applications:firefox-esr.desktop",
    "applications:org.kde.neochat.desktop",
    "applications:thunderbird.desktop",
    "applications:vibetime.desktop",
    "applications:vibed-notes.desktop",
    "applications:vibed-pages.desktop",
    "applications:org.kde.gwenview.desktop",
    "applications:org.kde.elisa.desktop",
    "applications:org.kde.discover.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:vibed-settings.desktop",
    "applications:vibed-downloads.desktop",
    "applications:trash.desktop"
]);
tasks.writeConfig("iconSpacing", 6);
tasks.writeConfig("iconSize", 52);
tasks.writeConfig("indicateAudioStreams", true);
tasks.writeConfig("interactiveMute", true);
tasks.writeConfig("maxStripes", 1);
tasks.writeConfig("wheelEnabled", true);
tasks.writeConfig("highlightWindows", true);
tasks.writeConfig("groupedTaskVisualization", "groupPopups");
tasks.writeConfig("launchersRequireUpdates", false);

// 3. Default dynamic night glass wallpaper
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "file:///usr/share/wallpapers/VibedGlass/contents/images/dark.svg");
}
