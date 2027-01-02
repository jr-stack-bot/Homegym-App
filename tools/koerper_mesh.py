#!/usr/bin/env python3
# Homegym @ Joschy – modelliert den 3D-Körper für die Muskelkarte (3.39) und schreibt src/koerper3d.js.
# Eigene Form aus mathematischen Körpern (keine fremden Modelle). Nur nötig, wenn sich die Form ändern soll:
#   pip install numpy scikit-image fast-simplification && python3 tools/koerper_mesh.py
# Aufbau: rechte Körperhälfte (x ≥ 0), die App spiegelt sie. Einheit Meter, y nach oben, z nach vorn.
# Je Punkt: Lage (3× int16), Normale (3× int8), Muskelgruppe (Reihenfolge wie MG in app.html, 9 = neutral), Anteil (Rand weich), Schatten in Furchen,
# Muskelfasern (quer, längs, Stärke), dazu bis zu drei Knochen (Nummer) und zwei Gewichte für die Bewegung (src/bewegung.js).
import base64, os, sys
import numpy as np
from scipy.ndimage import zoom
from skimage.measure import marching_cubes
import fast_simplification

G = dict(brust=0, ruecken=1, schulter=2, bizeps=3, trizeps=4, vorn=5, hinten=6, waden=7, rumpf=8, n=9)
P = []  # (Gruppe, Funktion, Glättung, Faserlauf)
V = lambda *a: np.array(a, float)


def fas(a, b, rm, fan=None):
    """Faserlauf: Winkel um die Achse (als Strecke) und Lage entlang der Achse. Die Naht zeigt nach innen und bleibt unsichtbar."""
    m = (a + b) / 2; ab = b - a; L = ab @ ab
    if m[0] > .19 and m[1] > 1.1: i = V(.19, 1.42, -.004); i = i + (V(.268, 1.135, -.008) - i) * (1.42 - m[1]) / .285
    elif m[1] < .93: i = V(.106, m[1], 0)
    else: i = V(0, m[1], -.005)
    o = m - i; o = o - ab * (o @ ab) / L; o /= max(np.linalg.norm(o), 1e-6); w = np.cross(ab / L ** .5, o)
    def d(p):
        t = np.clip(((p - a) @ ab) / L, 0, 1); q = p - a - t[..., None] * ab
        if fan: return np.arctan2(fan[2] - p[:, 1], fan[1] - p[:, 0]) * fan[3], t     # alle Fasern laufen auf den Ansatz zu
        return np.arctan2(q @ w, q @ o) * rm, t
    d.fan = fan and fan[0]
    return d


def spin(g, a, b, rm, r0=.012, pw=.75, flat=None, f=1., mid=.5, k=.011, fan=None):
    """Muskelbauch zwischen a und b: dickste Stelle bei mid, in Richtung flat um f abgeflacht."""
    a, b = V(*a), V(*b); ab = b - a; L = ab @ ab; e = np.log(.5) / np.log(mid)
    w = None
    if flat is not None:
        w = V(*flat); w = w - ab * (w @ ab) / L; w /= np.linalg.norm(w)
    def d(p):
        t = np.clip(((p - a) @ ab) / L, 0, 1); q = p - a - t[..., None] * ab
        s = np.sin(np.pi * np.power(t, e)).clip(0) ** pw; r = r0 + (rm - r0) * 1.12 * s * s / (s + .12)   # läuft an den Enden flach aus, sonst Kante am Ansatz
        if w is None: return np.linalg.norm(q, axis=-1) - r
        h = q @ w; rest = (q * q).sum(-1) - h * h
        return (np.sqrt(rest.clip(0) + (h / f) ** 2) - r) * min(1, f ** .5)
    P.append((G[g], d, k, fas(a, b, rm, fan)))


def cone(g, a, b, ra, rb, sx=1., sz=1., k=.02):
    s = V(sx, 1, sz); a, b = V(*a) / s, V(*b) / s; ab = b - a; L = ab @ ab
    def d(p):
        p = p / s; t = np.clip(((p - a) @ ab) / L, 0, 1)
        return (np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)) * min(sx, sz, 1)
    P.append((G[g], d, k, fas(a * s, b * s, .03) if g != 'n' else None))


def ell(g, c, r, k=.011):
    c, r = V(*c), V(*r)
    def d(p):
        q = (p - c) / r; n = np.linalg.norm(q, axis=-1); m = np.linalg.norm(q / r, axis=-1)
        return n * (n - 1) / np.maximum(m, 1e-6)
    P.append((G[g], d, k, fas(V(*c) - V(0, r[1], 0), V(*c) + V(0, r[1], 0), .03) if g != 'n' else None))


def carve(c, r, k):
    """Mulde (Augenhöhle, Ohr): wird weich abgezogen"""
    ell('n', c, r, k); P[-1] = P[-1][:3] + ('sub',)


def lid(r, y, sg):
    """Augenlid: dünne Schale um den Augapfel mit mandelförmigem Ausschnitt"""
    c = V(.031, 1.693, .0655)
    def d(p):
        u = (p[..., 0] - .031) / .0135; e = y + u * .0009 - sg * u * u * (.0046 if sg > 0 else .0034)
        return np.maximum(np.linalg.norm(p - c, axis=-1) - r, (e - p[..., 1]) * sg)
    P.append((9, d, .0038 if sg > 0 else .0100, None))


def hairline(p):
    """Haaransatz wie in k3.js (Funktion hl): > 0 = Haare"""
    st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    return p[..., 1] - 1.634 - .121 * st(-.035, .05, p[..., 2]) - .007 * st(.02, .05, p[..., 0]) * st(0, .05, p[..., 2])


def block(g, c, r, k, e=3.2):
    """flacher, eckiger Muskelbauch (Bauchmuskeln)"""
    c, r = V(*c), V(*r)
    def d(p):
        n = ((np.abs((p - c) / r) ** e).sum(-1)) ** (1 / e)
        return (n - 1) * r.min()
    P.append((G[g], d, k, fas(V(*c) - V(0, r[1], 0), V(*c) + V(0, r[1], 0), .03) if g != 'n' else None))


# ---------- Grundkörper ----------
# Kopf: Schädel, Gesicht, Kiefer, Wangen, Brauen, Nase, Augen, Mund, Ohr
ell('n', (0, 1.722, -.016), (.073, .083, .097), .03); ell('n', (0, 1.672, .016), (.059, .078, .066), .03)
cone('n', (.046, 1.641, -.006), (.012, 1.595, .056), .017, .0150, k=.032); ell('n', (0, 1.591, .064), (.016, .0120, .0125), .024)
ell('n', (.040, 1.668, .045), (.021, .016, .016), .035); ell('n', (.035, 1.642, .036), (.022, .028, .022), .03); spin('n', (-.004, 1.7125, .0790), (.050, 1.7105, .052), .0085, .003, k=.026)
carve((.0305, 1.6940, .0890), (.0185, .0085, .0165), .018)
cone('n', (0, 1.708, .0765), (0, 1.668, .0935), .0055, .0074, k=.016); ell('n', (0, 1.6635, .0955), (.0082, .0070, .0085), .009); ell('n', (.0098, 1.6610, .0865), (.0050, .0048, .0078), .006)
carve((.0062, 1.6560, .0935), (.0030, .0022, .0042), .002)                   # Nasenloch
ell('n', (0, 1.629, .066), (.029, .020, .0160), .036)                            # Mundpartie
spin('n', (-.002, 1.6328, .0788), (.0240, 1.6286, .0680), .0044, .0012, k=.006); ell('n', (.0045, 1.6330, .0795), (.0050, .0032, .0042), .005)
spin('n', (-.006, 1.6230, .0780), (.0210, 1.6270, .0685), .0060, .0014, k=.007)
carve((0, 1.6125, .0845), (.013, .0040, .0045), .016); carve((0, 1.6425, .0868), (.0026, .0060, .0028), .006)
ell('n', (.033, 1.6785, .0575), (.019, .0100, .0105), .020)                      # unter dem Auge: kein Tränensack
ell('n', (.031, 1.693, .0655), (.0125, .0125, .0125), .001); lid(.0137, 1.6992, 1); lid(.0130, 1.6882, -1)
ell('n', (.0745, 1.681, -.013), (.0070, .0300, .0175), .008); carve((.0815, 1.686, -.010), (.0045, .0200, .0105), .004); ell('n', (.0770, 1.684, -.016), (.0035, .0170, .0055), .005); carve((.0790, 1.676, -.003), (.0055, .0065, .0050), .003); ell('n', (.0745, 1.677, .003), (.0045, .0060, .0035), .004)
# Hals: kräftig, geht rund in Nacken und Schultern über
cone('n', (0, 1.645, -.022), (0, 1.47, -.030), .056, .064, k=.035); cone('n', (.020, 1.500, -.026), (.150, 1.416, -.010), .036, .028, k=.05)
spin('n', (.046, 1.628, -.018), (.012, 1.466, .032), .016, .009, k=.02)      # Halsmuskel
spin('n', (.026, 1.456, .038), (.172, 1.440, .010), .008, .004, k=.028)      # Schlüsselbein
# Rumpf und Gliedmaßen
ell('n', (0, 1.300, -.006), (.156, .205, .102), .03); ell('n', (0, 1.080, .002), (.124, .175, .086), .04); ell('n', (.070, .985, 0), (.066, .060, .070), .05); ell('n', (0, .935, -.006), (.136, .110, .094), .03)
cone('n', (.10, .90, 0), (.106, .50, .008), .078, .049, k=.02); cone('n', (.106, .50, .008), (.112, .09, -.022), .048, .030, k=.02)
ell('n', (.106, .505, .040), (.027, .035, .021), .018)
ell('n', (.112, .055, -.034), (.031, .045, .036), .02); cone('n', (.114, .040, -.015), (.130, .022, .115), .034, .021, k=.025); ell('n', (.128, .016, .128), (.040, .016, .036), .02)
cone('n', (.199, 1.395, -.004), (.268, 1.135, -.008), .036, .035); cone('n', (.268, 1.135, -.008), (.324, .885, .038), .034, .0225)
cone('n', (.320, .905, .036), (.337, .835, .049), .0225, .024, sx=.85, k=.03); ell('n', (.339, .822, .050), (.0175, .046, .037), .02)
# Hand: Handfläche zeigt zum Körper (-x), Handrücken nach außen (+x). Daumen- und Kleinfingerballen innen, Knöchel und Fingergelenke außen
ell('n', (.329, .828, .077), (.0150, .033, .0165), .012); ell('n', (.331, .818, .027), (.0125, .034, .0130), .012)
FINGER = []
NAGEL = []                                                                       # je Finger: Mitte, Richtung zur Spitze, Richtung nach außen
def nagel(a, b, r, aus):
    a, b, h = V(*a), V(*b), V(*aus); d = (b - a) / np.linalg.norm(b - a); h = h - d * (h @ d); h /= np.linalg.norm(h); NAGEL.append((b + h * r + d * .0005, d, h))
for z0, z1, z2, l in ((.078, .088, .085, .706), (.060, .068, .064, .692), (.042, .046, .041, .698), (.025, .024, .020, .722)):
    g, m, t = (.342, .800, z0), (.349, .753, z1), (.344, l, z2); d = tuple(.47 * a + .53 * b for a, b in zip(m, t)); d = (d[0] + .0012, d[1], d[2])
    FINGER.append([(g[0], .797, g[2]), m, d, t])                                 # Gelenke je Finger für die App (K3_FJ)
    cone('n', g, m, .0104, .0088, k=.007); cone('n', m, d, .0088, .0079, k=.004); cone('n', d, t, .0079, .0070, k=.003)
    ell('n', (.3475, .802, z0), (.0095, .0105, .0085), .006); ell('n', (.3515, .753, z1), (.0078, .0085, .0082), .004); ell('n', (d[0] + .0016, d[1], d[2]), (.0068, .0066, .0074), .003)
    cone('n', (.344, .806, z0), (.338, .862, .047 + .25 * (z0 - .05)), .0068, .0050, k=.008); nagel(d, t, .0070, (1, 0, 0))
cone('n', (.330, .850, .074), (.326, .802, .104), .0140, .0108, k=.014); cone('n', (.326, .802, .104), (.328, .768, .111), .0104, .0088, k=.004); ell('n', (.328, .802, .106), (.0108, .0095, .0102), .004)
nagel((.326, .802, .104), (.328, .768, .111), .0088, (.62, 0, .78))
spin('n', (.276, 1.190, .016), (.322, .915, .046), .044, .014, mid=.26, k=.030); spin('n', (.258, 1.145, .006), (.318, .905, .028), .042, .014, mid=.28, k=.030); spin('n', (.286, 1.150, -.020), (.330, .910, .022), .032, .014, mid=.30, k=.030)
spin('n', (.126, .460, .018), (.114, .150, .000), .026, .010, mid=.35, k=.018)
spin('vorn', (.045, .850, .004), (.078, .570, .010), .052, .017, mid=.40, k=.018)    # Innenseite
# ---------- Muskeln ----------
CH = ('brust', .200, 1.392, .105)
spin('brust', (.030, 1.440, .050), (.186, 1.412, .020), .026, .018, .5, (0, .3, 1), .74, .46, .045, CH)
for a, r in (((-.014, 1.424, .066), .033), ((-.016, 1.386, .081), .038), ((-.016, 1.346, .089), .041), ((-.010, 1.310, .090), .041), ((.016, 1.283, .086), .034)):
    spin('brust', a, (.198, 1.394, .024), r, .018, .5, (0, .1, 1), .74, .44, .034, CH)
ell('n', (0, 1.268, .068), (.034, .034, .026), .035); carve((0, 1.365, .122), (.007, .080, .016), .026)                            # Brustbein
spin('schulter', (.172, 1.430, .022), (.240, 1.272, .014), .053, .016, .7, mid=.44, k=.040); spin('schulter', (.198, 1.436, -.006), (.252, 1.264, -.004), .058, .030, .7, mid=.40, k=.060); spin('schulter', (.174, 1.428, -.036), (.242, 1.280, -.022), .051, .016, .7, mid=.44, k=.040)
spin('bizeps', (.206, 1.345, .030), (.266, 1.136, .024), .046, .015, mid=.56, k=.030); spin('bizeps', (.228, 1.340, .024), (.278, 1.142, .020), .042, .015, mid=.56, k=.030)
spin('trizeps', (.198, 1.375, -.036), (.262, 1.156, -.036), .049, .015, mid=.42, k=.030); spin('trizeps', (.234, 1.355, -.032), (.286, 1.160, -.030), .047, .015, mid=.38, k=.030)
cone('rumpf', (.030, 1.235, .052), (.012, .945, .054), .034, .026, k=.02)
for y, rx, ry in ((1.232, .034, .027), (1.174, .035, .028), (1.114, .034, .031)): block('rumpf', (.0345, y, .069 - (1.232 - y) * .03), (rx, ry, .024), .019)
spin('rumpf', (.030, 1.075, .060), (.010, .955, .064), .035, .014, .6, (0, 0, 1), .62, .35, .016)
spin('rumpf', (.126, 1.200, .016), (.106, .945, .040), .044, .026, .6, (1, 0, .6), .62, .5, .026); spin('rumpf', (.088, 1.262, .046), (.072, .945, .060), .037, .018, .6, (.3, 0, 1), .62, .5, .024)
for i in range(4): spin('rumpf', (.158 - i * .006, 1.290 - i * .034, .006), (.118 - i * .004, 1.252 - i * .034, .056), .018, .007, .6, (.7, 0, .7), .42, k=.030)
# Rücken: Kapuzenmuskel vom Hinterkopf über die Schultern bis zur unteren Brustwirbelsäule, großer Rückenmuskel als V, Schulterblatt, Rückenstrecker
TO = ('trap_o', .190, 1.440, .105); TM = ('trap_m', .190, 1.440, .105); LA = ('lat', .200, 1.392, .105)
for a, b, r in (((-.012, 1.598, -.066), (.066, 1.515, -.040), .027), ((.002, 1.572, -.070), (.126, 1.480, -.026), .031), ((-.004, 1.525, -.078), (.176, 1.440, -.020), .036), ((-.008, 1.485, -.086), (.180, 1.436, -.030), .038)):
    spin('ruecken', a, b, r, .016, .5, (0, .5, -1), .72, .42, .03, TO)
for a, r in (((-.008, 1.445, -.094), .034), ((-.008, 1.395, -.098), .032), ((-.006, 1.335, -.100), .028), ((-.006, 1.285, -.098), .030)):
    spin('ruecken', a, (.166, 1.448, -.050), r, .015, .5, (0, 0, 1), .66, .40, .018, TM)
spin('ruecken', (.092, 1.392, -.080), (.186, 1.412, -.052), .037, .020, .6, (.2, 0, -1), .62, k=.034, fan=LA); spin('ruecken', (.100, 1.322, -.084), (.192, 1.382, -.044), .036, .020, .6, (.3, 0, -1), .62, k=.034, fan=LA)
for a, r in (((.030, 1.275, -.092), .040), ((.034, 1.225, -.091), .049), ((.040, 1.165, -.086), .049), ((.046, 1.105, -.076), .041), ((.066, 1.048, -.058), .032)):
    spin('ruecken', a, (.190, 1.352, -.020), r, .018, .5, (.5, 0, -1), .80, .50, .024, LA)
spin('ruecken', (.014, 1.330, -.082), (.032, .965, -.074), .036, .026, mid=.6, k=.024)
carve((0, 1.240, -.131), (.009, .270, .026), .035)                           # Furche der Wirbelsäule
ell('hinten', (.071, .905, -.054), (.084, .092, .072), .024); spin('hinten', (.104, 1.010, -.022), (.142, .870, -.024), .046, .018, k=.026)
spin('hinten', (.100, .850, -.050), (.140, .490, -.022), .055, .014, mid=.45, k=.014); spin('hinten', (.066, .850, -.046), (.076, .486, -.024), .053, .014, mid=.45, k=.014)
spin('vorn', (.104, .945, .036), (.108, .552, .042), .062, .015, mid=.45, k=.014); spin('vorn', (.150, .900, .004), (.138, .548, .024), .059, .016, mid=.48, k=.014); spin('vorn', (.076, .780, .028), (.082, .515, .032), .046, .017, mid=.62, k=.022)
cone('n', (.107, .560, -.010), (.110, .430, -.012), .046, .042, k=.03)
spin('waden', (.090, .505, -.020), (.100, .245, -.038), .050, .012, mid=.38, k=.022); spin('waden', (.130, .505, -.016), (.122, .265, -.036), .048, .012, mid=.38, k=.022); spin('waden', (.110, .400, -.022), (.112, .100, -.032), .038, .012, mid=.35, k=.018)


def field(p, chunk=200000):
    """glatte Vereinigung aller Formen und Gruppe samt Abstand zur nächsten anderen Gruppe"""
    p = p.reshape(-1, 3); D = np.empty(len(p)); I = np.empty(len(p), int); M = np.empty(len(p))
    for s in range(0, len(p), chunk):
        q = p[s:s + chunk]; d = None; gd = np.full((len(q), 10), 9.)
        for g, f, k, op in P:
            x = f(q)
            if isinstance(op, str):
                h = np.maximum(k - np.abs(d + x), 0) / k; d = np.maximum(d, -x) + h * h * h * k / 6; continue
            gd[:, g] = np.minimum(gd[:, g], x)
            if d is None: d = x; continue
            h = np.maximum(k - np.abs(d - x), 0) / k; d = np.minimum(d, x) - h * h * h * k / 6
        # Haare, Sporthose und Schuhe liegen als dünne Schicht auf dem Körper
        y = q[:, 1]; ohr = np.linalg.norm((q - V(.082, 1.682, -.010)) / V(.014, .034, .024), axis=-1)
        d = np.minimum(d, np.maximum.reduce([d - .0085 * np.clip(np.minimum(hairline(q) / .035, (ohr - 1) / .5), 0, 1) ** .8, 1.60 - y]))
        st = lambda e, w: np.clip(e / w, 0, 1)
        d = d - .0042 * st(.972 + q[:, 2] * .10 - y, .010) * st(y - .705 - q[:, 0] * .10, .010) * (q[:, 0] < .24)
        d = d - .0050 * st(.098 - q[:, 2] * .12 - y, .010); d = np.maximum(d, -y)
        gd[:, 9] += .009; o = np.sort(gd, 1)  # Muskeln haben Vorrang vor dem Grundkörper
        D[s:s + chunk] = d; I[s:s + chunk] = gd.argmin(1); M[s:s + chunk] = o[:, 1] - o[:, 0]
    return D, I, M


def fibres(p, gid):
    """je Punkt: Faserkoordinate quer, Lage längs, Stärke (0 an der Grenze zweier Muskelbäuche)"""
    b1 = np.full(len(p), 9.); b2 = b1.copy(); c = np.zeros(len(p)); t = np.zeros(len(p)); F = {}
    for n, (g, f, k, h) in enumerate(P):                                         # Bäuche eines Fächers gelten als ein Muskel
        if h is None or g == 9 or isinstance(h, str): continue
        F.setdefault(h.fan or n, []).append((g, f, h))
    for L in F.values():
        x0 = np.full(len(p), 9.); q0 = np.zeros(len(p)); l0 = q0.copy(); W = q0 + 1e-9
        for g, f, h in L:
            x = np.where(gid == g, f(p), 9.); q, l = h(p); w = np.exp(-np.clip(x, -.05, 1) / .008); q0 += w * q; l0 += w * l; W += w; x0 = np.minimum(x0, x)
        q0 /= W; l0 /= W; n = x0 < b1
        b2 = np.where(n, b1, np.minimum(b2, x0)); b1 = np.where(n, x0, b1); c = np.where(n, q0, c); t = np.where(n, l0, t)
    return c, t, np.clip((b2 - b1 - .0015) / .008, 0, 1) * (b1 < 8)


def _weich(ys, vs, br=.03):
    """Stützpunkte linear verbinden und die Knicke auf ±br glätten"""
    y = np.arange(-.8, 2.6, .002); v = np.interp(y, ys, vs); k = int(br / .002); w = np.hanning(2 * k + 1); w /= w.sum()
    return lambda q: np.interp(q, y[k:-k], np.convolve(v, w, 'valid'))


# Proportionen: kürzerer Hals und Oberkörper, längere Beine, runder Brustkorb und Rücken, leichtes Hohlkreuz, Kopf etwas nach vorn.
# Im Bereich der Hose (y = 1.05 * alt + .042) und am Kopf (nur verschoben) muss die Umkehrung ur() in src/k3.js dazu passen.
HY = _weich((-.5, .09, .60, 1.04, 1.44, 1.57, 2.57), (-.5, .09, .672, 1.134, 1.458, 1.551, 2.551))
TV = _weich((.80, .92, 1.05, 1.20, 1.34, 1.42, 1.50, 1.56), (1, 1.04, 1.08, 1.18, 1.38, 1.29, 1.08, 1))
TH = _weich((.78, .91, 1.02, 1.08, 1.20, 1.36, 1.44, 1.52, 1.58), (1, 1.20, 1.06, 1.0, 1.18, 1.40, 1.28, 1.10, 1))
SZ = _weich((.98, 1.10, 1.25, 1.38, 1.48, 1.57), (0, .010, .002, -.004, .002, .015))


def schlank(p):
    """Arme auf echte Maße (Oberarm etwa 38, Unterarm 31 cm Umfang) und etwas näher an den Körper: Abstand zur Achse Schulter – Ellbogen – Handgelenk wird kleiner"""
    S, E, W = V(.196, 1.424, -.010), V(.268, 1.211, .002), V(.326, .958, .040); st = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
    y = p[:, 1]; t = np.where(y > E[1], (S[1] - y) / (S[1] - E[1]), 1 + (E[1] - y) / (E[1] - W[1])); t = np.clip(t, -.3, 2)
    c = np.stack([np.interp(t, [-.3, 0, 1, 2], [.180, S[0], E[0], W[0]]), y, np.interp(t, [0, 1, 2], [S[2], E[2], W[2]])], 1)
    fx = _weich([-.5, -.1, .3, .7, 1.0, 1.3, 1.7, 2.1], [1, .97, .90, .90, .93, .93, .97, 1], .1); fz = _weich([-.5, -.1, .3, .7, 1.0, 1.3, 1.7, 2.1], [1, .88, .74, .74, .86, .88, .95, 1], .1)
    m = st(.150, .205, p[:, 0]) * (1 - st(1.455, 1.50, y)); q = p - c
    return np.stack([p[:, 0] + m * (q[:, 0] * (fx(t) - 1) - .012), y, p[:, 2] + m * q[:, 2] * (fz(t) - 1)], 1)


def proportion(p):
    x, y, z = p.T; st = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))
    arm = st(.17, .24, x) * (1 - .35 * st(1.0, 1.25, y)); z0 = z + .004; f = np.where(z0 > 0, TV(y), TH(y))
    return schlank(np.stack([x, HY(y), z0 * (1 + (f - 1) * (1 - arm)) - .004 + SZ(y)], 1))


# ---------- Skelett ----------
# Gelenke der rechten Hälfte in den alten Maßen (vor proportion): Becken, Lende, Brustkorb, Hals, Kopf, Schulterblatt, Oberarm, Unterarm, Hand, Finger, Fingerspitzen,
# Oberschenkel, Unterschenkel, Fuß, Zehen, Daumen, Unterarm-Drehung; danach Hilfspunkte: Mittelfinger-Ende, Mitte der Hantelstange, Daumengelenk (Knochen 17)
JO = np.array([(0, .965, -.010), (0, 1.060, -.020), (0, 1.190, -.026), (0, 1.490, -.030), (0, 1.612, -.018), (.030, 1.440, .010), (.196, 1.398, -.006), (.268, 1.135, -.006),
               (.326, .872, .040), (.342, .796, .050), (.349, .752, .052), (.094, .925, -.002), (.106, .505, .004), (.112, .075, -.024), (.124, .020, .080), (.331, .848, .078),
               (.326, .872, .040), (.344, .700, .050), (.3145, .8125, .056), (.326, .800, .104)])


def glatt(v, f, N, ao):
    """Kanten am Körper (nicht Kopf und Hände) weich: sonst zackt die Kante zwischen zwei Muskeln entlang der Dreiecke"""
    from scipy.sparse import coo_matrix, diags
    n = len(v); E = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); i, j = np.concatenate([E, E[:, ::-1]]).T
    A = coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr(); A = diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    m = np.clip((1.56 - v[:, 1]) / .04, 0, 1) * np.clip((v[:, 1] - .12) / .04, 0, 1); m[(v[:, 0] > .24) & (v[:, 1] < .90)] = 0; m = m[:, None]; rand = v[:, 0] < 1e-6; v = v.copy()
    for k in (.5, -.52, .5, -.52): v += m * k * (A @ v - v); v[rand, 0] = 0
    nah = lambda c, r: np.clip(1.5 - np.linalg.norm(v - V(*c), axis=1) / r, 0, 1)
    g = np.maximum(nah((.19, 1.440, -.008), .055), nah((.268, 1.150, 0), .060))[:, None]                                 # Schulterdach und Ellbogen stärker
    for _ in range(9): v += g * .5 * (A @ v - v)
    for _ in range(10): N = N + g * .6 * (A @ N - N); N /= np.linalg.norm(N, axis=1, keepdims=True)
    for _ in range(3): N = N + m * .6 * (A @ N - N); N[rand, 0] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True)
    for _ in range(12): ao = ao + np.maximum(g, .25 * m)[:, 0] * .6 * (A @ ao - ao)
    return v, N, ao


def knochen(v, f):
    """Gewichte: erst hart einem Knochen zugeordnet, dann über die Oberfläche verwischt (Arm und Rumpf berühren sich nur an der Schulter)"""
    from scipy.sparse import coo_matrix, diags
    x, y, z = v.T; n = len(v); b = np.select([y > 1.598 - .3 * z, y > 1.492, y > 1.150, y > 1.030], [4, 3, 2, 1], 0)
    b[(y < 1.50) & (y > 1.36 + .25 * np.maximum(0, .17 - x)) & (x > .085)] = 5
    hinten = z < -.02; b[(y < np.where(hinten, .835 + .55 * x, .850 + .85 * x)) & (b == 0)] = 11
    arm = (x > .178 + .35 * np.clip(1.17 - y, 0, .17)) & (y < 1.450) & (y > .6)
    u = (v - JO[6]) @ (JO[7] - JO[6]) / ((JO[7] - JO[6]) ** 2).sum(); t = (v - JO[7]) @ (JO[8] - JO[7]) / ((JO[8] - JO[7]) ** 2).sum()
    seg = lambda a, c: (lambda q: np.linalg.norm(v - a - q[:, None] * (c - a), axis=1))(np.clip((v - a) @ (c - a) / ((c - a) ** 2).sum(), 0, 1))
    b[arm] = 6; b[arm & (u > 1)] = 7; b[arm & (t > 1)] = 8; b[arm & (y < .797)] = 9; b[arm & (y < .752)] = 10
    dm = np.minimum(seg(V(.330, .850, .074), V(.326, .800, .104)), seg(V(.326, .800, .104), V(.328, .765, .110))); b[arm & (dm < .0165) & (y < .842) & (z > .082 + .3 * np.maximum(0, .82 - y))] = 15
    b[(b == 15) & ((v - JO[19]) @ V(.0, -.95, .3) > 0)] = 17
    bein = (x < .24) & (y < .505); b[bein] = 12; b[bein & (y < .082)] = 13; b[bein & (z > .080) & (y < .07)] = 14
    b[(x < 1e-4) & (b >= 5)] = 0
    W = np.zeros((n, 18)); W[np.arange(n), b] = 1; k = arm & (b == 7); s = np.clip((t - .12) / .80, 0, 1); W[k, 7] = 1 - s[k]; W[k, 16] = s[k]   # Drehung des Unterarms verteilt sich
    E = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); i, j = np.concatenate([E, E[:, ::-1]]).T
    A = coo_matrix((np.ones(len(i)), (i, j)), (n, n)).tocsr(); A = diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    near = lambda c, r: np.clip(1.6 - np.linalg.norm(v - c, axis=1) / r, 0, 1)
    lam = np.full(n, .55); lam = np.maximum(lam, .30 * near(JO[6], .07)); lam[(x > .13) & (x < .30) & (y > 1.20) & (y < 1.47)] = .20; lam = np.maximum(lam, .9 * near(JO[11], .13))
    lam[arm & (u > .12)] = .12; lam[arm & (u > .55)] = .22; lam[bein & (y < .62)] = .22; lam[(y < .60) & (y > .42)] = .30; lam[y < .14] = .06; lam[arm & (t > .9)] = .05; lam[arm & (y < .83)] = .012; lam[y > 1.60] = .25
    lam = lam[:, None]; mitte = x < 1e-4; paar = list(range(5, 18))
    for _ in range(170):
        W = (1 - lam) * W + lam * (A @ W); W[np.ix_(mitte, paar)] = 0; W /= W.sum(1, keepdims=True)                 # Mitte bleibt am Rumpf, sonst reißt die Naht
    o = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, o, 1); w /= w.sum(1, keepdims=True); w = np.round(w * 255)
    return np.concatenate([o, w[:, :2]], 1).astype('u1')


def axis(lo, hi, h, fine, m):
    """Gitterlinien mit Schrittweite h, in den Bereichen fine (Kopf, Gesicht, Hand) gut halb so groß"""
    a = [lo]
    while a[-1] < hi or (len(a) - 1) % m: a.append(a[-1] + (h * .55 if any(p < a[-1] < q for p, q in fine) else h))
    return np.array(a)


def modell(voxel=.003, tris=51000):
    m = 4; ax = [axis(0, .40, voxel, ((-1, .088), (.308, .364)), m), axis(-.012, 1.83, voxel, ((.684, .850), (1.57, 9)), m), axis(-.17, .19, voxel, ((.010, .120),), m)]
    grid = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(float); n = grid.shape[:3]
    C = field(grid[::m, ::m, ::m])[0].reshape([(k - 1) // m + 1 for k in n])       # grob, danach fein nur nahe der Oberfläche
    D = zoom(C, [a / b for a, b in zip(n, C.shape)], order=1, grid_mode=False); near = np.abs(D) < voxel * m * 2
    D[near] = field(grid[near])[0]                                               # Gitter beginnt bei x = 0: dort bleibt die Haut offen, die App spiegelt
    v, f, _, _ = marching_cubes(D, 0); v = np.stack([np.interp(v[:, i], np.arange(n[i]), ax[i]) for i in range(3)], 1)
    Z = 3.4; st = lambda y: np.clip((y - 1.56) / .06, 0, 1)[:, None] * (Z - 1) + 1  # Kopf zum Vereinfachen vergrößern: dort bleiben mehr Punkte
    w = v.copy(); w[:, [0, 2]] *= st(v[:, 1]); w[:, 1] = np.where(v[:, 1] > 1.56, 1.56 + (v[:, 1] - 1.56) * Z, v[:, 1])
    hd = (v[:, 0] > .26) & (v[:, 1] < .86); hz = 1 + 1.1 * np.clip((.86 - w[:, 1]) / .03, 0, 1)                            # Hände ebenso
    w[hd, 0] = .33 + (w[hd, 0] - .33) * hz[hd]; w[hd, 2] = .05 + (w[hd, 2] - .05) * hz[hd]; w[hd, 1] = .86 - (.86 - w[hd, 1]) * 2.1
    w, f = fast_simplification.simplify(w.astype(np.float32), f.astype(np.int32), target_count=tris, agg=3)
    w = w.astype(float); hd = (w[:, 0] > .255) & (w[:, 1] < .86); y = .86 - (.86 - w[:, 1]) / 2.1; hz = 1 + 1.1 * np.clip((.86 - y) / .03, 0, 1)
    w[hd, 0] = .33 + (w[hd, 0] - .33) / hz[hd]; w[hd, 2] = .05 + (w[hd, 2] - .05) / hz[hd]; w[hd, 1] = y[hd]
    v = w; v[:, 1] = np.where(v[:, 1] > 1.56, 1.56 + (v[:, 1] - 1.56) / Z, v[:, 1]); v[:, [0, 2]] /= st(v[:, 1])
    used = np.unique(f); m = np.full(len(v), -1); m[used] = np.arange(len(used)); v = v[used]; f = m[f]
    E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, c = np.unique(E, axis=0, return_counts=True); v[np.unique(u[c == 1]), 0] = 0  # Rand genau auf die Mitte
    e = 8e-4; N = np.stack([field(v + e * V(*(np.eye(3)[i])))[0] - field(v - e * V(*(np.eye(3)[i])))[0] for i in range(3)], 1)
    N[v[:, 0] == 0, 0] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True)
    _, gid, mar = field(v - N * .002); mask = np.clip(mar / .0080, 0, 1); mask = mask * mask * (3 - 2 * mask); mask[gid == 9] = 0
    for _ in range(3):                                                           # Ränder der Muskeln glätten
        s, c = mask.copy(), np.ones(len(v)); a, b = np.concatenate([u, u[:, ::-1]]).T; ok = gid[a] == gid[b]
        np.add.at(s, a, np.where(ok, mask[b], 0)); np.add.at(c, a, 1); mask = .4 * mask + .6 * s / c
    mask[gid == 9] = 0
    ao = np.mean([np.clip(field(v + N * s)[0] / s, 0, 1) for s in (.010, .022, .045)], 0)
    t = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); flip = (t * N[f].mean(1)).sum(1) < 0; f[flip] = f[flip][:, ::-1]
    assert len(v) < 32768, len(v)
    return v, f, N, gid, mask, ao


def main(*a):
    cache = os.environ.get('KOERPER_CACHE')                                        # nur zum Probieren: Form behalten, Skelett und Maße neu rechnen
    if cache and os.path.exists(cache): v, f, N, gid, mask, ao = np.load(cache).values()
    else:
        r = modell(*a); v, f, N, gid, mask, ao = r
        if cache: np.savez(cache, *r)
    v, N, ao = glatt(v, f, N, ao); kn = knochen(v, f)
    c, l, w = fibres(v, gid)
    h = 1e-4; J = np.stack([(proportion(v + h * V(*np.eye(3)[i])) - proportion(v - h * V(*np.eye(3)[i]))) / (2 * h) for i in range(3)], 2)
    N = np.linalg.solve(J.transpose(0, 2, 1), N[..., None])[..., 0]; N /= np.linalg.norm(N, axis=1, keepdims=True); v = proportion(v)
    pos = np.round(v / 2 * 32767).astype('<i2'); nor = np.round(N * 127).astype('i1'); att = np.stack([gid, mask * 255, ao * 255], 1).round().astype('u1')
    fib = np.stack([np.clip(c / .16, -1, 1) * 127 + 128, l * 255, w * 255], 1).round().astype('u1')
    raw = np.array([len(v), len(f) * 3], '<u4').tobytes() + pos.tobytes() + f.astype('<u2').tobytes() + nor.tobytes() + att.tobytes() + fib.tobytes() + kn.tobytes()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'koerper3d.js')
    nag = []                                                                     # Fingernägel in den neuen Maßen
    for c, d, h in NAGEL:
        q = proportion(np.array([c, c + d * .002, c + h * .002])); a, e = [u / np.linalg.norm(u) for u in (q[1] - q[0], q[2] - q[0])]; nag += [q[0], a, e]
    open(out, 'w').write('/* 3.39 (@ Joschy): Körpermodell für die 3D-Muskelkarte, erzeugt von tools/koerper_mesh.py – nicht von Hand ändern */\nconst K3_DATA="' + base64.b64encode(raw).decode() + '";\n/* Gelenke im Ruhezustand, Reihenfolge wie JO */\nconst K3_J=' + str(proportion(JO).round(4).tolist()).replace(' ', '') + ';\n/* je Finger (Zeigefinger bis Kleinfinger): Grundgelenk, Mittelgelenk, Endgelenk, Spitze */\nconst K3_FJ=' + str(proportion(np.array(FINGER).reshape(-1, 3)).round(4).reshape(4, 4, 3).tolist()).replace(' ', '') + ';\n/* Fingernägel: Mitte, Richtung zur Spitze, Richtung nach außen; Zeigefinger bis Kleiner, dann Daumen */\nconst K3_N=' + str(np.ravel(nag).round(4).tolist()).replace(' ', '') + ';\n')
    print(len(v), 'Punkte', len(f), 'Dreiecke', os.path.getsize(out) // 1024, 'KB')
    for k, i in G.items(): print(k, int(((gid == i) & (mask > .5)).sum()), end=' ')


if __name__ == '__main__': main(*(float(x) if '.' in x else int(x) for x in sys.argv[1:]))
