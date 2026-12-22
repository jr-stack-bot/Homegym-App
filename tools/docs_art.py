#!/usr/bin/env python3
"""Homegym @ Joschy – Gestaltung der Doku-Bilder (wird von tools/make_screenshots.py benutzt).

Enthält: Bildkarten mit Beschriftung, Titelbild, Social-Preview, Kurzfilm, Download-Knopf, Badges,
Funktions-Icons und das Technik-Schaubild. Schrift in SVG-Dateien liegt als Pfad vor, weil GitHub in
eingebundenen SVGs keine Schriften nachlädt. Farben und Formen stammen aus dem Design „Arc Blau“ der App.
"""
import base64, glob, html, io, os

from fontTools.misc.transform import Transform
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.environ.get('FONTS_DIR', os.path.join(REPO, 'tools', '.cache'))
BG, PANEL, LINE, FG, MUTED, ARC, ARC2 = '#03060b', '#07131e', '#1b4a5e', '#e6f6ff', '#8fb3c7', '#3ee6ff', '#0b9fd6'


def font_file(pkg, w, ext='woff'):
    hits = glob.glob(os.path.join(FONTS, f'fontsource-{pkg}-*', 'package', 'files', f'{pkg}-latin-{w}-normal.{ext}'))
    if not hits:
        raise SystemExit(f'Schrift fehlt: {pkg} {w}. Erst tools/build.sh fonts ausführen oder FONTS_DIR setzen.')
    return hits[0]


def font_css():
    out = ''
    for fam, pkg, ws in (('Rajdhani', 'rajdhani', (600, 700)), ('Instrument Sans', 'instrument-sans', (400, 600))):
        for w in ws:
            b = base64.b64encode(open(font_file(pkg, w, 'woff2'), 'rb').read()).decode()
            out += f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{b}) format('woff2')}}"
    return out


# ---------------------------------------------------------------- Bildkarten (Screenshot + Beschriftung)
CARD_W = 640


def round_mask(size, r):
    big = Image.new('L', (size[0] * 3, size[1] * 3), 0)
    ImageDraw.Draw(big).rounded_rectangle((0, 0, big.width - 1, big.height - 1), r * 3, fill=255)
    return big.resize(size, Image.LANCZOS)


def card(img, title):
    """Dunkle Karte mit runden Ecken (außen durchsichtig): passt auf helles und dunkles GitHub."""
    m, foot = 18, 84
    w = CARD_W - 2 * m
    shot = img.convert('RGB').resize((w, round(img.height * w / img.width)), Image.LANCZOS)
    out = Image.new('RGBA', (CARD_W, shot.height + m + foot), PANEL)
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((1, 1, out.width - 2, out.height - 2), 36, outline=LINE, width=3)
    out.paste(shot, (m, m), round_mask(shot.size, 22))
    f = ImageFont.truetype(font_file('rajdhani', 700), 50)
    assert d.textlength(title, font=f) <= w - 10, f'Beschriftung zu lang: {title}'
    d.text((CARD_W / 2, shot.height + m + foot / 2 - 2), title, font=f, fill=FG, anchor='mm')
    out.putalpha(round_mask(out.size, 36))
    return out


# ---------------------------------------------------------------- SVG mit Schrift als Pfad
_F = {}


def text_path(txt, x, y, size, fill, pkg='rajdhani', w=700, anchor='start', spacing=0):
    """Text als <path>. Gibt (svg, breite) zurück."""
    key = (pkg, w)
    if key not in _F:
        t = TTFont(font_file(pkg, w))
        _F[key] = (t.getGlyphSet(), t.getBestCmap(), t['head'].unitsPerEm)
    gs, cmap, upm = _F[key]
    s = size / upm
    names = [cmap[ord(c)] for c in txt]
    width = sum(gs[n].width * s + spacing for n in names) - spacing
    cx = x - (width / 2 if anchor == 'middle' else width if anchor == 'end' else 0)
    pen = SVGPathPen(gs, ntos=lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'))
    for n in names:
        gs[n].draw(TransformPen(pen, Transform(s, 0, 0, -s, cx, y)))
        cx += gs[n].width * s + spacing
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>', width


def svg(w, h, title, body, defs=''):
    t = html.escape(title)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{t}">'
            f'<!-- @ Joschy --><title>{t}</title>{"<defs>" + defs + "</defs>" if defs else ""}{body}</svg>\n')


def button(ver, mb):
    """Download-Knopf in der Form der App-Knöpfe (abgeschrägte Ecken)."""
    w, h, c = 440, 92, 20
    a, _ = text_path('App herunterladen', 104, 44, 34, '#03202b')
    b, _ = text_path(f'Homegym {ver} für Android, {mb} MB', 104, 70, 19, '#063647', 'instrument-sans', 600)
    ico = '<g fill="none" stroke="#03202b" stroke-width="5" stroke-linecap="square"><path d="M56 24v30M43 43l13 13 13-13M36 68h40"/></g>'
    return svg(w, h, f'Homegym {ver} herunterladen',
               f'<path fill="url(#g)" d="M{c} 0H{w}V{h - c}L{w - c} {h}H0V{c}Z"/>{ico}{a}{b}',
               '<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8ff3ff"/><stop offset=".35" stop-color="#3ee6ff"/><stop offset="1" stop-color="#25bfe6"/></linearGradient>')


def badge(label, value):
    lab, lw = text_path(label, 14, 20.5, 14, MUTED, 'instrument-sans', 400)
    val, vw = text_path(value, 14 + lw + 7, 20.5, 14, ARC, 'instrument-sans', 600)
    w = round(lw + vw + 35)
    return svg(w, 30, f'{label}: {value}', f'<path fill="{PANEL}" stroke="{LINE}" d="M8.5.5H{w - .5}V21.5L{w - 8.5} 29.5H.5V8.5Z"/>{lab}{val}')


# Alle Icons: 64×64, eine Strichstärke, dunkle Kachel (damit sie auf Hell und Dunkel gleich wirken)
ICONS = {
    'training': ('Hantel', '<path d="M14 32h36M20 22v20M44 22v20M14 27v10M50 27v10"/>'),
    'pause': ('Stoppuhr', '<circle cx="32" cy="35" r="14"/><path d="M32 27v8l5 4M28 15h8M32 15v6"/>'),
    'steigerung': ('Ansteigende Kurve', '<path d="M15 47h34M16 40l10-9 8 5 14-17M39 19h9v9"/>'),
    'geraete': ('Power Rack', '<path d="M20 49V16h24v33M14 49h12M38 49h12M12 29h40M16 24v10M48 24v10"/>'),
    'ampel': ('Ampel', '<rect x="23" y="13" width="18" height="38"/><circle cx="32" cy="21" r="3"/><circle cx="32" cy="32" r="3"/><circle cx="32" cy="43" r="3"/>'),
    'plan': ('Kalender', '<path d="M15 19h34v30H15zM15 27h34M23 14v8M41 14v8M24 38l5 5 10-10"/>'),
    'auswertung': ('Balkendiagramm', '<path d="M14 49h36M20 49V37h6v12M30 49V27h6v22M40 49V17h6v32"/>'),
    'yoga': ('Yoga-Haltung', '<circle cx="32" cy="16" r="4"/><path d="M32 22v14M32 25l-14 8M32 25l14 8M32 36l-16 8h32zM16 49h32"/>'),
    'kampf': ('Boxsack', '<path d="M32 12v6M24 18h16v30H24zM24 25h16M24 41h16"/>'),
    'griff': ('Hängen an der Stange', '<path d="M14 15h36M25 15v9l7 5 7-5v-9M32 29v11M32 40l-5 10M32 40l5 10"/><circle cx="32" cy="21" r="3.4"/>'),
    'stimme': ('Lautsprecher', '<path d="M15 27h8l10-8v26l-10-8h-8zM40 26c4 4 4 8 0 12M45 20c8 8 8 16 0 24"/>'),
    'privat': ('Schloss', '<path d="M18 30h28v19H18zM24 30v-6c0-11 16-11 16 0v6M32 37v5"/>'),
}


def icon(name):
    t, p = ICONS[name]
    return svg(64, 64, t, f'<path fill="{PANEL}" stroke="{LINE}" stroke-width="1.5" d="M13 1H63V51L51 63H1V13Z"/>'
               f'<g fill="none" stroke="{ARC}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">{p}</g>')


def diagram():
    """Technik: Quellen -> eine HTML-Datei -> Android-Hülle. Senkrecht, damit es auf dem Handy lesbar bleibt."""
    W, H = 720, 640
    o = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{BG}" stroke="{LINE}" stroke-width="2"/>']

    def box(x, y, w, h, title, lines, hot=False):
        o.append(f'<path fill="{"#0a2a38" if hot else PANEL}" stroke="{ARC if hot else LINE}" stroke-width="2" d="M{x + 12} {y}H{x + w}V{y + h - 12}L{x + w - 12} {y + h}H{x}V{y + 12}Z"/>')
        o.append(text_path(title, x + w / 2, y + 36, 27, FG, anchor='middle')[0])
        for i, l in enumerate(lines):
            o.append(text_path(l, x + w / 2, y + 63 + i * 24, 18, MUTED, 'instrument-sans', 400, 'middle')[0])

    def arrow(x1, y1, x2, y2, both=False):
        o.append(f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{ARC}" stroke-width="2.5" fill="none" marker-end="url(#p)"{" marker-start=" + chr(34) + "url(#p)" + chr(34) if both else ""}/>')

    box(40, 36, 640, 88, 'src/', ['Oberfläche, Plan, Übungen und Zeichen-Engine (HTML, JavaScript)'])
    arrow(360, 128, 360, 164)
    o.append(text_path('tools/build_html.py', 378, 153, 17, ARC, 'instrument-sans', 600)[0])
    box(40, 172, 640, 88, 'index.html', ['Eine Datei mit Schriften, läuft ohne Internet'], True)
    arrow(360, 264, 360, 300)
    o.append(text_path('tools/build.sh', 378, 289, 17, ARC, 'instrument-sans', 600)[0])
    o.append(f'<rect x="24" y="308" width="672" height="308" rx="14" fill="none" stroke="{LINE}" stroke-width="2" stroke-dasharray="7 6"/>')
    o.append(text_path('Android-App (APK)', 44, 340, 22, ARC)[0])
    box(44, 358, 270, 112, 'WebView', ['zeigt die index.html', 'speichert alles auf dem Handy'])
    box(406, 358, 270, 112, 'Bridge', ['verbindet JavaScript', 'mit Android'])
    arrow(322, 414, 398, 414, True)
    for x, t, l in ((44, 'Timer', 'Pause im Hintergrund'), (258, 'Widget', 'Startbildschirm'), (472, 'Mehr', 'Erinnerung, Teilen, Fotos')):
        w = 204
        o.append(f'<path fill="{PANEL}" stroke="{LINE}" stroke-width="2" d="M{x + 12} 516H{x + w}V584L{x + w - 12} 596H{x}V528Z"/>')
        o.append(text_path(t, x + w / 2, 550, 25, FG, anchor='middle')[0])
        o.append(text_path(l, x + w / 2, 576, 16, MUTED, 'instrument-sans', 400, 'middle')[0])
    o.append(f'<path d="M541 474V494M146 494H574M146 494V508M360 494V508M574 494V508" stroke="{ARC}" stroke-width="2.5" fill="none"/>')
    return svg(W, H, 'Aufbau: Quellen werden zu einer index.html, die in der Android-App läuft', ''.join(o),
               f'<marker id="p" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="{ARC}"/></marker>')


# ---------------------------------------------------------------- Titelbild & Co. (HTML, von Chromium gerendert)
def uri(img, fmt='PNG'):
    b = io.BytesIO()
    img.save(b, fmt)
    return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()


BASE = """*{box-sizing:border-box;margin:0}html,body{background:transparent}
.h{position:relative;overflow:hidden;background:#03060b;color:#e6f6ff;font-family:'Instrument Sans';border:2px solid #1b4a5e}
.h:before{content:'';position:absolute;inset:0;background:linear-gradient(rgba(80,200,255,.055) 1px,transparent 1px) 0 0/100% 40px,linear-gradient(90deg,rgba(80,200,255,.055) 1px,transparent 1px) 0 0/40px 100%}
.h>*{position:absolute}h1{font:700 170px/.8 Rajdhani;text-transform:uppercase;letter-spacing:.01em}
.p{border:3px solid #35586b;background:#010306;padding:9px;border-radius:44px;box-shadow:0 30px 60px rgba(0,0,0,.6)}.p img{display:block;width:100%;border-radius:33px}
.g{background:radial-gradient(closest-side,rgba(62,230,255,.24),transparent)}.by{color:#f5c242;font-weight:600}.m svg{width:100%;display:block}"""


def hero_html(kind, mark, fig, shots):
    """kind: breit (1600×800), hoch (900×1080, fürs Handy), social (1280×640)"""
    b = {'breit': (1600, 800, 40), 'hoch': (900, 1080, 40), 'social': (1280, 640, 0)}[kind]
    L = {
        'breit': dict(m='left:72px;top:70px;width:120px', h1='left:67px;top:148px;font-size:134px', t='left:72px;top:284px;width:560px;font-size:42px;line-height:1.24', by='left:72px;top:714px;font-size:32px',
                      g='left:150px;top:330px;width:640px;height:520px', f='left:180px;top:352px;width:500px',
                      ph=['left:668px;top:128px;width:284px', 'left:1262px;top:128px;width:284px', 'left:944px;top:54px;width:326px']),
        'hoch': dict(m='left:56px;top:54px;width:130px', h1='left:50px;top:134px;font-size:196px', t='left:56px;top:316px;width:780px;font-size:50px;line-height:1.22', by='left:56px;top:1002px;font-size:38px',
                     g='left:-90px;top:470px;width:640px;height:560px', f='left:-62px;top:488px;width:500px',
                     ph=['left:352px;top:520px;width:250px', 'left:592px;top:476px;width:270px']),
        'social': dict(m='left:64px;top:60px;width:110px', h1='left:59px;top:134px;font-size:126px', t='left:64px;top:268px;width:500px;font-size:36px;line-height:1.25', by='left:64px;top:556px;font-size:30px',
                       g='left:130px;top:260px;width:560px;height:430px', f='left:200px;top:290px;width:380px',
                       ph=['left:640px;top:100px;width:258px', 'left:914px;top:52px;width:300px']),
    }[kind]
    order = shots if kind == 'breit' else shots[1:]
    ph = ''.join(f'<div class="p" style="{s}"><img src="{uri(i)}"></div>' for s, i in zip(L['ph'], order))
    return (f'<meta charset="utf-8"><style>{font_css()}{BASE}</style><div class="h" id="shot" style="width:{b[0]}px;height:{b[1]}px;border-radius:{b[2]}px">'
            f'<div class="g" style="{L["g"]}"></div><img src="{fig}" style="{L["f"]}"><div class="m" style="{L["m"]}">{mark}</div><h1 style="{L["h1"]}">Homegym</h1>'
            f'<p style="{L["t"]}">Krafttraining zu Hause,<br>Satz für Satz geführt</p><p class="by" style="{L["by"]}">@ Joschy</p>{ph}</div>')


DEMO_W, DEMO_H, DEMO_PH = 680, 720, (24, 24, 300, 666)      # Handy: x, y, Breite, Höhe des Bildes


def demo_bg(active):
    x, y, w, h = DEMO_PH
    st = ''.join(f'<div style="display:flex;gap:14px;align-items:center;height:58px;padding:0 16px;margin-bottom:10px;border:2px solid {ARC if i == active else "#12303e"};'
                 f'background:{"#0a2a38" if i == active else "transparent"};color:{FG if i == active else "#7ea3b8"};font:700 27px Rajdhani"><span style="color:{ARC if i == active else "#7ea3b8"}">{i + 1}</span>{t}</div>'
                 for i, t in enumerate(['Satz erledigen', 'Pause läuft', 'Nächster Satz']))
    return (f'<meta charset="utf-8"><style>{font_css()}{BASE}</style><div class="h" id="shot" style="width:{DEMO_W}px;height:{DEMO_H}px;border-radius:28px">'
            f'<div class="g" style="left:330px;top:330px;width:360px;height:340px"></div><div class="p" style="left:{x - 10}px;top:{y - 2}px;padding:8px;width:{w + 22}px;height:{h + 22}px;border-radius:34px"></div>'
            f'<div style="left:362px;top:34px;width:290px">{st}</div><p class="by" style="right:28px;bottom:22px;font-size:20px">@ Joschy</p></div>')


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(data)


def write_svgs(docs, ver, mb, n_ex, n_tests):
    write(os.path.join(docs, 'grafik', 'download.svg'), button(ver, mb))
    for f, l, v in (('version', 'Version', ver), ('android', 'Android', 'ab 7'), ('uebungen', 'Kraftübungen', str(n_ex)), ('tests', 'Testdateien', str(n_tests))):
        write(os.path.join(docs, 'grafik', f'badge-{f}.svg'), badge(l, v))
    for n in ICONS:
        write(os.path.join(docs, 'grafik', f'icon-{n}.svg'), icon(n))
    write(os.path.join(docs, 'grafik', 'technik.svg'), diagram())
