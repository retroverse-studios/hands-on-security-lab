#!/usr/bin/env python3
"""Draws the painting at the top of the landing page and puts it in index.html.

    python3 tools/make_scene.py index.html

It replaces the page's <svg class="scene">. The painting is box art: three
walls in the cartridge's colours, a vault, and an attacker far grander than
the red block the cartridge draws. The moving parts are CSS in index.html.
"""
import random, sys
random.seed(2600)
W, H, HZ = 1600, 770, 360
o = []
A = o.append
A(f'<svg class="scene" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice" aria-hidden="true" focusable="false">')
A('''<defs>
<linearGradient id="gSun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff59a"/><stop offset=".45" stop-color="#ffb000"/><stop offset="1" stop-color="#ff2e88"/></linearGradient>
<mask id="mSun"><rect width="1600" height="770" fill="#fff"/><rect y="250" width="1600" height="6"/><rect y="278" width="1600" height="10"/><rect y="308" width="1600" height="14"/><rect y="340" width="1600" height="20"/></mask>
<radialGradient id="gHalo"><stop offset="0" stop-color="#ffb000" stop-opacity=".55"/><stop offset="1" stop-color="#ff2e88" stop-opacity="0"/></radialGradient>
<linearGradient id="gGround" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a0a66"/><stop offset=".25" stop-color="#190436"/><stop offset="1" stop-color="#06000f"/></linearGradient>
<linearGradient id="gA" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8ff5d6"/><stop offset=".35" stop-color="#429e82"/><stop offset="1" stop-color="#174a3b"/></linearGradient>
<linearGradient id="gB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9aa0ff"/><stop offset=".35" stop-color="#4248c8"/><stop offset="1" stop-color="#171a5c"/></linearGradient>
<linearGradient id="gC" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0a8ff"/><stop offset=".35" stop-color="#9246c0"/><stop offset="1" stop-color="#3b125a"/></linearGradient>
<linearGradient id="gGold" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff6b8"/><stop offset=".5" stop-color="#f0a030"/><stop offset="1" stop-color="#7a4300"/></linearGradient>
<radialGradient id="gVault"><stop offset="0" stop-color="#fff3a8" stop-opacity=".9"/><stop offset=".4" stop-color="#ffb000" stop-opacity=".35"/><stop offset="1" stop-color="#ffb000" stop-opacity="0"/></radialGradient>
<radialGradient id="gFoe"><stop offset="0" stop-color="#ff3b4f" stop-opacity=".85"/><stop offset="1" stop-color="#ff3b4f" stop-opacity="0"/></radialGradient>
<linearGradient id="gTrail" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="600" y2="-270"><stop offset="0" stop-color="#ffd0a0" stop-opacity=".95"/><stop offset=".12" stop-color="#ff3b4f" stop-opacity=".8"/><stop offset="1" stop-color="#ff2e88" stop-opacity="0"/></linearGradient>
<linearGradient id="gLight" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#bff" stop-opacity="0"/></linearGradient>
<pattern id="pPlug" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="4" fill="#eaffff"/></pattern>
<filter id="fGlow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>
<filter id="fSoft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
</defs>''')
# stars
for i in range(95):
    x, y, r = random.randint(0, W), random.randint(0, 330), random.choice((1, 1, 1.4, 1.4, 2, 2.6))
    A(f'<circle class="s{i % 3 + 1}" cx="{x}" cy="{y}" r="{r}"/>')
# lightning
A('<polyline class="bolt" points="255,0 232,92 272,122 226,222 264,252 240,345" fill="none" stroke="#e8fbff" stroke-width="4" stroke-linejoin="bevel"/>')
A('<polyline class="bolt b2" points="1420,0 1440,70 1402,104 1452,190 1418,228 1436,330" fill="none" stroke="#e8fbff" stroke-width="3" stroke-linejoin="bevel"/>')
# sun
A('<circle cx="800" cy="300" r="330" fill="url(#gHalo)"/>')
A('<circle cx="800" cy="290" r="205" fill="url(#gSun)" mask="url(#mSun)"/>')
# mountains
A('<polygon points="0,360 0,292 90,246 172,300 262,226 344,308 432,276 540,360" fill="#22064d"/>')
A('<polygon points="1600,360 1600,286 1512,238 1420,304 1332,246 1242,314 1152,284 1060,360" fill="#22064d"/>')
A('<polygon points="0,360 0,322 120,286 230,336 330,300 420,360" fill="#12022c"/><polygon points="1600,360 1600,318 1470,280 1370,334 1270,302 1180,360" fill="#12022c"/>')
# ground and grid
A(f'<rect y="{HZ}" width="{W}" height="{H - HZ}" fill="url(#gGround)"/>')
for k in range(-14, 15):
    A(f'<line x1="800" y1="{HZ}" x2="{800 + k * 250}" y2="{H}" stroke="#ff2e88" stroke-width="2" opacity=".5"/>')
for i in range(8):
    A(f'<line class="gh" x1="0" x2="{W}" y1="{HZ}" y2="{HZ}" style="animation-delay:-{i * 0.4:.1f}s"/>')
A(f'<rect y="{HZ - 3}" width="{W}" height="6" fill="#ffd0f0" filter="url(#fSoft)"/>')
# searchlights
for cls, x, y in (("sl", 300, 452), ("sl sl2", 1300, 452)):
    A(f'<g transform="translate({x} {y})"><polygon class="{cls}" points="-5,0 5,0 36,-600 -36,-600" fill="url(#gLight)" opacity=".7"/></g>')

def wall(y, h, x0, x1, d, grad, lite, dark, gaps, mw):
    segs, x = [], x0
    for cx, hw, plugged in sorted(gaps):
        segs.append((x, cx - hw)); x = cx + hw
    segs.append((x, x1))
    A(f'<rect x="{x0}" y="{y + h - 8}" width="{x1 - x0}" height="16" fill="{lite}" opacity=".55" filter="url(#fGlow)"/>')
    for a, b in segs:
        ta, tb = a + (800 - a) * .03, b + (800 - b) * .03
        A(f'<polygon points="{a},{y} {b},{y} {tb:.0f},{y - d} {ta:.0f},{y - d}" fill="{lite}"/>')
        A(f'<rect x="{a}" y="{y}" width="{b - a}" height="{h}" fill="url(#{grad})"/>')
        m = a + 6
        while m + mw <= b - 4:                         # battlements
            A(f'<rect x="{m}" y="{y - d - mw * .5:.0f}" width="{mw}" height="{mw * .5 + d:.0f}" fill="{lite}"/>')
            A(f'<rect x="{m}" y="{y - 2}" width="{mw}" height="2" fill="{dark}" opacity=".5"/>')
            m += mw * 2
        for f in (.36, .68):                           # courses of stone
            A(f'<rect x="{a}" y="{y + h * f:.0f}" width="{b - a}" height="2" fill="{dark}" opacity=".55"/>')
        A(f'<rect x="{a}" y="{y + h - 3}" width="{b - a}" height="3" fill="#fff" opacity=".5"/>')
    for cx, hw, plugged in gaps:
        if plugged:
            A(f'<g class="plug"><rect x="{cx - hw}" y="{y}" width="{hw * 2}" height="{h}" fill="#2ee6ff" opacity=".7" filter="url(#fGlow)"/>'
              f'<rect x="{cx - hw}" y="{y}" width="{hw * 2}" height="{h}" fill="url(#pPlug)"/>'
              f'<rect x="{cx - hw + 1}" y="{y + 1}" width="{hw * 2 - 2}" height="{h - 2}" fill="none" stroke="#2ee6ff" stroke-width="2"/></g>')

# the beam runs from the attacker (1010,110) to the vault (800,640)
bx = lambda yy: 1010 - 210 * (yy - 110) / 570
wall(375, 44, 400, 1200, 12, "gA", "#8ff5d6", "#0d2f25", [(470, 26, 1), (610, 26, 0), (745, 26, 1), (round(bx(397)), 34, 0), (1105, 26, 1)], 16)
wall(452, 60, 300, 1300, 16, "gB", "#9aa0ff", "#0d0f3d", [(395, 32, 1), (560, 32, 1), (705, 32, 0), (round(bx(482)), 40, 0), (1160, 32, 1)], 20)
wall(548, 76, 180, 1420, 20, "gC", "#e0a8ff", "#250a3a", [(330, 40, 1), (560, 40, 1), (round(bx(586)), 48, 0), (1190, 40, 0)], 26)
# the vault
A('<g transform="translate(800 690)"><circle r="190" fill="url(#gVault)"/><g class="rays">')
for i in range(12):
    A(f'<polygon points="0,0 -13,-250 13,-250" transform="rotate({i * 30})" fill="#ffe27a" opacity=".16"/>')
A('</g><rect x="-74" y="-46" width="148" height="98" rx="8" fill="url(#gGold)" stroke="#fff6b8" stroke-width="3"/>'
  '<rect x="-60" y="-32" width="120" height="70" rx="4" fill="none" stroke="#7a4300" stroke-width="3"/>'
  '<circle r="22" fill="#7a4300"/><circle r="15" fill="url(#gGold)"/>'
  '<path d="M0-22V22M-22 0H22M-15.5-15.5 15.5 15.5M-15.5 15.5 15.5-15.5" stroke="#7a4300" stroke-width="3"/><circle r="5" fill="#fff6b8"/></g>')
# the beam, and where it lands
A('<line class="beam" x1="1010" y1="110" x2="808" y2="664" stroke="#ff3b4f" stroke-width="18" opacity=".8" filter="url(#fGlow)"/>')
A('<line class="beam" x1="1010" y1="110" x2="808" y2="664" stroke="#ff3b4f" stroke-width="7"/>')
A('<line x1="1010" y1="110" x2="808" y2="664" stroke="#fff" stroke-width="2.5"/>')
A('<polygon class="zap" points="808,630 816,654 840,650 822,666 836,688 812,678 798,698 796,674 772,670 794,658 786,636 804,650" fill="#fff" stroke="#ffb000" stroke-width="2"/>')
# the attacker
A('<g transform="translate(1010 110)"><g class="foe">'
  '<polygon points="-22,-30 30,22 640,-250 600,-292" fill="url(#gTrail)"/>'
  '<path d="M60-52 420-214M96-30 360-150M40-66 300-186" stroke="#fff" stroke-width="2" opacity=".55"/>'
  '<circle r="92" fill="url(#gFoe)"/>'
  '<polygon points="-30,-30 30,-30 46,-46 -14,-46" fill="#ff9aa2"/><polygon points="30,-30 46,-46 46,14 30,30" fill="#9c1027"/>'
  '<rect x="-30" y="-30" width="60" height="60" fill="#ff3b4f" stroke="#fff" stroke-width="2"/>'
  '<rect x="-22" y="-22" width="18" height="10" fill="#fff" opacity=".85"/></g></g>')
A('</svg>')
svg = "\n".join(o)
p = sys.argv[1]
s = open(p).read()
a, b = s.find('<svg class="scene"'), s.find('</svg>')
if a >= 0:
    s = s[:a] + svg + s[b + 6:]
else:
    assert "<!--SCENE-->" in s
    s = s.replace("<!--SCENE-->", svg)
open(p, "w").write(s)
print(len(svg), "bytes of scene;", len(s), "bytes of page")
