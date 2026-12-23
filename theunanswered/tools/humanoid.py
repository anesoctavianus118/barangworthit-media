"""Figur humanoid 2D berlapis untuk The Unanswered (siluet realistis, bukan stick-figure).

walker(x, y, h, t, phase=0, facing=1, coat="#141a26", rim="#ffcf7a", rim_k=0.0, panic=0.0, view="side")
  - h: tinggi badan dalam px (proporsi ±7,5 kepala).
  - Siklus jalan: paha/betis & lengan atas/bawah berengsel (lutut & siku menekuk), pinggul naik-turun,
    badan condong, kepala mengangguk halus, napas, mantel & syal berkibar mengikuti langkah.
  - panic 0..1: langkah lebih cepat & lebar, badan condong ke depan, lengan mengayun lebar (lari ketakutan).
  - rim: garis cahaya tepi (dari lentera/bulan) agar figur terpisah dari latar.
  - view="back": tampak belakang (berjalan menjauh) — kaki & lengan bergantian kiri/kanan dengan sedikit skala.
Kembalikan string SVG. Wajah tidak digambar (tertutup bayangan/tudung) — lebih seram & hemat detail.
"""
import math


def _seg(x, y, ang, L):
    return x + math.sin(ang) * L, y + math.cos(ang) * L


def _limb(x, y, a1, a2, L1, L2, w1, w2, col):
    kx, ky = _seg(x, y, a1, L1)
    fx, fy = _seg(kx, ky, a1 + a2, L2)
    return (f'<path d="M{x:.1f},{y:.1f} L{kx:.1f},{ky:.1f} L{fx:.1f},{fy:.1f}" stroke="{col}" stroke-width="{w1:.1f}" '
            f'stroke-linecap="round" stroke-linejoin="round" fill="none"/>'
            f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="{w2*0.55:.1f}" fill="{col}"/>'), (fx, fy)


def walker(x, y, h, t, phase=0.0, facing=1, coat="#141a26", rim="#ffcf7a", rim_k=0.0, panic=0.0, view="side", scarf="#5a2a22", stand=False):
    """stand=True: berdiri (kaki lurus, lengan menggantung, napas & bobot bergeser, mantel tertiup angin)."""
    u = h / 7.5                      # satuan kepala
    spd = 5.2 + 3.5 * panic
    p = t * spd + phase
    s = math.sin(p); c = math.cos(p)
    lean = math.radians(4 + 14 * panic) * facing
    bob = abs(math.sin(p)) * u * 0.18 * (1 + panic)
    if stand:
        lean = math.radians(2 + 1.5 * math.sin(t * 0.7 + phase)) * facing; bob = 0.0
    breath = math.sin(t * 2.2 + phase) * u * 0.03
    hipx, hipy = x, y - 3.9 * u + bob
    neckx = hipx + math.sin(lean) * 2.9 * u
    necky = hipy - math.cos(lean) * 2.9 * u + breath
    out = []
    stride = (0.42 + 0.25 * panic)
    # kaki belakang lalu depan (yang jauh digelapkan)
    for side, ph in ((-1, math.pi), (1, 0.0)):
        sw = math.sin(p + ph)
        a1 = -stride * sw * facing
        knee = max(0.0, math.sin(p + ph + 1.4)) * (0.55 + 0.35 * panic)
        a2 = -knee * facing   # lutut menekuk: betis ke belakang
        if stand:
            a1 = side * 0.07 * facing + 0.02 * math.sin(t * 0.9 + phase); a2 = -0.03 * facing
        col = coat if side == 1 else "#0b0f18"
        if view == "back":
            a1 *= 0.35; a2 *= 0.5
            off = side * u * 0.28
        else:
            off = 0
        seg, foot = _limb(hipx + off, hipy, a1, a2, 2.0 * u, 2.0 * u, u * 0.62, u * 0.5, col)
        out.append(seg)
        out.append(f'<ellipse cx="{foot[0]+facing*u*0.25:.1f}" cy="{foot[1]:.1f}" rx="{u*0.42:.1f}" ry="{u*0.16:.1f}" fill="{col}"/>')
    # mantel panjang (trapesium berkibar)
    flutter = math.sin(p * 2 + 0.7) * u * 0.25 * (1 + panic)
    if stand:
        flutter = math.sin(t * 3.1 + phase) * u * 0.18
    bx = neckx - facing * u * 0.1
    coat_path = (f'M{neckx-u*0.55:.1f},{necky+u*0.15:.1f} Q{neckx-u*0.95:.1f},{necky+u*0.35:.1f} {neckx-u*0.85:.1f},{necky+u*1.2:.1f} '
                 f'Q{hipx-u*0.7:.1f},{hipy-u*0.4:.1f} {hipx-u*0.9+flutter*0.3:.1f},{hipy+u*1.25:.1f} '
                 f'Q{hipx:.1f},{hipy+u*1.45:.1f} {hipx+u*0.95+flutter*facing:.1f},{hipy+u*1.15:.1f} '
                 f'Q{hipx+u*0.7:.1f},{hipy-u*0.4:.1f} {neckx+u*0.85:.1f},{necky+u*1.2:.1f} '
                 f'Q{neckx+u*0.95:.1f},{necky+u*0.35:.1f} {neckx+u*0.55:.1f},{necky+u*0.15:.1f} Z')
    out.append(f'<path d="{coat_path}" fill="{coat}"/>')
    # lengan (belakang gelap, depan)
    for side, ph in ((-1, 0.0), (1, math.pi)):
        sw = math.sin(p + ph)
        a1 = (0.35 + 0.35 * panic) * sw * facing + lean
        a2 = (0.35 + 0.55 * panic) * facing * (0.7 + 0.3 * sw)   # siku menekuk ke depan
        if stand:
            a1 = lean * 0.3 + side * 0.07 * facing + 0.03 * math.sin(t * 1.1 + phase + side); a2 = 0.16 * facing
        col = coat if side == 1 else "#0b0f18"
        seg, hand = _limb(neckx, necky + u * 0.35, a1, a2, 1.45 * u, 1.35 * u, u * 0.46, u * 0.4, col)
        out.insert(0 if side == -1 else len(out), seg)
    # syal berkibar
    sc = math.sin((t * 2.6 + phase) if stand else p * 1.5) * u * 0.4
    if stand:   # syal menggantung di dada, ujungnya bergoyang tertiup angin (tidak terbaca sebagai lengan)
        out.append(f'<path d="M{neckx-u*0.3:.1f},{necky+u*0.15:.1f} Q{neckx-facing*u*0.55:.1f},{necky+u*0.9:.1f} {neckx-facing*u*(0.45+0.25*math.sin(t*2.6+phase)):.1f},{necky+u*1.7:.1f}" '
                   f'stroke="{scarf}" stroke-width="{u*0.2:.1f}" stroke-linecap="round" fill="none"/>')
    else:
      out.append(f'<path d="M{neckx-u*0.35:.1f},{necky+u*0.15:.1f} Q{neckx-facing*u*1.2:.1f},{necky+u*0.3+sc:.1f} {neckx-facing*u*1.4:.1f},{necky+u*0.9+sc*1.2:.1f}" '
                 f'stroke="{scarf}" stroke-width="{u*0.2:.1f}" stroke-linecap="round" fill="none"/>')
    # kepala bertudung + leher
    hx = neckx + math.sin(lean) * u * 0.6 + math.sin(p * 2) * u * 0.04
    hy = necky - u * 0.75
    out.append(f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="{u*0.55:.1f}" ry="{u*0.65:.1f}" fill="{coat}"/>')
    out.append(f'<path d="M{hx-u*0.62:.1f},{hy+u*0.1:.1f} Q{hx:.1f},{hy-u*1.05:.1f} {hx+u*0.62:.1f},{hy+u*0.1:.1f}" fill="#0d121c"/>')
    body = "".join(out)
    rimg = ""
    if rim_k > 0:
        dx = facing * u * 0.09; dy = -u * 0.05
        import re
        rb = re.sub(r'(fill|stroke)="#[0-9a-fA-F]{6}"', lambda m: f'{m.group(1)}="{rim}"', body)
        rimg = f'<g transform="translate({dx:.1f},{dy:.1f})" opacity="{rim_k:.2f}">{rb}</g>'
    # bayangan di tanah
    shadow = f'<ellipse cx="{x+facing*u*0.6:.1f}" cy="{y+u*0.05:.1f}" rx="{u*1.6:.1f}" ry="{u*0.28:.1f}" fill="#000" opacity=".28"/>'
    return shadow + rimg + body
