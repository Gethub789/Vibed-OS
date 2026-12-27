#include "liquidglasseffect.h"

namespace KWin {

KWIN_EFFECT_FACTORY_SUPPORTED(LiquidGlassEffect,
                              "metadata.json",
                              return LiquidGlassEffect::supported();)

} // namespace KWin

#include "main.moc"
