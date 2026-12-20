#!/usr/bin/env python3
"""Mesin animasi video barangworthit (1080x1920, 30 fps).

Pakai:  python3 anim.py spec.json out_video_only.mp4
Lalu tambahkan musik dengan make_music.py memakai waktu transisi yang dicetak skrip ini.

spec.json:
{
  "hook":  {"lines": ["Lemari baju", "sempit?"], "box": ["3 trik muat", "lebih banyak"], "sub": "tanpa beli lemari baru"},
  "tips":  [ {"title": ["Lipat baju", "berdiri"], "desc": "Susun seperti map...", "ill": "<g>...SVG 920x760...</g>"}, ... ],
  "outro": {"lines": ["Follow buat barang", "rumah yang beneran"]}
}
Ilustrasi ("ill") digambar di kotak 920x760 (titik 0,0 = kiri atas kartu). Elemen dengan
class="pop" muncul berurutan dengan efek mantul; sisanya muncul bersama kartu.
"""
import json, math, re, subprocess, sys

W, H, FPS = 1080, 1920, 30
BG, MINT, SKY, INK, WHITE, MUTED = "#0b1424", "#3cf0c0", "#18b8e8", "#0a2b33", "#f4f8ff", "#9fb0cf"
HOOK_T, TIP_T, OUTRO_T = 2.8, 3.4, 2.8

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def ease_back(t, s=1.9):
    t = clamp(t); t -= 1; return t * t * ((s + 1) * t + s) + 1
def prog(t, start, dur): return clamp((t - start) / dur)
def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def wrap(text, n):
    words, rows, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > n and cur: rows.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    rows.append(cur); return rows

DEFS = f'''<defs>
<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{MINT}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>
<radialGradient id="glow" cx="0.85" cy="0.1" r="0.7"><stop offset="0" stop-color="{MINT}" stop-opacity=".22"/><stop offset="1" stop-color="{MINT}" stop-opacity="0"/></radialGradient>
<radialGradient id="glow2" cx="0.05" cy="0.75" r="0.6"><stop offset="0" stop-color="#a78bfa" stop-opacity=".16"/><stop offset="1" stop-color="#a78bfa" stop-opacity="0"/></radialGradient>
</defs>'''

def frame(inner, t_global, progress=None, shake=0.0):
    # latar dengan glow yang bergerak pelan
    gx = 0.85 + 0.05 * math.sin(t_global * 0.7)
    bar = ""
    if progress is not None:
        k, n, p = progress
        segw = (W - 160 - (n - 1) * 14) / n
        for i in range(n):
            x = 80 + i * (segw + 14)
            bar += f'<rect x="{x:.1f}" y="170" width="{segw:.1f}" height="12" rx="6" fill="#22304f"/>'
            fill = 1.0 if i < k - 1 else (p if i == k - 1 else 0)
            if fill > 0:
                bar += f'<rect x="{x:.1f}" y="170" width="{segw*fill:.1f}" height="12" rx="6" fill="{MINT}"/>'
    dx = shake * math.sin(t_global * 90) * 8
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{DEFS}'
            f'<rect width="{W}" height="{H}" fill="{BG}"/>'
            f'<g transform="translate({(gx-0.85)*W:.1f},0)"><rect x="-200" width="{W+400}" height="{H}" fill="url(#glow)"/></g>'
            f'<rect width="{W}" height="{H}" fill="url(#glow2)"/>{bar}'
            f'<text x="80" y="128" font-family="Inter" font-size="34" font-weight="700" fill="{MUTED}">@barangworthit.id</text>'
            f'<g transform="translate({dx:.1f},0)">{inner}</g></svg>')

def words_line(x, y, text, size, weight, fill, t, start, per=0.07, anchor="start"):
    """Satu baris; tiap kata muncul berurutan (fade + naik)."""
    out = f'<text x="{x}" y="{y}" font-family="Inter" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{-size*0.025:.1f}" xml:space="preserve">'
    ws = text.split()
    for i, w in enumerate(ws):
        p = ease_out(prog(t, start + i * per, 0.22))
        out += f'<tspan opacity="{p:.3f}">{esc(w)}</tspan>' + (' ' if i < len(ws) - 1 else '')
    out += '</text>'
    p0 = ease_out(prog(t, start, 0.3))
    return f'<g transform="translate(0,{(1-p0)*30:.1f})">{out}</g>'

def hook_scene(spec, t, tg):
    hs = int(min(170, 900 / (0.56 * max(len(x) for x in spec["lines"]))))
    s = ""
    for i, ln in enumerate(spec["lines"]):
        st = i * 0.25
        sc = ease_back(prog(t, st, 0.35))
        s += (f'<g transform="translate(80,{760 + i*hs*1.02:.0f}) scale({max(sc,0.001):.3f}) translate(-80,{-(760 + i*hs*1.02):.0f})" opacity="{clamp(sc):.3f}">'
              f'<text x="80" y="{760 + i*hs*1.02:.0f}" font-family="Inter" font-size="{hs}" font-weight="900" fill="{WHITE}" letter-spacing="{-hs*0.025:.1f}">{esc(ln)}</text></g>')
    bp = ease_back(prog(t, 0.75, 0.4), 1.4)
    if bp > 0:
        s += f'<g transform="translate(500,1160) scale({bp:.3f},{bp:.3f}) translate(-500,-1160)"><rect x="80" y="1010" width="840" height="300" rx="40" fill="url(#g)"/>'
        for i, ln in enumerate(spec["box"]):
            s += words_line(130, 1140 + i * 112, ln, 104, 900, INK, t, 0.95 + i * 0.18, 0.09)
        s += '</g>'
    s += words_line(80, 1430, spec.get("sub", ""), 54, 700, MUTED, t, 1.5)
    shake = 1.0 if 0.75 < t < 0.95 else 0.0
    return frame(s, tg, shake=shake)

def tip_scene(i, n, tip, t, tg):
    s = ""
    bp = ease_back(prog(t, 0.0, 0.35), 2.2)
    s += (f'<g transform="translate(155,335) scale({max(bp,0.001):.3f}) rotate({(1-bp)*-25:.1f}) translate(-155,-335)">'
          f'<rect x="80" y="260" width="150" height="150" rx="36" fill="url(#g)"/>'
          f'<text x="155" y="372" font-family="Inter" font-size="110" font-weight="900" fill="{INK}" text-anchor="middle">{i}</text></g>')
    title = [x for x in tip["title"] if x]
    for k, ln in enumerate(title):
        s += words_line(80, 560 + k * 101, ln, 92, 900, WHITE, t, 0.15 + k * 0.2, 0.08)
    dy = 790 if len(title) > 1 else 700
    for k, ln in enumerate(wrap(tip["desc"], 30)):
        s += words_line(80, dy + k * 60, ln, 46, 600, MUTED, t, 0.55 + k * 0.12, 0.03)
    cp = ease_out(prog(t, 0.25, 0.45))
    if cp > 0:
        ill = tip["ill"]
        # elemen class="pop" muncul satu per satu dengan efek mantul
        pops = list(re.finditer(r'<g class="pop"([^>]*)>', ill))
        for j, m in enumerate(reversed(pops)):
            idx = len(pops) - 1 - j
            pp = ease_back(prog(t, 0.6 + idx * 0.22, 0.4), 2.0)
            cx, cy = 460, 380
            mm = re.search(r'data-c="([\d.]+),([\d.]+)"', m.group(1))
            if mm: cx, cy = float(mm.group(1)), float(mm.group(2))
            rep = f'<g class="pop"{m.group(1)} opacity="{clamp(pp):.3f}" transform="translate({cx},{cy}) scale({max(pp,0.001):.3f}) translate({-cx},{-cy})">'
            ill = ill[:m.start()] + rep + ill[m.end():]
        s += (f'<g transform="translate(0,{(1-cp)*220:.1f})" opacity="{cp:.3f}">'
              f'<rect x="80" y="960" width="920" height="760" rx="48" fill="#131c31" stroke="#22304f" stroke-width="3"/>'
              f'<g transform="translate(80,960)">{ill}</g></g>')
    return frame(s, tg, progress=(i, n, ease_out(prog(t, 0.1, TIP_T - 0.4))))

def logo(cx, cy, size):
    k = size / 1080
    return f'''<g transform="translate({cx - size/2},{cy - size/2}) scale({k})">
<rect width="1080" height="1080" rx="240" fill="url(#g)"/>
<path d="M540 215 L800 430 Q812 440 812 456 L812 690 Q812 720 782 720 L298 720 Q268 720 268 690 L268 456 Q268 440 280 430 Z" fill="#fff" stroke="#fff" stroke-width="36" stroke-linejoin="round"/>
<path d="M420 500 L510 590 L670 430" fill="none" stroke="{INK}" stroke-width="58" stroke-linecap="round" stroke-linejoin="round"/>
<text x="540" y="870" text-anchor="middle" font-family="Inter" font-weight="900" font-size="128" fill="{INK}" letter-spacing="-4">worth it!</text></g>'''

def outro_scene(spec, t, tg):
    lp = ease_back(prog(t, 0, 0.5), 1.8)
    s = f'<g transform="translate(540,620) scale({max(lp,0.001):.3f}) rotate({(1-lp)*12:.1f}) translate(-540,-620)">{logo(540, 620, 420)}</g>'
    for k, ln in enumerate(spec["lines"]):
        s += words_line(540, 1000 + k * 85, ln, 74, 900, WHITE, t, 0.4 + k * 0.2, 0.07, "middle")
    wp = ease_back(prog(t, 1.0, 0.4), 2.0)
    s += (f'<g transform="translate(540,1170) scale({max(wp,0.001):.3f}) translate(-540,-1170)" opacity="{clamp(wp):.3f}">'
          f'<text x="540" y="1200" font-family="Inter" font-size="110" font-weight="900" fill="url(#g)" text-anchor="middle" letter-spacing="-3">worth it!</text></g>')
    s += words_line(540, 1330, "Simpan video ini biar nggak lupa", 44, 600, MUTED, t, 1.4, 0.05, "middle")
    # 0,3 dtk terakhir memudar ke latar, supaya loop ke awal terasa mulus
    fade = prog(t, OUTRO_T - 0.3, 0.3)
    if fade > 0:
        s += f'<rect width="{W}" height="{H}" fill="{BG}" opacity="{fade:.3f}"/>'
    return frame(s, tg)

def main(spec_path, out):
    spec = json.load(open(spec_path))
    scenes = [("hook", HOOK_T)] + [("tip", TIP_T)] * len(spec["tips"]) + [("outro", OUTRO_T)]
    total = sum(d for _, d in scenes)
    cuts, acc = [], 0.0
    for _, d in scenes[:-1]:
        acc += d; cuts.append(round(acc, 2))
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "png", "-i", "-",
                           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS), out + ".tmp.mp4"],
                          stdin=subprocess.PIPE)
    nframes = int(round(total * FPS))
    for f in range(nframes):
        tg = f / FPS
        acc, idx = 0.0, 0
        for idx, (_, d) in enumerate(scenes):
            if tg < acc + d: break
            acc += d
        t = tg - acc
        kind = scenes[idx][0]
        if kind == "hook": svg = hook_scene(spec["hook"], t, tg)
        elif kind == "tip": svg = tip_scene(idx, len(spec["tips"]), spec["tips"][idx - 1], t, tg)
        else: svg = outro_scene(spec["outro"], t, tg)
        png = subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), "-f", "png"], input=svg.encode(), capture_output=True, check=True).stdout
        ff.stdin.write(png)
    ff.stdin.close(); ff.wait()
    if ff.returncode != 0: sys.exit("ffmpeg gagal")
    import os; os.replace(out + ".tmp.mp4", out)
    print(json.dumps({"duration": round(total, 2), "cuts": cuts}))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
