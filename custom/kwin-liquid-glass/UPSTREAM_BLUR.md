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

Status: source reviewed; a source-identical stock blur fork is not yet present.
The existing `liquidglass` implementation is a separate KWin effect
implementation, not a claim of a stock-blur source fork.
