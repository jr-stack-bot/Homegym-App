#!/usr/bin/env python3
# Homegym @ Joschy – modelliert den 3D-Körper für die Muskelkarte (3.39) und schreibt src/koerper3d.js.
# Eigene Form aus mathematischen Körpern (keine fremden Modelle). Nur nötig, wenn sich die Form ändern soll:
#   pip install numpy scikit-image fast-simplification && python3 tools/koerper_mesh.py
# Aufbau: rechte Körperhälfte (x ≥ 0), die App spiegelt sie. Einheit Meter, y nach oben, z nach vorn.
# Je Punkt: Lage (3× int16), Normale (3× int8), Muskelgruppe (Reihenfolge wie MG in app.html, 9 = neutral), Anteil (Rand weich), Schatten in Furchen,
# Muskelfasern (quer, längs, Stärke).
import base64, os, sys
import numpy as np
from skimage.measure import marching_cubes
import fast_simplification

G = dict(brust=0, ruecken=1, schulter=2, bizeps=3, trizeps=4, vorn=5, hinten=6, waden=7, rumpf=8, n=9)
P = []  # (Gruppe, Funktion, Glättung, Faserlauf)
V = lambda *a: np.array(a, float)


def fas(a, b, rm):
    """Faserlauf: Winkel um die Achse (als Strecke) und Lage entlang der Achse. Die Naht zeigt nach innen und bleibt unsichtbar."""
    m = (a + b) / 2; ab = b - a; L = ab @ ab
    if m[0] > .19 and m[1] > 1.1: i = V(.19, 1.42, -.004); i = i + (V(.268, 1.135, -.008) - i) * (1.42 - m[1]) / .285
    elif m[1] < .93: i = V(.106, m[1], 0)
    else: i = V(0, m[1], -.005)
    o = m - i; o = o - ab * (o @ ab) / L; o /= max(np.linalg.norm(o), 1e-6); w = np.cross(ab / L ** .5, o)
    def d(p):
        t = np.clip(((p - a) @ ab) / L, 0, 1); q = p - a - t[..., None] * ab
        return np.arctan2(q @ w, q @ o) * rm, t
    return d


def spin(g, a, b, rm, r0=.012, pw=.75, flat=None, f=1., mid=.5, k=.011):
    """Muskelbauch zwischen a und b: dickste Stelle bei mid, in Richtung flat um f abgeflacht."""
    a, b = V(*a), V(*b); ab = b - a; L = ab @ ab; e = np.log(.5) / np.log(mid)
    w = None
    if flat is not None:
        w = V(*flat); w = w - ab * (w @ ab) / L; w /= np.linalg.norm(w)
    def d(p):
        t = np.clip(((p - a) @ ab) / L, 0, 1); q = p - a - t[..., None] * ab
        r = r0 + (rm - r0) * np.sin(np.pi * np.power(t, e)).clip(0) ** pw
        if w is None: return np.linalg.norm(q, axis=-1) - r
        h = q @ w; rest = (q * q).sum(-1) - h * h
        return (np.sqrt(rest.clip(0) + (h / f) ** 2) - r) * min(1, f ** .5)
    P.append((G[g], d, k, fas(a, b, rm)))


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


def block(g, c, r, k, e=3.2):
    """flacher, eckiger Muskelbauch (Bauchmuskeln)"""
    c, r = V(*c), V(*r)
    def d(p):
        n = ((np.abs((p - c) / r) ** e).sum(-1)) ** (1 / e)
        return (n - 1) * r.min()
    P.append((G[g], d, k, fas(V(*c) - V(0, r[1], 0), V(*c) + V(0, r[1], 0), .03) if g != 'n' else None))


# ---------- Grundkörper ----------
ell('n', (0, 1.704, -.010), (.070, .096, .091), .03); ell('n', (0, 1.640, .026), (.052, .058, .060), .035); ell('n', (0, 1.604, .056), (.024, .020, .026), .03)
ell('n', (0, 1.655, .081), (.0105, .024, .015), .014); ell('n', (.072, 1.668, -.008), (.009, .026, .016), .008)
cone('n', (0, 1.62, -.020), (0, 1.45, -.026), .052, .060, k=.03); cone('n', (.02, 1.470, -.022), (.165, 1.432, -.014), .050, .040, k=.03); cone('n', (.022, 1.545, -.024), (.150, 1.456, -.016), .036, .026, k=.035)
ell('n', (0, 1.290, -.008), (.152, .215, .100), .03); ell('n', (0, 1.070, .002), (.124, .170, .084), .03); ell('n', (0, .935, -.006), (.146, .110, .094), .03)
cone('n', (.10, .90, 0), (.106, .50, .008), .074, .047, k=.02); cone('n', (.106, .50, .008), (.112, .09, -.022), .047, .029, k=.02)
ell('n', (.106, .505, .040), (.026, .034, .021), .016)
ell('n', (.112, .055, -.034), (.031, .045, .036), .02); cone('n', (.114, .040, -.015), (.130, .022, .115), .034, .021, k=.025); ell('n', (.128, .016, .128), (.040, .016, .036), .02)
cone('n', (.19, 1.42, -.004), (.268, 1.135, -.008), .037, .032); cone('n', (.268, 1.135, -.008), (.326, .885, .040), .032, .021)
ell('n', (.338, .825, .050), (.019, .050, .036), .014)
for z0, z1, l in ((.078, .086, .700), (.060, .066, .688), (.041, .045, .694), (.024, .024, .716)):
    cone('n', (.342, .792, z0), (.352, l, z1), .0105, .008, k=.007)
cone('n', (.330, .850, .078), (.322, .768, .112), .0125, .009, k=.012)
spin('n', (.044, 1.616, -.020), (.012, 1.470, .030), .015, .009, k=.016)     # Halsmuskel
spin('n', (.030, 1.458, .036), (.168, 1.468, .010), .010, .009, k=.018)      # Schlüsselbein
spin('n', (.033, 1.235, -.086), (.034, .955, -.072), .030, .014, k=.018)     # Rückenstrecker
spin('n', (.276, 1.185, .014), (.326, .910, .046), .033, .013, mid=.30, k=.016); spin('n', (.260, 1.140, .004), (.322, .905, .030), .031, .013, mid=.32, k=.016); spin('n', (.282, 1.150, -.018), (.334, .910, .024), .027, .013, mid=.32, k=.016)
spin('n', (.126, .460, .018), (.114, .150, .000), .025, .010, mid=.35, k=.018)
spin('vorn', (.045, .850, .004), (.078, .570, .010), .047, .016, mid=.40, k=.018)    # Innenseite
# ---------- Muskeln ----------
for a, r in (((.016, 1.420, .066), .030), ((.012, 1.385, .080), .034), ((.012, 1.348, .088), .036), ((.016, 1.312, .090), .036), ((.036, 1.286, .086), .030)):
    spin('brust', a, (.192, 1.394, .026), r, .014, .5, (0, .1, 1), .66, .40, .022)
spin('schulter', (.154, 1.458, .032), (.238, 1.282, .012), .042, .013, .7, mid=.40, k=.014); spin('schulter', (.192, 1.462, -.002), (.246, 1.276, -.004), .046, .013, .7, mid=.38, k=.014); spin('schulter', (.160, 1.446, -.048), (.240, 1.288, -.018), .040, .013, .7, mid=.40, k=.014)
spin('bizeps', (.204, 1.345, .026), (.266, 1.136, .022), .033, .013, mid=.55, k=.018); spin('bizeps', (.222, 1.345, .022), (.276, 1.142, .018), .031, .013, mid=.55, k=.018)
spin('trizeps', (.196, 1.375, -.032), (.262, 1.156, -.034), .035, .013, mid=.45, k=.016); spin('trizeps', (.228, 1.355, -.028), (.284, 1.160, -.028), .034, .013, mid=.42, k=.016)
cone('rumpf', (.030, 1.235, .052), (.016, .945, .054), .034, .026, k=.02)
for y, rx, ry in ((1.232, .033, .027), (1.176, .034, .027), (1.118, .034, .030)): block('rumpf', (.0345, y, .070 - (1.232 - y) * .03), (rx, ry, .024), .012)
spin('rumpf', (.030, 1.080, .060), (.016, .960, .062), .034, .012, .6, (0, 0, 1), .62, .35, .016)
spin('rumpf', (.122, 1.190, .016), (.108, .950, .040), .040, .018, .6, (1, 0, .6), .62, .5, .022); spin('rumpf', (.092, 1.170, .050), (.076, .945, .060), .036, .014, .6, (.3, 0, 1), .6, .5, .020)
for i in range(4): spin('rumpf', (.148 - i * .005, 1.285 - i * .034, .004), (.104 - i * .004, 1.246 - i * .034, .066), .018, .008, .6, (.7, 0, .7), .6, k=.016)
# Kapuzenmuskel: vom Hals und der Wirbelsäule fächerförmig zur Schulter
spin('ruecken', (.020, 1.590, -.046), (.178, 1.462, -.020), .038, .016, .55, (0, .8, -.4), .8, .5, .02); spin('ruecken', (.016, 1.540, -.056), (.172, 1.458, -.036), .038, .016, .55, (0, .4, -1), .7, .45, .02)
for y, r in ((1.480, .036), (1.420, .034), (1.355, .030), (1.285, .024)): spin('ruecken', (.008, y, -.092), (.158, 1.448, -.056), r, .016, .5, (0, 0, 1), .56, .42, .022)
spin('ruecken', (.066, 1.330, -.084), (.186, 1.392, -.040), .034, .014, .6, (.2, 0, -1), .6, k=.028)
for a, r in (((.040, 1.275, -.090), .036), ((.040, 1.225, -.088), .038), ((.044, 1.170, -.082), .039), ((.054, 1.115, -.072), .037), ((.070, 1.062, -.058), .030)):
    spin('ruecken', a, (.176, 1.350, -.020), r, .014, .5, (.5, 0, -1), .62, .46, .024)
ell('hinten', (.072, .905, -.050), (.084, .092, .068), .03); spin('hinten', (.112, 1.022, -.022), (.142, .870, -.024), .044, .018, k=.026)
spin('hinten', (.100, .850, -.046), (.136, .515, -.026), .043, .012, mid=.45, k=.016); spin('hinten', (.068, .850, -.042), (.074, .510, -.030), .043, .012, mid=.45, k=.016)
spin('vorn', (.104, .945, .034), (.108, .550, .040), .049, .013, mid=.45, k=.018); spin('vorn', (.148, .900, .004), (.136, .540, .022), .049, .014, mid=.48, k=.018); spin('vorn', (.076, .770, .026), (.080, .522, .030), .041, .014, mid=.66, k=.018)
spin('waden', (.086, .490, -.022), (.100, .245, -.036), .042, .012, mid=.38, k=.016); spin('waden', (.134, .490, -.018), (.122, .265, -.034), .038, .012, mid=.38, k=.016); spin('waden', (.110, .400, -.022), (.112, .100, -.032), .036, .012, mid=.35, k=.018)


def field(p, chunk=200000):
    """glatte Vereinigung aller Formen und Gruppe samt Abstand zur nächsten anderen Gruppe"""
    p = p.reshape(-1, 3); D = np.empty(len(p)); I = np.empty(len(p), int); M = np.empty(len(p))
    for s in range(0, len(p), chunk):
        q = p[s:s + chunk]; d = None; gd = np.full((len(q), 10), 9.)
        for g, f, k, _ in P:
            x = f(q); gd[:, g] = np.minimum(gd[:, g], x)
            if d is None: d = x; continue
            h = np.maximum(k - np.abs(d - x), 0) / k; d = np.minimum(d, x) - h * h * h * k / 6
        gd[:, 9] += .009; o = np.sort(gd, 1)  # Muskeln haben Vorrang vor dem Grundkörper
        D[s:s + chunk] = d; I[s:s + chunk] = gd.argmin(1); M[s:s + chunk] = o[:, 1] - o[:, 0]
    return D, I, M


def fibres(p, gid):
    """je Punkt: Faserkoordinate quer, Lage längs, Stärke (0 an der Grenze zweier Muskelbäuche)"""
    b1 = np.full(len(p), 9.); b2 = b1.copy(); c = np.zeros(len(p)); t = np.zeros(len(p))
    for g, f, k, h in P:
        if h is None or g == 9: continue
        x = np.where(gid == g, f(p), 9.); q, l = h(p); n = x < b1
        b2 = np.where(n, b1, np.minimum(b2, x)); b1 = np.where(n, x, b1); c = np.where(n, q, c); t = np.where(n, l, t)
    return c, t, np.clip((b2 - b1) / .006, 0, 1) * (b1 < 8)


def main(voxel=.0045, tris=25000):
    lo, hi = V(0, -.012, -.17), V(.40, 1.83, .19); n = np.ceil((hi - lo) / voxel).astype(int)
    ax = [lo[i] + np.arange(n[i]) * voxel for i in range(3)]; grid = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    D = field(grid)[0].reshape(n)                          # Gitter beginnt bei x = 0: dort bleibt die Haut offen, die App spiegelt
    v, f, _, _ = marching_cubes(D, 0, spacing=(voxel,) * 3); v += lo
    v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=tris, agg=3)
    used = np.unique(f); m = np.full(len(v), -1); m[used] = np.arange(len(used)); v = v[used].astype(float); f = m[f]
    E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, c = np.unique(E, axis=0, return_counts=True); v[np.unique(u[c == 1]), 0] = 0  # Rand genau auf die Mitte
    e = 1.5e-3; N = np.stack([field(v + e * V(*(np.eye(3)[i])))[0] - field(v - e * V(*(np.eye(3)[i])))[0] for i in range(3)], 1)
    N[v[:, 0] == 0, 0] = 0; N /= np.linalg.norm(N, axis=1, keepdims=True)
    _, gid, mar = field(v - N * .002); mask = np.clip(mar / .0080, 0, 1); mask = mask * mask * (3 - 2 * mask); mask[gid == 9] = 0
    for _ in range(3):                                                           # Ränder der Muskeln glätten
        s, c = mask.copy(), np.ones(len(v)); a, b = np.concatenate([u, u[:, ::-1]]).T; ok = gid[a] == gid[b]
        np.add.at(s, a, np.where(ok, mask[b], 0)); np.add.at(c, a, 1); mask = .4 * mask + .6 * s / c
    mask[gid == 9] = 0
    ao = np.mean([np.clip(field(v + N * s)[0] / s, 0, 1) for s in (.010, .022, .045)], 0)
    t = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); flip = (t * N[f].mean(1)).sum(1) < 0; f[flip] = f[flip][:, ::-1]
    assert len(v) < 32768, len(v)
    pos = np.round(v / 2 * 32767).astype('<i2'); nor = np.round(N * 127).astype('i1'); att = np.stack([gid, mask * 255, ao * 255], 1).round().astype('u1')
    c, l, w = fibres(v, gid); fib = np.stack([np.clip(c / .16, -1, 1) * 127 + 128, l * 255, w * 255], 1).round().astype('u1')
    raw = np.array([len(v), len(f) * 3], '<u4').tobytes() + pos.tobytes() + f.astype('<u2').tobytes() + nor.tobytes() + att.tobytes() + fib.tobytes()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'koerper3d.js')
    open(out, 'w').write('/* 3.39 (@ Joschy): Körpermodell für die 3D-Muskelkarte, erzeugt von tools/koerper_mesh.py – nicht von Hand ändern */\nconst K3_DATA="' + base64.b64encode(raw).decode() + '";\n')
    print(len(v), 'Punkte', len(f), 'Dreiecke', os.path.getsize(out) // 1024, 'KB')
    for k, i in G.items(): print(k, int(((gid == i) & (mask > .5)).sum()), end=' ')


if __name__ == '__main__': main(*(float(x) if '.' in x else int(x) for x in sys.argv[1:]))
