#version 330 core
// Vibed OS Liquid Glass — Core Composite Fragment Shader (OpenGL 3.3 / GLSL 330)
// Shared math between standalone prototype and KWin 6.3 compositor plugin.

in vec2 vTexCoord;
out vec4 fragColor;

uniform sampler2D uBackground;     // Sharp live background texture
uniform sampler2D uBlurred;        // Dual-Kawase frosted background texture
uniform vec2 uResolution;          // Viewport resolution (px)
uniform vec4 uPanelRect;           // (x, y, w, h) in px
uniform float uCornerRadius;       // Rounded corner radius (px)
uniform vec2 uPointerPos;          // Pointer position (px)
uniform float uRefractionStrength; // 0.0 .. 1.0 (default 0.35)
uniform float uBlurAmount;         // 0.0 .. 1.0 (default 0.65)
uniform float uTintAmount;         // 0.0 .. 1.0 (default 0.25)
uniform float uOpacity;            // 0.0 .. 1.0 (default 0.92)
uniform vec3 uTintColor;           // RGB tint color (e.g. light blue or slate)
uniform float uBezel;              // Curved bezel width in px
uniform float uThickness;          // Glass slab thickness
uniform float uFrost;              // Sharp/blur mix
uniform int uTier;                 // 0 = Full Liquid Glass, 1 = Plain Blur, 2 = Solid
uniform float uReduceMotion;       // 0.0 = normal, 1.0 = reduced

// Signed distance function for a rounded rectangle centered at `p`
float sdRoundedRect(vec2 p, vec2 halfSize, float r) {
    vec2 q = abs(p) - halfSize + r;
    return length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - r;
}

// Compute smooth outward normal near the rounded edge for optical lensing
vec2 rectNormal(vec2 p, vec2 halfSize, float r) {
    float eps = 1.5;
    float dx = sdRoundedRect(p + vec2(eps, 0.0), halfSize, r) - sdRoundedRect(p - vec2(eps, 0.0), halfSize, r);
    float dy = sdRoundedRect(p + vec2(0.0, eps), halfSize, r) - sdRoundedRect(p - vec2(0.0, eps), halfSize, r);
    vec2 n = vec2(dx, dy);
    float len = length(n);
    return len > 1e-4 ? n / len : vec2(0.0, 0.0);
}

// Apple-style convex squircle bezel cross-section:
// f(0) is the outer edge and f(1) is the flat interior.
float convexSquircle(float x) {
    x = clamp(x, 0.0, 1.0);
    return pow(max(1.0 - pow(1.0 - x, 4.0), 0.0), 0.25);
}

float squircleSlope(float x) {
    float eps = 0.0025;
    float xm = max(x - eps, 0.0);
    float xp = min(x + eps, 1.0);
    return (convexSquircle(xp) - convexSquircle(xm)) / max(xp - xm, 0.0001);
}

// Orthogonal incident rays, n1=air, n2=glass, single Snell refraction.
float refractedAngle(float incidentAngle) {
    float n1 = 1.0;
    float n2 = 1.5;
    return asin(clamp((n1 / n2) * sin(incidentAngle), -1.0, 1.0));
}

void main() {
    vec2 px = vTexCoord * uResolution;
    vec2 center = uPanelRect.xy + 0.5 * uPanelRect.zw;
    vec2 halfSize = 0.5 * uPanelRect.zw;
    vec2 local = px - center;

    float d = sdRoundedRect(local, halfSize, uCornerRadius);

    // Outside panel: render background + soft drop shadow
    if (d > 0.0) {
        vec3 bg = texture(uBackground, vTexCoord).rgb;
        float shadowDist = sdRoundedRect(local - vec2(0.0, 10.0), halfSize, uCornerRadius);
        float shadow = exp(-max(shadowDist, 0.0) * 0.045) * 0.34;
        fragColor = vec4(bg * (1.0 - shadow), 1.0);
        return;
    }

    // Tier 2: Solid fallback (accessibility "Reduce transparency" or software renderer)
    if (uTier >= 2) {
        vec3 solidColor = mix(vec3(0.09, 0.12, 0.20), uTintColor, 0.20);
        float edgeAA = smoothstep(0.0, -1.5, d);
        fragColor = vec4(solidColor, uOpacity * edgeAA);
        return;
    }

    // Tier 1: Plain frosted blur fallback (battery saver or weak iGPU)
    if (uTier == 1) {
        vec3 sharp = texture(uBackground, vTexCoord).rgb;
        vec3 blurred = texture(uBlurred, vTexCoord).rgb;
        vec3 frosted = mix(sharp, blurred, clamp(uFrost + uBlurAmount, 0.0, 1.0));
        vec3 tinted = mix(frosted, uTintColor, uTintAmount);
        float rim = smoothstep(-2.0, 0.0, d) * 0.18;
        fragColor = vec4(tinted + rim, uOpacity);
        return;
    }

    // Tier 0: Full Liquid Glass (Snell refraction + edge lensing + chromatic aberration + specular)
    float bezelWidth = uBezel;
    float bezelPosition = clamp((-d) / bezelWidth, 0.0, 1.0);
    vec2 normal = rectNormal(local, halfSize, uCornerRadius);

    // Numerically differentiate the convex squircle and refract against its surface normal.
    float derivative = squircleSlope(bezelPosition);
    vec2 surfaceNormal = normalize(vec2(-derivative, 1.0));
    float incidentAngle = atan(abs(surfaceNormal.x), surfaceNormal.y);
    float transmittedAngle = refractedAngle(incidentAngle);
    float profile = 1.0 - convexSquircle(bezelPosition);
    float lens = smoothstep(-bezelWidth, 0.0, d) * profile * uRefractionStrength;
    vec2 refractOffset = normal * (transmittedAngle * lens * uThickness) / uResolution;

    // Slight RGB chromatic aberration along curved edge
    float ca = lens * 4.5 / max(uResolution.x, 1.0);
    vec2 uvR = clamp(vTexCoord - refractOffset - vec2(ca, 0.0), 0.001, 0.999);
    vec2 uvG = clamp(vTexCoord - refractOffset, 0.001, 0.999);
    vec2 uvB = clamp(vTexCoord - refractOffset + vec2(ca, 0.0), 0.001, 0.999);

    vec3 sharpSample = vec3(
        texture(uBackground, uvR).r,
        texture(uBackground, uvG).g,
        texture(uBackground, uvB).b
    );
    vec3 blurSample = vec3(
        texture(uBlurred, uvR).r,
        texture(uBlurred, uvG).g,
        texture(uBlurred, uvB).b
    );

    // Frosted glass mix
    vec3 glass = mix(sharpSample, blurSample, clamp(uFrost + uBlurAmount, 0.0, 1.0));

    // Adaptive luminance-clamped tint so text remains readable over any background
    float luma = dot(glass, vec3(0.2126, 0.7152, 0.0722));
    float adaptiveTint = mix(uTintAmount, max(uTintAmount, 0.42), smoothstep(0.55, 0.92, luma));
    glass = mix(glass, uTintColor, adaptiveTint);

    // Pointer-reactive specular rim highlight (disabled when Reduce Motion is active)
    vec2 toPointer = uPointerPos - px;
    float ptrFalloff = (uReduceMotion > 0.5) ? 0.0 : exp(-length(toPointer) * 0.0065);
    float fresnel = smoothstep(-10.0, 0.0, d);
    vec2 lightDir = normalize(toPointer + vec2(0.001));
    float spec = pow(max(dot(normal, lightDir), 0.0), 6.0) * fresnel * (0.28 + 0.55 * ptrFalloff);

    // Subtle crisp glass bevel highlight along the border
    float bevel = smoothstep(-2.2, -0.3, d) * 0.30;
    vec3 finalRgb = clamp(glass + vec3(spec + bevel), 0.0, 1.0);

    // Smooth anti-aliased edge
    float aa = smoothstep(0.0, -1.5, d);
    fragColor = vec4(finalRgb, mix(1.0, uOpacity, aa));
}
