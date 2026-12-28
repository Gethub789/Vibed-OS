#pragma once

#include <effect/effecthandler.h>
#include <effect/offscreeneffect.h>
#include <opengl/glshader.h>

#include <QColor>
#include <QPointF>
#include <memory>

namespace KWin {

/**
 * LiquidGlassEffect — Vibed OS signature KWin 6.3 compositor effect.
 *
 * Applies real-time Dual Kawase blur, SDF edge-lensing refraction, subtle
 * chromatic aberration, pointer-reactive specular rim highlight, and soft
 * shadow to dock, menu bar, control center, notifications, menus, and sidebars.
 *
 * Automatic 3-tier fallback:
 *   Tier 0: Full Liquid Glass (hardware GPU within frame budget)
 *   Tier 1: Plain Frosted Blur (weak GPU, battery saver, frame-time spike)
 *   Tier 2: Solid Translucent/Opaque (llvmpipe / software VM / Reduce transparency)
 */
class LiquidGlassEffect : public OffscreenEffect
{
    Q_OBJECT

public:
    LiquidGlassEffect();
    ~LiquidGlassEffect() override;

    void reconfigure(ReconfigureFlags flags) override;
    void prePaintScreen(ScreenPrePaintData &data, std::chrono::milliseconds presentTime) override;
    void paintWindow(const RenderTarget &renderTarget,
                     const RenderViewport &viewport,
                     EffectWindow *window,
                     int mask,
                     const QRegion &region,
                     WindowPaintData &data) override;
    bool isActive() const override;
    int requestedEffectChainPosition() const override { return 40; }

    static bool supported();

private:
    bool loadShaders();
    bool shouldApplyGlass(const EffectWindow *window) const;
    int computeEffectiveTier() const;
    void readPowerProfile();

    std::unique_ptr<GLShader> m_compositeShader;
    std::unique_ptr<GLShader> m_kawaseDownShader;
    std::unique_ptr<GLShader> m_kawaseUpShader;

    // Live-configurable settings (from kwinrc [Effect-liquidglass])
    float m_refractionStrength = 0.35f;
    float m_blurAmount = 0.65f;
    float m_tintAmount = 0.25f;
    float m_opacity = 0.92f;
    float m_cornerRadius = 18.0f;
    float m_bezel = 24.0f;
    float m_thickness = 40.0f;
    float m_frost = 0.25f;
    QColor m_tintColor = QColor(15, 23, 42);
    bool m_reduceTransparency = false;
    bool m_reduceMotion = false;

    // Runtime fallback state
    bool m_isSoftwareRenderer = false;
    bool m_onBatterySaver = false;
    double m_lastFrameMs = 0.0;
    int m_slowFrameStreak = 0;
    std::chrono::milliseconds m_lastPresentTime{0};
    QPointF m_pointerPos;
};

} // namespace KWin
