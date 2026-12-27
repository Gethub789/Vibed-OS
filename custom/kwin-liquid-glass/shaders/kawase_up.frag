#version 330 core
// Dual Kawase Blur — Upsample pass
in vec2 vTexCoord;
out vec4 fragColor;

uniform sampler2D uTexture;
uniform vec2 uHalfPixel;
uniform float uOffset;

void main() {
    vec2 hp = uHalfPixel * uOffset;
    vec4 sum = vec4(0.0);
    sum += texture(uTexture, vTexCoord + vec2(-hp.x * 2.0, 0.0));
    sum += texture(uTexture, vTexCoord + vec2(-hp.x, hp.y)) * 2.0;
    sum += texture(uTexture, vTexCoord + vec2(0.0, hp.y * 2.0));
    sum += texture(uTexture, vTexCoord + vec2(hp.x, hp.y)) * 2.0;
    sum += texture(uTexture, vTexCoord + vec2(hp.x * 2.0, 0.0));
    sum += texture(uTexture, vTexCoord + vec2(hp.x, -hp.y)) * 2.0;
    sum += texture(uTexture, vTexCoord + vec2(0.0, -hp.y * 2.0));
    sum += texture(uTexture, vTexCoord + vec2(-hp.x, -hp.y)) * 2.0;
    fragColor = sum / 12.0;
}
