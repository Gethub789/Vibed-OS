# Third-Party Licenses & Attribution Ledger

Vibed OS uses Debian 13 ("trixie") packages and open-source software. All custom artwork, icons, wallpapers, sounds, and names are original or openly licensed. **No Apple or Pear assets or trademarks are used.**

| Component | Source / Upstream | License | Notes |
| :--- | :--- | :--- | :--- |
| Base OS & Kernel | Debian 13 ("trixie") / Linux | GPL-2.0, DFSG-free + non-free-firmware | Core packages from `main`, `contrib`, `non-free`, `non-free-firmware` |
| Live Image Builder | Debian `live-build` | GPL-3.0+ | Build-time tooling |
| Installer | Calamares (`3.3.14`) | GPL-3.0+ | Includes `calamares-settings-debian` |
| Desktop & Compositor | KDE Plasma 6.3 / KWin 6.3 | GPL-2.0+ / LGPL-2.1+ | Wayland desktop stack |
| Graphics / Audio / Net | Mesa, PipeWire, NetworkManager, BlueZ, CUPS | MIT / GPL-2.0+ / LGPL-2.1+ | Standard Debian packages |
| Firmware & Microcode | `firmware-linux*`, `intel-microcode`, `amd64-microcode` | Upstream vendor redistributable licenses | Shipped via Debian `non-free-firmware` |
| Mail / Calendar / Contacts | Mozilla Thunderbird | MPL-2.0 | Selected per user preference |
| Matrix Client | KDE NeoChat | GPL-2.0+ / GPL-3.0+ | Native Debian Trixie & Plasma 6 |
| Office Suite | LibreOffice 25.2 | MPL-2.0 | Writer / Calc / Impress |
| Browser | Mozilla Firefox ESR | MPL-2.0 | Privacy-hardened policy overlay |
| Fonts | Inter, JetBrains Mono, Noto Color Emoji | SIL OFL 1.1 / Apache-2.0 | Pre-installed |
| Password Manager | KeePassXC (`keepassxc-full`) | GPL-2.0 / GPL-3.0 | Local encrypted vault |
| Snapshot / Backup | Snapper + Btrfs Assistant | GPL-2.0 / GPL-3.0 | Btrfs subvolume timeline |
| Custom Vibed OS Code | `custom/` (KWin Liquid Glass, VibeTime, Settings, Preview, Proto) | GPL-2.0+ (KWin plugin) / MIT (standalone tools) | Original code written for Vibed OS |
| Original Theme Assets | `custom/theme/` (SVG logo, wallpapers, SDDM, Plymouth, Aurorae) | CC-BY-SA-4.0 / MIT | Original vector artwork |
