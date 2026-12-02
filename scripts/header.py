"""Gera assets/header.svg (nome + chuva de código). Rode: python3 scripts/header.py"""
import random
from pathlib import Path

ACC, TXT, DIM, BG, BORDER = "#38bdf8", "#e6edf3", "#8b949e", "#0b0f14", "#21262d"
MONO = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',monospace"
SANS = "'Segoe UI',Inter,-apple-system,Helvetica,Arial,sans-serif"
W, H = 880, 230
CHARS = "01アイウエオカキクケコサシスセソタ0x1f$#{}<>/\\=+*ABCDEF0123456789"

random.seed(7)
cols = []
for x in range(470, W - 6, 15):
    n = random.randint(9, 17)
    s = [random.choice(CHARS) for _ in range(n)]
    dur = random.uniform(5.5, 11)
    off = random.uniform(0, dur)
    spans = []
    for i, c in enumerate(s):
        head = i == n - 1
        op = 1 if head else 0.12 + 0.6 * (i / n) ** 1.6
        fill = "#e0f2fe" if head else ACC
        c = c.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        spans.append(f'<tspan x="{x}" dy="15" fill="{fill}" fill-opacity="{op:.2f}">{c}</tspan>')
    span_h = n * 15
    cols.append(
        f'<text font-family="{MONO}" font-size="12" text-anchor="middle">{"".join(spans)}'
        f'<animateTransform attributeName="transform" type="translate" values="0 {-span_h};0 {H + 10}" '
        f'dur="{dur:.2f}s" begin="-{off:.2f}s" repeatCount="indefinite"/></text>')

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
  <defs>
    <clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath>
    <linearGradient id="fadeL" x1="0" x2="1">
      <stop offset="0" stop-color="{BG}"/><stop offset=".5" stop-color="{BG}"/>
      <stop offset=".72" stop-color="{BG}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="fadeV" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{BG}"/><stop offset=".18" stop-color="{BG}" stop-opacity="0"/>
      <stop offset=".82" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/>
    </linearGradient>
    <radialGradient id="glow" cx="50%" cy="50%" r="50%">
      <stop offset="0" stop-color="{ACC}" stop-opacity=".14"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="type">
      <rect x="64" y="140" width="0" height="30">
        <animate attributeName="width" begin="1.1s" dur="1.6s" values="0;36;72;108;144;180;216;252;288;324;360;400" calcMode="discrete" fill="freeze"/>
      </rect>
    </clipPath>
  </defs>
  <g clip-path="url(#card)">
    <rect width="{W}" height="{H}" fill="{BG}"/>
    <circle cx="700" cy="115" r="260" fill="url(#glow)"/>
    <g>
      {chr(10).join("      " + c for c in cols).strip()}
    </g>
    <rect width="{W}" height="{H}" fill="url(#fadeL)"/>
    <rect width="{W}" height="{H}" fill="url(#fadeV)"/>

    <text x="64" y="66" font-family="{MONO}" font-size="13" fill="{DIM}" letter-spacing="2" opacity="0">// HELLO, WORLD<animate attributeName="opacity" from="0" to="1" begin="0.1s" dur="0.6s" fill="freeze"/></text>
    <text x="62" y="124" font-family="{SANS}" font-size="54" font-weight="800" fill="{TXT}" letter-spacing="-1" opacity="0">Luiz Fernando<animate attributeName="opacity" from="0" to="1" begin="0.3s" dur="0.8s" fill="freeze"/><animateTransform attributeName="transform" type="translate" from="0 12" to="0 0" begin="0.3s" dur="0.8s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></text>
    <g font-family="{SANS}" font-size="54" font-weight="800" letter-spacing="-1" opacity="0">
      <text x="62" y="124" fill="#f43f5e">Luiz Fernando<animateTransform attributeName="transform" type="translate" values="0 0;-4 0;3 -1;-2 1;0 0" keyTimes="0;.25;.5;.75;1" dur="0.35s" repeatCount="indefinite"/></text>
      <text x="62" y="124" fill="{ACC}">Luiz Fernando<animateTransform attributeName="transform" type="translate" values="0 0;4 1;-3 0;2 -1;0 0" keyTimes="0;.25;.5;.75;1" dur="0.35s" repeatCount="indefinite"/></text>
      <text x="62" y="124" fill="{TXT}">Luiz Fernando</text>
      <animate attributeName="opacity" values="0;0;.85;0;.85;0;0" keyTimes="0;.86;.865;.875;.88;.89;1" dur="7s" begin="2s" repeatCount="indefinite"/>
    </g>
    <text x="64" y="160" font-family="{MONO}" font-size="17" fill="{ACC}" clip-path="url(#type)">&gt; cybersecurity · linux · redes</text>
    <rect x="64" y="186" height="2" width="0" fill="{ACC}" rx="1"><animate attributeName="width" from="0" to="56" begin="2.7s" dur="0.6s" fill="freeze"/></rect>
    <g font-family="{MONO}" font-size="11" opacity="0">
      <animate attributeName="opacity" from="0" to="1" begin="3.2s" dur="0.6s" fill="freeze"/>
      <circle cx="140" cy="187" r="4" fill="{ACC}"><animate attributeName="opacity" values="1;.25;1" dur="1.6s" repeatCount="indefinite"/></circle>
      <text x="152" y="191" fill="{DIM}" letter-spacing="1">STATUS: APRENDENDO</text>
    </g>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="none" stroke="{BORDER}"/>
</svg>
'''
out = Path(__file__).resolve().parent.parent / "assets" / "header.svg"
out.write_text(svg, encoding="utf-8")
print("ok:", out, len(cols), "colunas")
