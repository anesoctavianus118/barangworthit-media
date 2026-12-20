import json
MINT, MUTED = "#3cf0c0", "#9fb0cf"

def cap(t, y=700):
    return f'<text x="460" y="{y}" font-family="Inter" font-size="36" font-weight="700" fill="{MUTED}" text-anchor="middle">{t}</text>'

# 1) Rak di atas kloset
ill1 = ('<rect x="80" y="60" width="760" height="600" rx="20" fill="#16213a"/>'
        '<path d="M330 640 L330 520 Q330 480 370 480 L550 480 Q590 480 590 520 L590 640 Z" fill="#e8eefc"/>'
        '<rect x="350" y="380" width="220" height="110" rx="20" fill="#cbd5e1"/>'
        '<g class="pop" data-c="460,250"><rect x="250" y="230" width="420" height="20" rx="8" fill="#3a4d78"/>'
        '<rect x="250" y="120" width="420" height="20" rx="8" fill="#3a4d78"/>'
        '<rect x="250" y="120" width="16" height="130" fill="#3a4d78"/><rect x="654" y="120" width="16" height="130" fill="#3a4d78"/></g>'
        f'<g class="pop" data-c="330,190"><rect x="290" y="150" width="80" height="80" rx="14" fill="{MINT}"/></g>'
        '<g class="pop" data-c="440,195"><rect x="400" y="165" width="70" height="65" rx="12" fill="#fb7185"/></g>'
        '<g class="pop" data-c="560,185"><rect x="500" y="145" width="120" height="85" rx="16" fill="#ffd166"/></g>'
        + cap("ruang kosong di atas kloset jadi berguna"))

# 2) Rak sudut
ill2 = ('<path d="M460 80 L460 640" stroke="#3a4d78" stroke-width="6"/>'
        '<rect x="140" y="80" width="640" height="560" fill="none" stroke="#22304f" stroke-width="4"/>'
        + "".join(f'<g class="pop" data-c="460,{y}"><path d="M300 {y} L460 {y-60} L620 {y} L460 {y+40} Z" fill="#cbd5e1"/>'
                  f'<rect x="{410}" y="{y-60}" width="40" height="50" rx="8" fill="{c}"/><rect x="{470}" y="{y-50}" width="34" height="40" rx="8" fill="{c2}"/></g>'
                  for y, c, c2 in [(250, MINT, "#ffd166"), (420, "#fb7185", "#38bdf8"), (590, "#a78bfa", MINT)])
        + cap("sudut mati jadi tempat simpan", 720))

# 3) Wadah tempel dinding
ill3 = ('<rect x="100" y="70" width="720" height="580" rx="20" fill="#16213a"/>'
        + "".join(f'<rect x="{100+i*90}" y="70" width="2" height="580" fill="#22304f"/>' for i in range(1, 8))
        + "".join(f'<rect x="100" y="{70+j*90}" width="720" height="2" fill="#22304f"/>' for j in range(1, 7))
        + f'<g class="pop" data-c="300,300"><rect x="200" y="260" width="200" height="90" rx="16" fill="#e8eefc" fill-opacity=".2" stroke="#e8eefc" stroke-width="6"/>'
        f'<rect x="225" y="220" width="40" height="80" rx="10" fill="{MINT}"/><rect x="280" y="210" width="40" height="90" rx="10" fill="#fb7185"/><rect x="335" y="230" width="40" height="70" rx="10" fill="#ffd166"/></g>'
        '<g class="pop" data-c="620,320"><rect x="520" y="300" width="200" height="40" rx="14" fill="#e8eefc" fill-opacity=".2" stroke="#e8eefc" stroke-width="6"/>'
        '<ellipse cx="620" cy="292" rx="70" ry="18" fill="#38bdf8"/></g>'
        f'<g class="pop" data-c="460,500"><circle cx="460" cy="500" r="70" fill="none" stroke="{MINT}" stroke-width="12"/>'
        f'<path d="M425 500 L450 525 L500 475" fill="none" stroke="{MINT}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/></g>'
        + cap("tanpa bor, wastafel langsung lega", 720))

spec = {
  "hook": {"lines": ["Kamar mandi", "sempit?"], "box": ["3 trik biar", "terasa lega"], "sub": "tanpa renovasi"},
  "tips": [
    {"title": ["Pasang rak", "di atas kloset"], "desc": "Ruang kosong di dinding jadi tempat handuk, sabun, dan tisu.", "ill": ill1},
    {"title": ["Pakai rak", "sudut"], "desc": "Sudut yang biasanya kosong jadi tempat sampo dan sabun.", "ill": ill2},
    {"title": ["Wadah tempel", "di dinding"], "desc": "Pakai perekat, tanpa bor. Pinggiran wastafel langsung kosong.", "ill": ill3},
  ],
  "outro": {"lines": ["Follow buat barang", "rumah yang beneran"]},
}
json.dump(spec, open("spec.json", "w"))
print("ok")
