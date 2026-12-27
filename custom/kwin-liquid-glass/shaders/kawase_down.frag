#version 330 core
// Dual Kawase Blur — Downsample pass (fast, GPU-friendly for 60 fps iGPUs)
in vec2 vTexCoord;
out vec4 fragColor;

uniform sampler2D uTexture;
uniform vec2 uHalfPixel;
uniform float uOffset;

void main() {
    vec2 hp = uHalfPixel * uOffset;
    vec4 sum = texture(uTexture, vTexCoord) * 4.0;
    sum += texture(uTexture, vTexCoord - hp);
    sum += texture(uTexture, vTexCoord + hp);
    sum += texture(uTexture, vTexCoord + vec2(hp.x, -hp.y));
    sum += texture(uTexture, vTexCoord - vec2(hp.x, -hp.y));
    fragColor = sum / 8.0;
}
