"""Acteurs v2 : grands yeux a paupieres, bouche qui sourit, cheveux en meches, vetements travailles.
Regard vers -Y, hauteur ~1,6 m. Squelette : R > corps > jambes, torse > bras > coude, cou > tete."""
import math, random
from mathutils import Vector
from base import *

PEAUX = ["#f3c6a3", "#eab48c", "#f7d2b2", "#c98a62", "#efbd97", "#8d5a3c"]


def _fonce(h, k):
    return "#" + "".join(f"{max(0, min(255, int(int(h[i:i+2], 16) * k))):02x}" for i in (1, 3, 5))


def _cheveux(style, v):
    """Meches qui partent du sommet, suivent le crane puis tombent."""
    g = random.Random(v * 31 + len(style))
    ax, ay, h, zc = 0.285, 0.255, 0.255, 0.235
    sup = lambda c, e: math.copysign(abs(c) ** e, c)
    L = []

    def chemin(a, chute, rel, ecart, r0, deb=0.12, n=11, boucle=0.0):
        pts, ray = [], []
        for i in range(n):
            u = i / (n - 1)
            lon = deb + u * (1.0 + chute / 0.3)
            if lon < 1:
                th = lon * math.pi / 2
                rad, z = sup(math.sin(th), 0.55), zc + h * sup(math.cos(th), 0.55)
            else:
                rad, z = 1.0, zc - (lon - 1) * 0.3
            fin = max(0, u - 0.6) / 0.4
            if -math.sin(a) > 0.6:
                fin *= 0.5
            x = sup(math.cos(a), 0.6) * ax * rad * (1 + rel + ecart * fin ** 2)
            y = sup(math.sin(a), 0.6) * ay * rad * (1 + rel + ecart * fin ** 2)
            t = Vector((-math.sin(a), math.cos(a), 0)) * math.sin(u * 7 + a * 5) * boucle
            pts.append(Vector((x, y, z + rel * 0.2)) + t)
            ray.append(r0 * (0.55 + 0.45 * math.sin(min(1, u * 1.6) * math.pi / 2)) * (1 - max(0, u - 0.62) / 0.38) ** 0.75)
        ray[-1] = 0
        L.append((pts, ray, 0.5))

    def chute(a):
        f = -math.sin(a)          # 1 devant, -1 derriere
        c = abs(math.cos(a))
        if style == "longs":
            return -0.075 if f > 0.74 else (0.3 if f > 0.5 else 0.62 if f > -0.3 else 0.66)
        if style == "carre":
            return -0.07 if f > 0.72 else 0.36
        if style == "courts":
            return -0.1 if f > 0.6 else 0.05 if c > 0.6 else 0.22
        return -0.07 if f > 0.62 else 0.05 if f > -0.2 else 0.1   # meches
    for couche, (n, rel) in enumerate(((30, 0.0), (26, 0.05), (20, 0.1))):
        for k in range(n):
            a = (k + couche * 0.5 + g.uniform(-0.25, 0.25)) / n * math.tau
            ch = chute(a) * g.uniform(0.8, 1.12) + (g.uniform(-0.012, 0.012))
            chemin(a, ch, rel, g.uniform(-0.02, 0.16) if style != "longs" else g.uniform(-0.04, 0.07),
                   g.uniform(0.042, 0.056), boucle=0.012 if style in ("longs", "carre") else 0.004)
    if style in ("meches", "courts"):   # epis sur le dessus, coiffes vers le cote
        for k in range(26 if style == "meches" else 14):
            x, y = g.uniform(-0.2, 0.2), g.uniform(-0.2, 0.17)
            l = g.uniform(0.1, 0.19) if style == "meches" else 0.08
            d = Vector((0.45 + g.uniform(-0.3, 0.3), -0.45 + g.uniform(-0.4, 0.3), 0.75)).normalized()
            b = Vector((x, y, zc + h - 0.03))
            L.append(([b, b + d * l * 0.4, b + d * l * 0.75 + Vector((0.02, -0.02, 0)), b + d * l + Vector((0.05, -0.05, -0.03))],
                      [0.045, 0.042, 0.026, 0], 0.6))
    return L


def _arc(l, creux, r):
    pts = [Vector(((i / 8 * 2 - 1) * l, 0, creux * (1 - (i / 8 * 2 - 1) ** 2))) for i in range(9)]
    return [(pts, [r * 0.35, r * 0.8] + [r] * 5 + [r * 0.8, r * 0.35], 1.0)]


def style_dos(c):
    return c != 'chauve'


def perso(nom="p", peau="#f3c6a3", cheveux="#3a2418", haut="#2f6f73", bas="#3b3f4a", yeux="#4f8fd0", coiffe="meches",
          echarpe=None, bonnet=None, taille=1.0, barbe=None, tenue="veste", chapeau=None, lunettes=False, neige=False, fin=True, graine=1):
    MOBILE[0] = MOBILE[0] or 1
    g = random.Random(graine)
    R = vide(nom)
    R.scale = (taille,) * 3
    P = mat(peau, 0.5, sss=0.18)
    H = mat(haut, 0.88, grain=0.3, echelle=55, var=0.18)
    H2 = mat(_fonce(haut, 0.72), 0.88, grain=0.3, echelle=55)
    B = mat(bas, 0.88, grain=0.3, echelle=60, var=0.2)
    CUIR = mat("#5a331d", 0.38, grain=0.25, echelle=25, var=0.35)
    SEM = mat("#22160f", 0.65)
    METAL = mat("#d8a850", 0.25, 1.0)
    C = mat(cheveux, 0.42, grain=0.12, echelle=60, var=0.22, coat=0.25)
    FIL = mat("#ead9b8", 0.8)
    corps = vide("corps", parent=R)
    j = {"R": R, "corps": corps}
    # jambes
    for s, c in ((-1, "g"), (1, "d")):
        h = vide("hanche", (s * 0.128, 0, 0.62), corps)
        boite((0.215, 0.235, 0.42), B, (0, 0, -0.2), parent=h, r=0.06, seg=4)
        boite((0.23, 0.25, 0.055), B, (0, 0, -0.375), parent=h, r=0.024)
        if tenue in ("costume", "maire"):
            boite((0.22, 0.31, 0.12), mat("#15120f", 0.15, coat=0.8), (0, -0.035, -0.55), parent=h, r=0.05, seg=4)
            boite((0.21, 0.23, 0.2), B, (0, 0, -0.42), parent=h, r=0.05)
        else:
            boite((0.235, 0.265, 0.18), CUIR, (0, 0, -0.485), parent=h, r=0.06, seg=4)
            boite((0.235, 0.16, 0.11), CUIR, (0, -0.125, -0.545), parent=h, r=0.05, seg=4)
            boite((0.255, 0.285, 0.045), mat("#d9c7a8", 0.95, grain=0.8, echelle=60), (0, 0, -0.395), parent=h, r=0.02)
            if fin:
                for k in range(3):
                    for q in (-1, 1):
                        boite((0.085, 0.012, 0.012), FIL, (0, -0.137 - (0.012 if k == 0 else 0), -0.5 + k * 0.032), (0, q * 0.35, 0), h, r=0.004)
        boite((0.25, 0.33, 0.045), SEM, (0, -0.035, -0.6), parent=h, r=0.018)
        j["jambe_" + c] = h
    # torse
    t = vide("torse", (0, 0, 0.62), corps)
    j["torse"] = t
    boite((0.5, 0.3, 0.5), H, (0, 0, 0.25), parent=t, r=0.085, seg=5, haut=1.02)
    long = tenue in ("manteau", "robe")
    if long:
        boite((0.6, 0.4, 0.3), H, (0, 0, -0.1), parent=t, r=0.07, seg=4, haut=0.84)
        boite((0.615, 0.415, 0.05), H2 if tenue == "robe" else mat("#e9dfcd", 0.95, grain=0.9, echelle=55), (0, 0, -0.235), parent=t, r=0.022)
    else:
        boite((0.525, 0.325, 0.08), H2 if tenue == "pull" else H, (0, 0, 0.01), parent=t, r=0.03)
    if tenue in ("veste", "manteau", "maire", "costume"):
        boite((0.53, 0.33, 0.06), CUIR if tenue != "costume" else SEM, (0, 0, 0.075), parent=t, r=0.02)
        boite((0.085, 0.03, 0.075), METAL, (0, -0.168, 0.075), parent=t, r=0.014)
        boite((0.05, 0.034, 0.04), CUIR, (0, -0.17, 0.075), parent=t, r=0.008)
    if tenue in ("veste", "manteau"):
        boite((0.05, 0.014, 0.38), H2, (0.02, -0.152, 0.29), parent=t, r=0.006)
        for z in (0.17, 0.27, 0.37):
            boule(0.02, METAL, (0.02, -0.164, z), t, (1, 0.5, 1), sub=2)
        for s in (-1, 1):   # poches et col
            z = -0.08 if long else 0.17
            boite((0.13, 0.022, 0.11), H2, (s * 0.15, -0.158 if not long else -0.185, z), (0.12 if long else 0, 0, 0), t, r=0.012)
            boite((0.14, 0.03, 0.04), H, (s * 0.15, -0.162 if not long else -0.183, z + 0.05), (0.12 if long else 0, 0, 0), t, r=0.012)
            boite((0.15, 0.05, 0.1), H2, (s * 0.1, -0.135, 0.46), (0.35, s * 0.55, 0), t, r=0.02)
    if tenue == "pull":
        for z in (0.16, 0.3):
            for k in range(9):
                boite((0.03, 0.012, 0.03), FIL, (-0.2 + k * 0.05, -0.15, z + (0.02 if k % 2 else -0.02)), (0, 0.78, 0), t, r=0.004)
    if tenue in ("costume", "maire"):
        boite((0.17, 0.02, 0.36), mat("#f4f1ea", 0.7), (0, -0.146, 0.31), parent=t, r=0.01)
        for s in (-1, 1):
            boite((0.09, 0.03, 0.36), H2, (s * 0.1, -0.15, 0.31), (0, s * 0.2, 0), t, r=0.012)
            boite((0.07, 0.04, 0.065), mat("#a8262e", 0.6), (s * 0.04, -0.165, 0.455), (0, s * 0.3, 0), t, r=0.018)
        boule(0.02, mat("#7c1a20", 0.6), (0, -0.175, 0.455), t, sub=2)
        if tenue == "costume":
            tube([(0.02, -0.172, 0.2), (0.08, -0.175, 0.15), (0.15, -0.168, 0.17)], 0.008, METAL, t)
        else:   # echarpe de maire en travers
            for k, c in enumerate(("#2a4fa8", "#f3f0ea", "#c22f36")):
                boite((0.045, 0.335, 0.66), mat(c, 0.6), (-0.045 + k * 0.045, 0, 0.25), (0, 0.68, 0), t, r=0.012)
    if fin and tenue == "veste":
        boite((0.11, 0.015, 0.1), mat("#b07a4a", 0.9, grain=0.5, echelle=50), (-0.15, -0.153, 0.34), (0, 0.12, 0), t, r=0.008)
        for k in range(4):
            boite((0.007, 0.008, 0.026), FIL, (-0.19 + k * 0.028, -0.161, 0.392), (0, 0.12, 0), t, r=0.002)
    # bras
    for s, c in ((-1, "g"), (1, "d")):
        ep = vide("epaule", (s * 0.335, 0, 0.44), t)
        boite((0.175, 0.2, 0.28), H, (0, 0, -0.1), parent=ep, r=0.07, seg=4)
        co = vide("coude", (0, 0, -0.23), ep)
        boite((0.16, 0.185, 0.2), H, (0, 0, -0.075), parent=co, r=0.055, seg=4)
        boite((0.18, 0.205, 0.055), H2 if tenue != "manteau" else mat("#e9dfcd", 0.95, grain=0.9, echelle=55), (0, 0, -0.175), parent=co, r=0.024)
        boite((0.125, 0.135, 0.12), P, (0, 0, -0.255), parent=co, r=0.05, seg=4)
        if fin:
            for k in range(4):
                boite((0.029, 0.05, 0.075), P, (-0.046 + k * 0.031, -0.04, -0.32), (0.4, 0, 0), co, r=0.014)
        else:
            boite((0.125, 0.06, 0.07), P, (0, -0.04, -0.315), (0.4, 0, 0), co, r=0.026)
        boite((0.036, 0.055, 0.08), P, (-s * 0.074, -0.035, -0.262), (0, s * 0.5, 0), co, r=0.016)
        j["bras_" + c], j["coude_" + c] = ep, co
    cou = vide("cou", (0, 0, 0.5), t)
    cyl(0.085, 0.12, P, (0, 0, 0.02), parent=cou)
    if echarpe:
        E = mat(echarpe, 0.95, grain=0.8, echelle=42, var=0.2)
        E2 = mat(_fonce(echarpe, 0.75), 0.95, grain=0.8, echelle=42)
        for z, r_, i in ((-0.02, 0.215, 0.06), (0.045, 0.2, -0.08)):
            tube([(math.cos(a / 24 * math.tau) * r_, math.sin(a / 24 * math.tau) * r_ * 0.88, z + math.sin(a / 24 * math.tau + 1) * i * 0.4) for a in range(25)], 0.058, E, cou)
        pan = vide("pan", (0.1, -0.2, -0.05), cou)
        pan.rotation_euler = (0.06, -0.12, 0)
        boite((0.12, 0.045, 0.3), E, (0, 0, -0.14), parent=pan, r=0.02)
        for z in (-0.2, -0.24):
            boite((0.123, 0.048, 0.02), E2, (0, 0, z), parent=pan, r=0.006)
        for k in range(5):
            boite((0.014, 0.02, 0.05), E2, (-0.046 + k * 0.023, 0, -0.31), parent=pan, r=0.005)
        j["pan"] = pan
    # tete
    T = vide("tete", (0, 0, 0.055), cou)
    T.scale = (1.14,) * 3
    j["tete"] = T
    boite((0.54, 0.48, 0.46), P, (0, 0, 0.23), parent=T, r=0.15, seg=8)
    f = -0.24
    blanc, noir = mat("#fbf8f4", 0.2, coat=0.6), mat("#0d0908", 0.1, coat=1.0)
    ir, irf, irc = mat(yeux, 0.15, coat=1.0), mat(_fonce(yeux, 0.4), 0.15, coat=1.0), mat(_fonce(yeux, 1.55), 0.2, emis=0.25)
    ecl = mat("#ffffff", 0.2, emis=2.5)
    cil = mat("#1c0f0a", 0.5)
    j["pupilles"], j["paup"], j["sourcils"] = [], [], []
    for s in (-1, 1):
        x = s * 0.118
        oe = vide("oeil", (x, f + 0.004, 0.225), T)
        oe.scale = (0.078, 0.03, 0.096)
        boule(1.0, blanc, (0, 0, 0), oe)
        boule(1.05, cil, (0, 0.3, 0.02), oe)
        pu = vide("pupille", (0, 0, 0), oe)
        boule(0.7, irf, (0, -0.42, 0), pu, (1, 0.9, 0.92))
        boule(0.62, ir, (0, -0.55, 0), pu, (1, 0.9, 0.92))
        boule(0.36, irc, (0, -0.86, -0.22), pu, (1.1, 0.6, 0.6))
        boule(0.35, noir, (0, -0.95, 0.02), pu, (1, 0.6, 0.95))
        boule(0.17, ecl, (-0.2, -1.12, 0.24), pu, (1, 0.5, 0.9), sub=2)
        boule(0.08, ecl, (0.2, -1.12, -0.2), pu, (1, 0.5, 0.9), sub=2)
        j["pupilles"].append(pu)
        pa = vide("paupiere", (0, 0, 0), oe)      # demi-coque qui bascule
        cle = "coque"

        def coque(bm):
            bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=20, radius=1.3)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.02], context="VERTS")
        from base import _mesh, _objet
        o = _objet(_mesh((cle, 1), coque), P, (0, 0, 0), (0, 0, 0), pa)
        o.scale = (0.94, 1.0, 0.94)
        tube([(math.cos(math.radians(a)) * 1.24, math.sin(math.radians(a)) * 1.32, -0.02) for a in range(180, 361, 15)], 0.075, cil, pa)
        j["paup"].append(pa)
        so = vide("sourcil", (x, f - 0.022, 0.365), T)
        meches(("sourcil", s), [([(-0.075 * s, 0, 0.0), (-0.04 * s, -0.004, 0.012), (0.01 * s, -0.004, 0.018), (0.05 * s, 0.002, 0.01), (0.082 * s, 0.014, -0.012)],
                                 [0.013, 0.02, 0.019, 0.013, 0], 0.7)], C, so)
        j["sourcils"].append((so, s))
        boite((0.055, 0.1, 0.12), P, (s * 0.278, 0.02, 0.2), parent=T, r=0.027, seg=4)
        boule(0.045, mat("#f09a86", 0.7, sss=0.2), (s * 0.19, f + 0.024, 0.125), T, (1.2, 0.3, 0.75))
    boule(0.034, P, (0, f - 0.008, 0.15), T, (1, 0.9, 0.85))
    # bouche : ouverte + trois traits
    bo = vide("bouche", (0, f - 0.004, 0.078), T)
    boule(0.05, mat("#4a1414", 0.5), (0, 0, 0), bo, (1.15, 0.22, 1))
    boite((0.075, 0.012, 0.018), blanc, (0, -0.008, 0.03), parent=bo, r=0.005)
    boule(0.026, mat("#e0706a", 0.4), (0, -0.006, -0.026), bo, (1.3, 0.3, 0.6))
    j["bouche"] = bo
    lev = mat("#7a2e28", 0.5)
    j["traits"] = {}
    for n_, l, cr in (("sourire", 0.07, -0.034), ("triste", 0.05, 0.026), ("droit", 0.045, -0.004)):
        o = meches(("trait", n_), _arc(l, cr, 0.0095), lev, T, (0, f - 0.004, 0.085 if n_ != "triste" else 0.066))
        j["traits"][n_] = o
    if barbe:
        Bm = mat(barbe, 0.6, grain=0.3, echelle=40, var=0.2)
        g2 = random.Random(3)
        L = []
        for k in range(46):
            u = k / 45 * 2 - 1
            for q in range(2):
                x = u * 0.265
                y = -0.235 + max(0, abs(u) - 0.7) * 0.55 - q * 0.012
                z0 = 0.1 + max(0, abs(u) - 0.55) * 0.28 - (0.09 if abs(u) < 0.42 else 0)
                l = g2.uniform(0.09, 0.14) * (1.25 - abs(u) * 0.6)
                L.append(([(x, y + 0.02, z0), (x * 1.01, y - 0.02, z0 - l * 0.35), (x * 0.96 + 0.01, y - 0.02, z0 - l * 0.75), (x * 0.9 + g2.uniform(-0.02, 0.02), y, z0 - l)], [0.02, 0.026, 0.018, 0], 0.7))
        for s in (-1, 1):
            for q in range(3):
                L.append(([(s * 0.005, -0.262, 0.128 - q * 0.006), (s * 0.06, -0.268, 0.128 - q * 0.008), (s * 0.115, -0.258, 0.105 - q * 0.012), (s * 0.15, -0.245, 0.118 - q * 0.02)], [0.016, 0.02, 0.014, 0], 0.8))
        meches(("barbe", 1), L, Bm, T)
    if lunettes:
        for s in (-1, 1):
            tube([(s * 0.118 + math.cos(a / 24 * math.tau) * 0.1, f - 0.05, 0.225 + math.sin(a / 24 * math.tau) * 0.1) for a in range(25)], 0.009, METAL, T)
        tube([(-0.02, f - 0.05, 0.235), (0.02, f - 0.05, 0.235)], 0.008, METAL, T)
    # coiffe
    if coiffe != "chauve":
        v = graine % 5
        ch = meches(("chev", coiffe, v), _cheveux(coiffe, v), C, T)
        if style_dos(coiffe):
            boite((0.5, 0.14, 0.36), C, (0, 0.175, 0.26), parent=T, r=0.065, seg=5)
            boite((0.5, 0.4, 0.12), C, (0, 0.03, 0.42), parent=T, r=0.055, seg=5)
        if bonnet or chapeau:
            ch.scale = (0.97, 0.97, 0.9)
    if bonnet:
        N, N2 = mat(bonnet, 0.95, grain=0.9, echelle=50, var=0.15), mat("#efe6d6", 0.95, grain=1.0, echelle=55)
        boite((0.63, 0.59, 0.3), N, (0, 0.01, 0.48), parent=T, r=0.14, seg=7, haut=0.86)
        boite((0.665, 0.62, 0.11), N2, (0, 0.005, 0.385), parent=T, r=0.05, seg=4)
        for k in range(22):
            a = k / 22 * math.tau
            sx, sy = math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)) * 0.335, math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a)) * 0.312
            boite((0.02, 0.02, 0.1), mat("#d9cdb8", 0.95), (sx, sy + 0.005, 0.385), parent=T, r=0.009)
        boule(0.1, N2, (0, 0.02, 0.67), T)
    if chapeau == "haut":
        V = mat("#17161c", 0.45, coat=0.3)
        cyl(0.4, 0.03, V, (0, 0, 0.46), parent=T, seg=48)
        cyl(0.27, 0.42, V, (0, 0, 0.67), parent=T, seg=48, r2=0.3)
        cyl(0.284, 0.075, mat("#a8262e", 0.6), (0, 0, 0.51), parent=T, seg=48)
    if tenue == 'robe':
        for k in range(12):
            boule(0.02, FIL, (-0.22 + k * 0.04, -0.152, 0.36 - abs(k - 5.5) * 0.012), t, sub=2)
        boite((0.52, 0.32, 0.055), CUIR, (0, 0, 0.07), parent=t, r=0.02)
        for k in range(9):
            boite((0.035, 0.012, 0.035), FIL, (-0.24 + k * 0.06, -0.206, -0.17), (0, 0.78, 0), t, r=0.005)
    MOBILE[0] = 0
    if neige:
        NE = mat("#f1f5fd", 0.6, grain=0.7, echelle=30)
        for s in (-1, 1):
            for k in range(3):
                boule(0.05, NE, (s * (0.28 + k * 0.035), g.uniform(-0.05, 0.05), 0.485 - k * 0.012), t, (1.2, 1, 0.4), sub=2)
    return j


# paupiere 0 ouverte..1 fermee, inclinaison sourcil (+ = triste), hauteur, trait, ouverture (l, h)
EXPR = {
    "neutre": (0.24, 0.0, 0.0, "droit", (0.9, 0.35)),
    "sourire": (0.27, 0.06, 0.012, "sourire", (1.3, 0.55)),
    "joie": (0.24, 0.1, 0.03, None, (1.55, 0.85)),
    "triste": (0.27, 0.42, 0.012, "triste", (0.8, 0.45)),
    "pleure": (0.35, 0.5, 0.018, "triste", (0.9, 0.5)),
    "peur": (0.12, 0.34, 0.035, None, (0.95, 1.05)),
    "surpris": (0.10, 0.08, 0.045, None, (0.7, 0.95)),
    "colere": (0.36, -0.42, -0.018, "triste", (1.0, 0.55)),
    "serein": (0.33, 0.14, 0.006, "sourire", (1.1, 0.4)),
    "dort": (1.0, 0.1, 0.0, "droit", (0.6, 0.3)),
}


def melange(a, b, k):
    return a + (b - a) * k


def visage(j, nom="neutre", cligne=0.0, regard=(0.0, 0.0), parle=0.0, vers=None, k=0.0):
    """vers/k : fondu vers une autre expression."""
    e, e2 = EXPR[nom], EXPR[vers or nom]
    pa, inc, haut = (melange(e[i], e2[i], k) for i in range(3))
    trait, (bl, bh) = (e2 if k > 0.5 else e)[3:5]
    fe = max(pa, cligne)
    for p, s in zip(j["paup"], (-1, 1)):      # inc > 0 : coin externe qui tombe (triste)
        p.rotation_euler = (math.radians(-60 + 100 * fe), s * inc * 0.75 * (1 - cligne), 0)
    for so, s in j["sourcils"]:
        so.location.z = 0.365 + haut - 0.02 * fe
        so.rotation_euler.y = s * inc
    for pu in j["pupilles"]:
        pu.location = (regard[0] * 0.3, 0, regard[1] * 0.26)
    ouvert = parle > 0.12 or trait is None
    j["bouche"].scale = (bl, 1, max(0.12, bh * (0.35 + 0.75 * parle) if trait else bh * (0.8 + 0.3 * parle))) if ouvert else (0, 0, 0)
    for n, o in j["traits"].items():
        o.scale = (1, 1, 1) if (n == trait and not ouvert) else (0, 0, 0)


def bouge_levres(t):
    return max(0.0, 0.55 + 0.45 * math.sin(t * 23) * math.sin(t * 9.1 + 1))


def pose(j, t=0.0, marche=0.0, phase=0.0, g=(0.0, 0.0, 0.12), d=(0.0, 0.0, 0.12), cadence=8.0):
    """g / d : (lever avant, ecarter, plier le coude) en radians."""
    w = t * cadence + phase
    s = math.sin(w) * marche
    j["jambe_g"].rotation_euler = (s * 0.75, 0, 0)
    j["jambe_d"].rotation_euler = (-s * 0.75, 0, 0)
    j["corps"].location = (0, 0, abs(math.cos(w)) * 0.045 * marche + math.sin(t * 2 + phase) * 0.004)
    j["corps"].rotation_euler = (0, math.sin(w) * 0.03 * marche, 0)
    j["torse"].rotation_euler = (0.09 * marche, 0, math.sin(w) * 0.06 * marche)
    j["torse"].scale.z = 1 + math.sin(t * 2.4 + phase) * 0.008
    for c, (lv, ec, pl), k in (("g", g, -1), ("d", d, 1)):
        j["bras_" + c].rotation_euler = (-lv - s * 0.7 * k + math.sin(t * 1.7 + phase) * 0.02, -k * (0.07 + ec), 0)
        j["coude_" + c].rotation_euler = (-pl - marche * 0.5, 0, 0)
    if "pan" in j:
        j["pan"].rotation_euler = (0.06 + math.sin(t * 3 + phase) * 0.05 + marche * 0.3 * abs(math.sin(w)), -0.12 + math.sin(t * 2.3 + phase) * 0.06, 0)


def assis(j):
    j["corps"].location.z -= 0.4
    for c, s in (("g", -1), ("d", 1)):
        j["jambe_" + c].rotation_euler = (-1.12, 0, s * 0.1)


def os_(j):
    l = [j[k] for k in ("R", "corps", "torse", "jambe_g", "jambe_d", "bras_g", "bras_d", "coude_g", "coude_d", "tete", "bouche")]
    return l + j["paup"] + [s for s, _ in j["sourcils"]] + j["pupilles"] + list(j["traits"].values()) + ([j["pan"]] if "pan" in j else [])


def larmes(j):
    """Deux larmes qui coulent ; a animer avec couler()."""
    m = mat("#bfe6ff", 0.02, coat=1.0, emis=0.35)
    return [boule(0.02, m, (s * 0.125, -0.262, 0.1), j["tete"], (0.8, 0.6, 1.4)) for s in (-1, 1)]


def couler(L, t, t0):
    for i, o in enumerate(L):
        u = (t - t0 - i * 0.5)
        v = (u % 1.8) / 1.8
        k = 0 if u < 0 else min(1, v * 6) * (1 if v < 0.9 else 0)
        o.scale = (0.8 * k, 0.6 * k, 1.4 * k)
        o.location.z = 0.125 - max(0, v) ** 1.6 * 0.13
