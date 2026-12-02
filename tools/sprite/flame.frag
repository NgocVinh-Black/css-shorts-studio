#version 440
// Shader cho sprite lửa (Qt 6 ShaderEffect, dùng làm layer.effect của Item chứa sprite):
// - các điểm ảnh có màu rõ (lửa, cà vạt, viền sáng) đổi sang sắc độ của màu `target` (màu theme);
//   đen, xám, trắng (vest, mắt, cổ áo, lõi lửa) giữ nguyên;
// - lửa uốn lượn liên tục giữa các khung: điểm ảnh sáng có màu được lấy mẫu qua trường nhiễu trôi lên.
// Biên dịch: /usr/lib/qt6/bin/qsb --glsl "100es,120,150" --hlsl 50 --msl 12 -o flame.frag.qsb flame.frag

layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;

layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    vec4 target;      // theme colour
    float time;       // seconds
    float flicker;    // 0 = still, 1 = full flame movement
};
layout(binding = 1) uniform sampler2D source;

vec3 rgb2hsv(vec3 c) {
    vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
    vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
    vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
    float d = q.x - min(q.w, q.y);
    float e = 1.0e-10;
    return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

vec3 hsv2rgb(vec3 c) {
    vec3 p = abs(fract(c.xxx + vec3(0.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0);
    return c.z * mix(vec3(1.0), clamp(p - 1.0, 0.0, 1.0), c.y);
}

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
               mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}

// how much a pixel is fire (or empty air around it): bright and coloured, or transparent
float fireness(vec4 px) {
    if (px.a < 0.05) return 1.0;
    vec3 c = px.rgb / px.a;
    vec3 h = rgb2hsv(c);
    return smoothstep(0.30, 0.55, h.z) * smoothstep(0.15, 0.35, h.y);
}

void main() {
    vec2 uv = qt_TexCoord0;
    vec4 here = texture(source, uv);

    // rising wobble: the noise field scrolls up, two octaves
    float t = time;
    vec2 q = vec2(uv.x * 14.0, uv.y * 9.0 + t * 2.6);
    float nx = noise(q) + 0.5 * noise(q * 2.1 + 7.3) - 0.75;
    float ny = noise(q + 31.7) + 0.5 * noise(q * 2.3 + 2.9) - 0.75;
    vec2 off = vec2(nx * 0.016, ny * 0.012 + 0.004) * flicker;
    vec4 there = texture(source, uv + off);
    // only fire moves: never pull the dark suit or the white eye around
    float m = fireness(here) * fireness(there);
    vec4 px = mix(here, there, m);

    if (px.a <= 0.0) { fragColor = vec4(0.0); return; }
    vec3 c = px.rgb / px.a;                       // un-premultiply
    vec3 hsv = rgb2hsv(c);
    vec3 th = rgb2hsv(target.rgb);
    // fire breathes a little brighter and dimmer
    float glow = 1.0 + (noise(vec2(uv.x * 6.0, uv.y * 4.0 + t * 1.7)) - 0.5) * 0.25 * flicker;
    float isFire = smoothstep(0.15, 0.35, hsv.y) * smoothstep(0.3, 0.6, hsv.z);
    hsv.z = min(1.0, hsv.z * mix(1.0, glow, isFire));
    // pale theme colours (frost) give pale, icy flames; vivid ones keep the flames vivid
    float satK = clamp(th.y / 0.55, 0.45, 1.0);
    vec3 moved = hsv2rgb(vec3(th.x, hsv.y * satK, hsv.z));
    float w = smoothstep(0.12, 0.30, hsv.y) * step(0.02, th.y);
    c = mix(hsv2rgb(hsv), moved, w);
    fragColor = vec4(c * px.a, px.a) * qt_Opacity;
}
