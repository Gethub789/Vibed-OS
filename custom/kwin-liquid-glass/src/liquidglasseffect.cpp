#include "liquidglasseffect.h"

#include <opengl/glshadermanager.h>
#include <opengl/glutils.h>
#include <core/rendertarget.h>
#include <core/renderviewport.h>
#include <KConfigGroup>
#include <KSharedConfig>
#include <QDBusInterface>
#include <QDBusReply>
#include <QFile>
#include <QJsonDocument>
#include <QJsonObject>
#include <QStandardPaths>
#include <QVector2D>
#include <QVector3D>
#include <QVector4D>
#include <epoxy/gl.h>

namespace KWin {

LiquidGlassEffect::LiquidGlassEffect()
{
    const char *renderer = reinterpret_cast<const char *>(glGetString(GL_RENDERER));
    if (renderer) {
        const QString r = QString::fromLatin1(renderer).toLower();
        m_isSoftwareRenderer = r.contains(QLatin1String("llvmpipe"))
                            || r.contains(QLatin1String("softpipe"))
                            || r.contains(QLatin1String("swiftshader"));
    }

    reconfigure(ReconfigureAll);
    loadShaders();
}

LiquidGlassEffect::~LiquidGlassEffect() = default;

bool LiquidGlassEffect::supported()
{
    return effects && effects->isOpenGLCompositing();
}

bool LiquidGlassEffect::loadShaders()
{
    const QString shaderDir = QStandardPaths::locate(
        QStandardPaths::GenericDataLocation,
        QStringLiteral("kwin/effects/vibed-liquid-glass/shaders"),
        QStandardPaths::LocateDirectory);

    if (shaderDir.isEmpty()) {
        return false;
    }

    m_compositeShader = ShaderManager::instance()->generateShaderFromFile(
        ShaderTrait::MapTexture,
        shaderDir + QStringLiteral("/liquidglass.vert"),
        shaderDir + QStringLiteral("/liquidglass.frag"));

    m_kawaseDownShader = ShaderManager::instance()->generateShaderFromFile(
        ShaderTrait::MapTexture,
        shaderDir + QStringLiteral("/liquidglass.vert"),
        shaderDir + QStringLiteral("/kawase_down.frag"));

    m_kawaseUpShader = ShaderManager::instance()->generateShaderFromFile(
        ShaderTrait::MapTexture,
        shaderDir + QStringLiteral("/liquidglass.vert"),
        shaderDir + QStringLiteral("/kawase_up.frag"));

    return m_compositeShader && m_compositeShader->isValid()
        && m_kawaseDownShader && m_kawaseDownShader->isValid()
        && m_kawaseUpShader && m_kawaseUpShader->isValid();
}

void LiquidGlassEffect::readPowerProfile()
{
    QDBusInterface iface(
        QStringLiteral("net.hadess.PowerProfiles"),
        QStringLiteral("/net/hadess/PowerProfiles"),
        QStringLiteral("org.freedesktop.DBus.Properties"),
        QDBusConnection::systemBus());

    if (!iface.isValid()) {
        m_onBatterySaver = false;
        return;
    }

    QDBusReply<QVariant> reply = iface.call(
        QStringLiteral("Get"),
        QStringLiteral("net.hadess.PowerProfiles"),
        QStringLiteral("ActiveProfile"));

    m_onBatterySaver = reply.isValid()
        && reply.value().toString() == QLatin1String("power-saver");
}

void LiquidGlassEffect::reconfigure(ReconfigureFlags /*flags*/)
{
    QFile themeFile(QStringLiteral("/usr/share/vibed/theme/vibed-theme.json"));
    if (themeFile.open(QIODevice::ReadOnly)) {
        const QJsonObject root = QJsonDocument::fromJson(themeFile.readAll()).object();
        const QJsonObject glass = root.value(QStringLiteral("liquidGlass")).toObject();
        const QJsonObject motion = root.value(QStringLiteral("motion")).toObject();
        m_cornerRadius = static_cast<float>(glass.value(QStringLiteral("defaultRadius")).toDouble(m_cornerRadius));
        m_tintAmount = static_cast<float>(glass.value(QStringLiteral("tintAmount")).toDouble(m_tintAmount));
        m_bezel = static_cast<float>(glass.value(QStringLiteral("bezel")).toDouble(m_bezel));
        m_thickness = static_cast<float>(glass.value(QStringLiteral("thickness")).toDouble(m_thickness));
        m_frost = static_cast<float>(glass.value(QStringLiteral("frost")).toDouble(m_frost));
        m_reduceMotion = motion.value(QStringLiteral("reduceMotion")).toBool(m_reduceMotion);
        m_reduceTransparency = motion.value(QStringLiteral("reduceTransparency")).toBool(m_reduceTransparency);
    }

    const KConfigGroup cfg = KSharedConfig::openConfig(QStringLiteral("kwinrc"))
                                 ->group(QStringLiteral("Effect-liquidglass"));

    m_refractionStrength = static_cast<float>(cfg.readEntry("RefractionStrength",
                                                           1.0 / 1.5));
    m_blurAmount = static_cast<float>(cfg.readEntry("BlurAmount", 0.65));
    m_tintAmount = static_cast<float>(cfg.readEntry("TintAmount", m_tintAmount));
    m_opacity = static_cast<float>(cfg.readEntry("Opacity", 0.92));
    m_cornerRadius = static_cast<float>(cfg.readEntry("CornerRadius", m_cornerRadius));
    m_bezel = static_cast<float>(cfg.readEntry("Bezel", m_bezel));
    m_thickness = static_cast<float>(cfg.readEntry("Thickness", m_thickness));
    m_frost = static_cast<float>(cfg.readEntry("Frost", m_frost));
    m_tintColor = cfg.readEntry("TintColor", QColor(15, 23, 42));
    m_reduceTransparency = cfg.readEntry("ReduceTransparency", m_reduceTransparency);
    m_reduceMotion = cfg.readEntry("ReduceMotion", m_reduceMotion);

    readPowerProfile();
}

bool LiquidGlassEffect::shouldApplyGlass(const EffectWindow *window) const
{
    if (!window || window->isDeleted() || window->isDesktop()) {
        return false;
    }
    return window->isDock()
        || window->isMenu()
        || window->isPopupMenu()
        || window->isDropdownMenu()
        || window->isNotification()
        || window->isCriticalNotification()
        || window->isOnScreenDisplay()
        || window->windowClass().contains(QLatin1String("vibed-"), Qt::CaseInsensitive)
        || window->windowClass().contains(QLatin1String("krunner"), Qt::CaseInsensitive);
}

int LiquidGlassEffect::computeEffectiveTier() const
{
    if (m_reduceTransparency || m_isSoftwareRenderer) {
        return 2; // Solid fallback
    }
    if (m_onBatterySaver || m_slowFrameStreak >= 20) {
        return 1; // Plain frosted blur fallback
    }
    return 0; // Full Liquid Glass refraction + chromatic aberration + specular
}

void LiquidGlassEffect::prePaintScreen(ScreenPrePaintData &data, std::chrono::milliseconds presentTime)
{
    if (m_lastPresentTime.count() > 0) {
        m_lastFrameMs = static_cast<double>((presentTime - m_lastPresentTime).count());
        // Track sustained frames slower than ~45 fps (22 ms) for adaptive fallback
        if (m_lastFrameMs > 22.0) {
            m_slowFrameStreak = qMin(m_slowFrameStreak + 1, 120);
        } else {
            m_slowFrameStreak = qMax(m_slowFrameStreak - 1, 0);
        }
    }
    m_lastPresentTime = presentTime;
    m_pointerPos = cursorPos();

    OffscreenEffect::prePaintScreen(data, presentTime);
}

void LiquidGlassEffect::paintWindow(const RenderTarget &renderTarget,
                                    const RenderViewport &viewport,
                                    EffectWindow *window,
                                    int mask,
                                    QRegion region,
                                    WindowPaintData &data)
{
    if (shouldApplyGlass(window) && m_compositeShader && m_compositeShader->isValid()) {
        redirect(window);
        const QRectF geo = window->frameGeometry();
        const int tier = computeEffectiveTier();

        ShaderBinder binder(m_compositeShader.get());
        const QSizeF renderSize = viewport.renderRect().size();
        m_compositeShader->setUniform("uResolution",
                                      QVector2D(renderSize.width(),
                                               renderSize.height()));
        m_compositeShader->setUniform("uPanelRect", QVector4D(geo.x(), geo.y(), geo.width(), geo.height()));
        m_compositeShader->setUniform("uCornerRadius", m_cornerRadius);
        m_compositeShader->setUniform("uPointerPos", QVector2D(m_pointerPos));
        m_compositeShader->setUniform("uRefractionStrength", m_refractionStrength);
        m_compositeShader->setUniform("uBlurAmount", m_blurAmount);
        m_compositeShader->setUniform("uTintAmount", m_tintAmount);
        m_compositeShader->setUniform("uOpacity", m_opacity);
        m_compositeShader->setUniform("uBezel", m_bezel);
        m_compositeShader->setUniform("uThickness", m_thickness);
        m_compositeShader->setUniform("uFrost", m_frost);
        m_compositeShader->setUniform("uTintColor",
            QVector3D(m_tintColor.redF(), m_tintColor.greenF(), m_tintColor.blueF()));
        m_compositeShader->setUniform("uTier", tier);
        m_compositeShader->setUniform("uReduceMotion", m_reduceMotion ? 1.0f : 0.0f);

        setShader(window, m_compositeShader.get());
    } else {
        unredirect(window);
    }

    OffscreenEffect::paintWindow(renderTarget, viewport, window, mask, region, data);
}

bool LiquidGlassEffect::isActive() const
{
    return m_compositeShader && m_compositeShader->isValid();
}

} // namespace KWin
