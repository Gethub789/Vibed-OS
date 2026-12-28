# Trixie KWin blur provenance

The stock blur implementation used as the architectural reference is from
KWin 6.3.6 Debian trixie source:

- `src/plugins/blur/blur.cpp`
- `src/plugins/blur/blur.h`
- `src/plugins/blur/main.cpp`
- `src/plugins/blur/CMakeLists.txt`
- `src/plugins/blur/metadata.json`

The stock plugin license header is SPDX `GPL-2.0-or-later`. This Vibed plugin
uses the same KWin effect API conventions and must retain the stock plugin's
license headers for any copied or derived source.

Status: the reviewed trixie 6.3.6 stock plugin source is vendored under
`custom/kwin-stock-blur-fork/` with standalone CMake scaffolding and a Vibed
plugin ID. The vendored effect has no deliberate visual change: only plugin
identity/build conventions and two warning-free source conventions were
adapted. The existing `kwin-liquid-glass` implementation remains the separate
Vibed refraction effect.
