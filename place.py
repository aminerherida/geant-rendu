"""La grande place un soir de reveillon : paves, neige, facades, horloge, guirlandes, sapin, foule, feux.
Le centre est en (0, 0) ; la tour de l'horloge est au fond (+Y)."""
import math, random
from mathutils import Vector
import bpy
from base import *
import base, decors

HIVER = [True]
NUIT = [True]
NEIGES = {'#dfe6f5', '#e3eaf8', '#e9effa', '#cfe2ff'}
_mat0 = mat


def mat(c, *a, **k):
    m = _mat0(c, *a, **k)
    if c in NEIGES:
        m['neige'] = 1
    return m


def _filtre(f, i):
    def g(*a, **k):
        m = a[i]
        if not HIVER[0] and m and 'neige' in m:
            return None
        return f(*a, **k)
    return g


boite, boule, cyl = _filtre(base.boite, 1), _filtre(base.boule, 1), _filtre(base.cyl, 2)

ROUGE, OR = "#a8262e", "#c89a45"


def nuit():
    decors.ciel(haut="#1d3270", bas="#8a86c4", nuage="#b08fb8", force=1.25)
    lumiere("SUN", (0, 0, 40), "#b9caff", 2.6, rot=(math.radians(48), math.radians(-32), 0), taille=3)


def jour():
    decors.ciel(haut="#5fa4e0", bas="#dcecf8", nuage="#ffffff", force=1.05)
    lumiere("SUN", (0, 0, 40), "#ffe9c4", 4.2, rot=(math.radians(46), math.radians(-28), 0), taille=2)


def sol(graine=3):
    g = random.Random(graine)
    boite((140, 140, 0.4), mat("#c6d0e6" if HIVER[0] else "#8fae78", 0.8, grain=0.5, echelle=2), (0, 0, -0.24), r=0)
    paves = [mat(c, 0.32, grain=0.5, echelle=14, var=0.4) for c in ("#7d7a88", "#6c6d7c", "#8b8390")]
    y = -16.0
    k = 0
    while y < 15:
        x = -14.0 + (k % 2) * 0.27
        while x < 14:
            boite((0.5, 0.34, 0.09), g.choice(paves), (x, y, -0.035 + g.uniform(-0.008, 0.008)), (0, 0, g.uniform(-0.04, 0.04)), r=0.035, seg=2)
            x += 0.54
        y += 0.38
        k += 1
    neige = mat("#dfe6f5", 0.55, grain=0.8, echelle=9, sss=0.2)
    for _ in range(520):  # tas et plaques de neige, plus gros pres des bords
        x, y = g.uniform(-13.5, 13.5), g.uniform(-15.5, 14.5)
        bord = max(abs(x) / 13.5, (y + 1) / 15.5)
        if bord < 0.62 and g.random() < 0.82:
            continue
        r = g.uniform(0.1, 0.3) * (1 + 2.2 * max(0, bord - 0.7))
        boule(r, neige, (x, y, -0.02), echelle=(1.3, 1.1, g.uniform(0.12, 0.34)), rot=(0, 0, g.random() * 3), sub=3)


def fenetre(x, y, z, g, parent, allumee):
    bois = mat("#efe4cf", 0.6)
    vitre = mat(g.choice(("#ffcf82", "#ffb862", "#ffe2ae")), 0.4, emis=g.uniform(2.4, 4.2) * (1 if NUIT[0] else 0.12)) if allumee else mat("#14203a", 0.08, 0.6)
    boite((0.86, 0.05, 1.18), vitre, (x, y, z), parent=parent, r=0)
    for dx in (-0.46, 0, 0.46):
        boite((0.07 if dx else 0.04, 0.08, 1.24), bois, (x + dx, y - 0.04, z), parent=parent, r=0.012)
    for dz in (-0.62, 0.1, 0.62):
        boite((1.0, 0.09, 0.07), bois, (x, y - 0.045, z + dz), parent=parent, r=0.012)
    boite((1.16, 0.24, 0.09), bois, (x, y - 0.1, z - 0.7), parent=parent, r=0.025)
    boite((1.1, 0.26, 0.09), mat("#e9effa", 0.6, grain=0.8, echelle=20), (x, y - 0.11, z - 0.62), parent=parent, r=0.04)
    if allumee and g.random() < 0.5:  # rideaux
        for s in (-1, 1):
            boite((0.18, 0.02, 1.1), mat(g.choice((ROUGE, "#2f5a50", "#6a3f6e")), 0.8), (x + s * 0.33, y - 0.028, z), (0, s * 0.09, 0), parent, r=0.008)


def maison(pos, angle, l, etages, coul, g):
    R = vide("maison", pos)
    R.rotation_euler.z = angle
    h = 3.0 + etages * 2.1
    mur = mat(coul, 0.85, grain=0.35, echelle=12, var=0.22)
    pierre = mat("#c7bda9", 0.8, grain=0.4, echelle=8, var=0.2)
    boite((l, 3.0, h), mur, (0, 1.5, h / 2), parent=R, r=0.06)
    boite((l + 0.1, 0.22, 0.28), pierre, (0, -0.05, 2.75), parent=R, r=0.04)
    for s in (-1, 1):
        for k in range(int(h / 0.45)):
            boite((0.42 if k % 2 else 0.3, 0.12, 0.4), pierre, (s * (l / 2 - 0.16), -0.04, 0.22 + k * 0.45), parent=R, r=0.025)
    # boutique
    boite((l - 1.3, 0.1, 1.9), mat("#ffc877", 0.4, emis=1.8 if NUIT[0] else 0.2), (0, -0.02, 1.15), parent=R, r=0)
    bois = mat(g.choice(("#35231a", "#1f3b34", "#4a1c20")), 0.45, grain=0.3, echelle=15)
    n = max(2, int(l))
    for i in range(n + 1):
        boite((0.08, 0.14, 1.95), bois, (-(l - 1.3) / 2 + i * (l - 1.3) / n, -0.07, 1.15), parent=R, r=0.015)
    boite((l - 1.1, 0.2, 0.45), bois, (0, -0.08, 0.22), parent=R, r=0.03)
    for i in range(int((l - 1.6) / 0.28)):  # objets en vitrine
        x = -(l - 1.7) / 2 + i * 0.28
        boite((0.18, 0.16, g.uniform(0.18, 0.55)), mat(g.choice((ROUGE, OR, "#2f6f73", "#7b5b8e")), 0.5), (x, -0.14, 0.62), parent=R, r=0.03)
    store = (mat(g.choice((ROUGE, "#1f6a58", "#8a5a2a")), 0.8), mat("#efe6d2", 0.8))
    m = int((l - 0.9) / 0.42)
    for i in range(m):
        x = -(m - 1) * 0.21 + i * 0.42
        boite((0.42, 0.95, 0.06), store[i % 2], (x, -0.45, 2.3), (0.42, 0, 0), R, r=0.015)
        cyl(0.21, 0.05, store[i % 2], (x, -0.87, 2.09), (math.pi / 2, 0, 0), R, seg=16)
    lumiere("AREA", (0, -0.75, 1.9), "#ffb866", 60 if NUIT[0] else 2, R, rot=(math.radians(62), 0, 0), taille=l * 0.6)
    # fenetres, balcons
    cols = int((l - 0.8) // 1.5)
    for e in range(etages):
        z = 3.85 + e * 2.1
        for c in range(cols):
            x = (c - (cols - 1) / 2) * 1.5
            fenetre(x, -0.01, z, g, R, g.random() < 0.55)
            if e == 0 and g.random() < 0.45:
                fer = mat("#17181d", 0.4, 0.9)
                boite((1.3, 0.45, 0.08), pierre, (x, -0.22, z - 0.78), parent=R, r=0.02)
                for k in range(9):
                    cyl(0.016, 0.5, fer, (x - 0.6 + k * 0.15, -0.42, z - 0.5), parent=R, seg=8)
                boite((1.3, 0.05, 0.05), fer, (x, -0.42, z - 0.24), parent=R, r=0.012)
    # toit enneige, cheminees, glacons
    neige = mat("#e3eaf8", 0.55, grain=0.8, echelle=7, sss=0.2)
    boite((l + 0.3, 3.5, 0.2), mat("#1d2230", 0.6), (0, 1.5, h + 0.08), parent=R, r=0.04)
    boite((l + 0.15, 2.9, 1.5), mat("#262c3e", 0.6, var=0.3, echelle=6), (0, 1.7, h + 0.85), parent=R, r=0.04, haut=0.55)
    boite((l * 0.66, 1.9, 0.3), neige, (0, 1.7, h + 1.65), parent=R, r=0.14, seg=5)
    boite((l + 0.34, 0.5, 0.2), neige, (0, -0.08, h + 0.24), parent=R, r=0.095, seg=5)
    for k in range(int(l * 7)):
        cyl(0.028, g.uniform(0.07, 0.3), mat("#cfe2ff", 0.08, coat=1.0, emis=0.12), (-l / 2 + k / 7, -0.3, h + 0.05), (math.pi, 0, 0), R, seg=6, r2=0.002)
    for s in (-1, 1):
        boite((0.45, 0.45, 1.1), mat("#6e3b30", 0.9, grain=0.6, echelle=12), (s * l * 0.28, 2.1, h + 1.7), parent=R, r=0.04)
        boite((0.55, 0.55, 0.16), neige, (s * l * 0.28, 2.1, h + 2.3), parent=R, r=0.07)


LOIN = [96]


def facades(graine=7):
    g = random.Random(graine)
    coul = ["#c4745c", "#dfae6e", "#7d95bd", "#98ab7c", "#c27a8c", "#e6c896", "#9080a8"]
    i = 0
    for cote, angle in ((-1, math.pi / 2), (1, -math.pi / 2)):
        y = -15.0
        while y < 14:
            l = g.uniform(4.2, 6.0)
            maison((cote * 11.5, y + l / 2, 0), angle, l, g.choice((2, 3, 3)), coul[i % 7], g)
            y += l + 0.06
            i += 1
    for x, l in ((-12.6, 5.6), (-18.3, 5.6), (12.6, 5.6), (18.3, 5.6)):
        maison((x, 14.5, 0), 0, l, g.choice((2, 3)), coul[i % 7], g)
        i += 1
    for k in range(LOIN[0]):  # toits lointains pour le fond des survols
        a = g.uniform(0, math.tau)
        r = g.uniform(31, 75)
        maison((math.cos(a) * r, math.sin(a) * r, 0), a - math.pi / 2, g.uniform(4, 6), g.choice((1, 2, 3)), coul[k % 7], g) if k % 2 == 0 else None


def horloge(y=15.5):
    """Tour avec grand cadran ; renvoie les aiguilles (minutes, heures)."""
    pierre = mat("#b8ab94", 0.82, grain=0.5, echelle=5, var=0.3)
    sombre = mat("#8d8271", 0.82, grain=0.5, echelle=6, var=0.3)
    neige = mat("#e3eaf8", 0.55, grain=0.8, echelle=7, sss=0.2)
    boite((5.0, 4.0, 14), pierre, (0, y, 7), r=0.12)
    for z in (0.3, 4.2, 8.2, 13.9):
        boite((5.5, 4.5, 0.45), sombre, (0, y, z), r=0.1)
        boite((5.3, 0.4, 0.16), neige, (0, y - 2.15, z + 0.28), r=0.07)
    for s in (-1, 1):
        for k in range(30):
            boite((0.6 if k % 2 else 0.42, 0.18, 0.4), sombre, (s * 2.3, y - 2.03, 0.8 + k * 0.44), r=0.04)
        boite((0.7, 0.3, 2.0), mat("#ffbf6a", 0.4, emis=2.5), (s * 1.0, y - 1.95, 6.2), r=0.1)
    boite((1.8, 0.3, 2.9), mat("#3a2216", 0.6, grain=0.5, echelle=10, var=0.4), (0, y - 1.95, 1.45), r=0.25)
    z = 11.0
    cyl(2.0, 0.3, mat("#2b2118", 0.4, 0.7), (0, y - 2.1, z), (math.pi / 2, 0, 0), seg=64)
    cyl(1.78, 0.34, mat("#ffedc4", 0.5, emis=2.0), (0, y - 2.12, z), (math.pi / 2, 0, 0), seg=64)
    tube([(math.sin(a / 48 * math.tau) * 1.9, y - 2.3, z + math.cos(a / 48 * math.tau) * 1.9) for a in range(49)], 0.09, mat(OR, 0.3, 1.0))
    noir = mat("#0e0b08", 0.4, 0.8)
    for k in range(60):
        a = k / 60 * math.tau
        l = 0.3 if k % 5 == 0 else 0.1
        boite((0.09 if k % 5 == 0 else 0.03, 0.05, l), noir, (math.sin(a) * (1.62 - l / 2), y - 2.31, z + math.cos(a) * (1.62 - l / 2)), (0, a, 0), r=0.008)
    aiguilles = []
    for long, ep, dy in ((1.5, 0.09, -2.4), (1.0, 0.14, -2.36)):
        piv = vide("aig", (0, y + dy, z))
        boite((ep, 0.05, long), noir, (0, 0, long / 2 - 0.15), parent=piv, r=0.02)
        aiguilles.append(piv)
    boule(0.14, mat(OR, 0.3, 1.0), (0, y - 2.45, z))
    lumiere("AREA", (0, y - 3.4, z - 1.8), "#ffdca0", 90, rot=(math.radians(120), 0, 0), taille=2)
    boite((5.4, 4.4, 4.2), mat("#232a40", 0.5, var=0.3, echelle=4), (0, y, 16.2), r=0.1, haut=0.08)
    boite((2.4, 2.0, 0.5), neige, (0, y, 17.6), r=0.24, haut=0.6)
    cyl(0.06, 1.6, mat(OR, 0.3, 1.0), (0, y, 19.0))
    boule(0.2, mat("#ffd680", 0.3, emis=8), (0, y, 19.9))
    return aiguilles


def heure(aiguilles, secondes_avant_minuit):
    m = secondes_avant_minuit / 60
    aiguilles[0].rotation_euler.y = -m / 60 * math.tau
    aiguilles[1].rotation_euler.y = -m / 720 * math.tau


def guirlandes(graine=5, rangs=range(-13, 14, 4)):
    g = random.Random(graine)
    fil = mat("#111318", 0.6)
    teintes = ["#ffd37a", "#ff7a5c", "#8fd0ff", "#a8f08a", "#ffd37a", "#ffd37a"]
    for i, y in enumerate(rangs):
        pts = []
        for k in range(41):
            u = k / 40
            pts.append((-11.4 + u * 22.8, y + math.sin(u * math.pi) * (1.0 if i % 2 else -1.0), 6.4 - math.sin(u * math.pi) * 1.5))
        tube(pts, 0.014, fil)
        for k, p in enumerate(pts[1:-1]):
            cyl(0.035, 0.07, fil, (p[0], p[1], p[2] - 0.05), seg=8)
            boule(0.075, mat(teintes[(k + i) % 6], 0.4, emis=11), (p[0], p[1], p[2] - 0.13), echelle=(1, 1, 1.3), sub=2)


def sapin(pos=(-6.6, 8.0, 0), graine=11):
    g = random.Random(graine)
    R = vide("sapin", pos)
    cyl(0.3, 1.0, mat("#4a2e1c", 0.9, grain=0.6, echelle=10), (0, 0, 0.5), parent=R)
    verts = [mat(c, 0.75, var=0.3, echelle=8) for c in ("#14442f", "#1b5238", "#0f3727")]
    neige = mat("#e3eaf8", 0.55, grain=0.8, echelle=7)
    for e in range(9):
        z, r = 1.0 + e * 0.55, 2.3 * (1 - e / 10)
        for k in range(int(r * 20) + 6):
            a = k / (int(r * 20) + 6) * math.tau + e
            x, y = math.cos(a) * r * 0.72, math.sin(a) * r * 0.72
            cyl(0.26, r * 0.85, g.choice(verts), (x, y, z), (0, math.radians(104), a), R, seg=7, r2=0.01)
            if k % 4 == 0:
                boule(0.17, neige, (x * 1.2, y * 1.2, z + 0.1), R, (1.2, 1.2, 0.45), sub=2)
            if k % 3 == 0:
                c = g.choice((ROUGE, OR, "#3f7ac9"))
                boule(0.13, mat(c, 0.18, 0.8), (x * 1.35, y * 1.35, z - 0.18), R, sub=3)
            if k % 2 == 0:
                boule(0.04, mat("#ffe29a", 0.4, emis=16), (x * 1.42, y * 1.42, z + 0.02), R, sub=1)
    boule(0.3, mat("#ffd36a", 0.3, emis=12), (0, 0, 6.2), R)
    lumiere("POINT", (0, -2.0, 3.0), "#ffc76a", 120, R, taille=0.6)


def mobilier():
    fer = mat("#1a1c22", 0.4, 0.9)
    bois = mat("#6a3f24", 0.5, grain=0.4, echelle=12, var=0.4)
    neige = mat("#e3eaf8", 0.55, grain=0.8, echelle=7)
    for x in (-7.6, 7.6):
        for y in (-10, -3, 4, 10):
            cyl(0.18, 0.4, fer, (x, y, 0.2))
            cyl(0.07, 3.4, fer, (x, y, 2.0), seg=12)
            boite((0.44, 0.44, 0.5), mat("#ffd089", 0.3, emis=7 if NUIT[0] else 0.1), (x, y, 3.9), parent=None, r=0.08, haut=1.2)
            boite((0.66, 0.66, 0.14), fer, (x, y, 4.24), r=0.05)
            boite((0.56, 0.56, 0.14), neige, (x, y, 4.37), r=0.065)
            lumiere("POINT", (x * 0.94, y, 3.6), "#ffb45e", 170 if NUIT[0] else 0, taille=0.25)
    for x, y, a in ((-8.6, -6.5, math.pi / 2), (8.6, 0.5, -math.pi / 2), (8.6, -7, -math.pi / 2)):
        R = vide("banc", (x, y, 0))
        R.rotation_euler.z = a
        for i in range(3):
            boite((1.7, 0.14, 0.06), bois, (0, -0.16 + i * 0.16, 0.48), parent=R, r=0.02)
            boite((1.7, 0.05, 0.13), bois, (0, 0.27, 0.66 + i * 0.16), parent=R, r=0.02)
        boite((1.5, 0.3, 0.09), neige, (0, 0, 0.55), parent=R, r=0.042)
        for s in (-0.75, 0.75):
            boite((0.09, 0.5, 0.48), fer, (s, 0.03, 0.24), parent=R, r=0.025)


def neige_qui_tombe(n=2600, graine=21):
    """Trois nappes de flocons ; les deplacer vers le bas pour les faire tomber."""
    g = random.Random(graine)
    blanc = mat("#f4f8ff", 0.5, emis=1.1)
    nappes = [vide(f"nappe{k}") for k in range(3)]
    for i in range(n):
        x, y, z = g.uniform(-15, 15), g.uniform(-18, 17), g.uniform(0, 34)
        boule(g.uniform(0.01, 0.028), blanc, (x, y, z), nappes[i % 3], sub=1)
    return nappes


def tomber(nappes, t):
    for k, n in enumerate(nappes):
        n.location = (math.sin(t * 0.7 + k * 2) * 0.35 + t * 0.12, math.cos(t * 0.5 + k) * 0.25, -t * (0.65 + k * 0.22))


def feux(centres, graine=31):
    """Bouquets de feux d'artifice ; renvoie [(noeud, instant)] a passer a eclater()."""
    g = random.Random(graine)
    res = []
    for (x, y, z, t0, coul) in centres:
        R = vide("feu", (x, y, z))
        m = mat(coul, 0.5, emis=30)
        for _ in range(130):
            v = Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 1))).normalized() * g.uniform(0.75, 1.0)
            q = v.to_track_quat("Z", "Y").to_euler()
            cyl(0.025, 0.28, m, tuple(v * 2.6), q, R, seg=5, r2=0.004)
        R.scale = (0, 0, 0)
        res.append((R, t0))
    return res


def eclater(bouquets, t):
    for R, t0 in bouquets:
        u = t - t0
        k = 0 if u < 0 or u > 2.2 else (1 - math.exp(-u * 3.2)) * 1.25
        R.scale = (k, k, k)
        if "z" not in R:
            R["z"] = R.location.z
        R.location.z = R["z"] - max(0, u) ** 2 * 0.28



def grouper(f, loc, angle=0.0):
    """Construit avec f puis deplace l'ensemble."""
    avant = set(bpy.data.objects)
    r = f()
    R = vide("groupe", loc)
    R.rotation_euler.z = angle
    for o in set(bpy.data.objects) - avant - {R}:
        if o.parent is None:
            o.parent = R
    return r


def chalet(pos, angle, coul, g):
    """Echoppe du marche de Noel."""
    R = vide("chalet", pos)
    R.rotation_euler.z = angle
    bois = mat("#a56a3c", 0.6, grain=0.5, echelle=9, var=0.4)
    fonce = mat("#5e3620", 0.6, grain=0.5, echelle=9, var=0.4)
    neige = mat("#e3eaf8", 0.55, grain=0.8, echelle=7, sss=0.2)
    for k in range(5):
        boite((2.5, 0.09, 0.19), bois, (0, 0, 0.12 + k * 0.2), parent=R, r=0.025)
    boite((2.7, 0.55, 0.08), fonce, (0, -0.1, 1.08), parent=R, r=0.03)
    for s in (-1, 1):
        for y in (0, 1.5):
            boite((0.12, 0.12, 2.3), fonce, (s * 1.22, y, 1.15), parent=R, r=0.03)
        boite((0.08, 1.5, 1.0), bois, (s * 1.22, 0.75, 0.5), parent=R, r=0.02)
    boite((2.5, 0.08, 2.2), bois, (0, 1.5, 1.1), parent=R, r=0.02)
    for s, a in ((-1, 0.55), (1, -0.55)):
        boite((3.0, 1.35, 0.09), fonce, (0, 0.75 + s * 0.58, 2.55), (-a, 0, 0), R, r=0.03)
        boite((3.05, 1.3, 0.16), neige, (0, 0.75 + s * 0.58, 2.67), (-a, 0, 0), R, r=0.075, seg=4)
    boite((1.5, 0.06, 0.32), mat(coul, 0.6), (0, -0.52, 2.12), parent=R, r=0.04)
    for k in range(15):
        boule(0.045, mat(("#ffd37a", "#ff7a5c", "#8fd0ff", "#a8f08a")[k % 4], 0.4, emis=9 if NUIT[0] else 1), (-1.4 + k * 0.2, -0.5, 1.93 - 0.08 * math.sin(k / 14 * math.pi * 3) ** 2), R, sub=2)
    for k in range(9):
        x = -1.05 + k * 0.26
        q = k % 3
        if q == 0:
            boite((0.2, 0.2, g.uniform(0.15, 0.32)), mat(g.choice(("#c8303a", "#2f6fb0", "#3f8f5a", "#8a4fa0")), 0.45), (x, -0.12, 1.25), parent=R, r=0.025)
        elif q == 1:
            cyl(0.08, 0.2, mat("#e9dcc0", 0.4), (x, -0.12, 1.22), parent=R)
        else:
            boule(0.1, mat(g.choice(("#d9a12b", "#c8303a", "#e8e0d0")), 0.25, coat=0.6), (x, -0.12, 1.21), R)
    lumiere("AREA", (0, 0.5, 2.2), "#ffbe70", 45 if NUIT[0] else 3, R, taille=1.4)
    return R


def bonhomme(pos, k=1.0):
    R = vide("bonhomme", pos)
    R.scale = (k,) * 3
    n = mat("#e3eaf8", 0.55, grain=0.8, echelle=9, sss=0.2)
    if not HIVER[0]:
        return
    for z, r in ((0.35, 0.42), (0.95, 0.31), (1.4, 0.23)):
        boule(r, n, (0, 0, z), R, (1, 1, 0.92))
    noir = mat("#15120f", 0.4)
    for x, z in ((-0.08, 1.47), (0.08, 1.47), (0, 1.05), (0, 0.9)):
        boule(0.03, noir, (x, -0.21 if z > 1.2 else -0.3, z), R, sub=2)
    cyl(0.035, 0.26, mat("#ee7a2a", 0.6), (0, -0.32, 1.4), (math.pi / 2, 0, 0), R, r2=0.003)
    tube([(math.cos(a / 16 * math.tau) * 0.24, math.sin(a / 16 * math.tau) * 0.24, 1.21) for a in range(17)], 0.06, mat("#c8303a", 0.9, grain=0.8, echelle=40), R)
    for s in (-1, 1):
        tube([(s * 0.28, 0, 1.0), (s * 0.5, -0.04, 1.16), (s * 0.68, -0.04, 1.3)], 0.018, mat("#4a2e1c", 0.9), R)


def decorer(guir=range(-13, 14, 4)):
    """La grande place au complet, sans personnages."""
    g = random.Random(17)
    (nuit if NUIT[0] else jour)()
    sol(); facades(); mobilier()
    aig = grouper(lambda: horloge(0), (-9.6, 27, 0))
    if NUIT[0]:
        guirlandes(rangs=guir)
        sapin((7.2, 9.6, 0))
    for k, (x, y, a) in enumerate(((-9.3, -11.5, 1), (-9.3, -7.2, 1), (-9.3, 1.2, 1), (-9.3, 6.8, 1), (9.3, -11.5, -1), (9.3, -3.6, -1), (9.3, 4.6, -1))):
        chalet((x, y, 0), a * math.pi / 2, ("#a8262e", "#1f6a58", "#2f5f9f", "#a8262e")[k % 4], g)
    bonhomme((-6.4, -9.2, 0)); bonhomme((6.5, 1.6, 0), 0.8)
    return aig


def cerisier(pos, graine=1):
    g = random.Random(graine)
    R = vide("cerisier", pos)
    tr = mat("#5a3a2c", 0.9, grain=0.7, echelle=9, var=0.3)
    tube([(0, 0, 0), (0.08, 0, 0.9), (-0.04, 0, 1.8), (0.05, 0, 2.6)], 0.15, tr, R)
    fl = [mat(c, 0.75, sss=0.25) for c in ("#f7b6cc", "#fbd0de", "#ee9dba", "#fde4ec")]
    for k in range(9):
        a, r = k / 9 * math.tau, g.uniform(0.8, 1.5)
        b = Vector((math.cos(a) * r, math.sin(a) * r, g.uniform(3.0, 4.1)))
        tube([(0.02, 0, 1.7 + k * 0.08), tuple(b * 0.55 + Vector((0, 0, 1.1))), tuple(b)], 0.05, tr, R)
        for _ in range(95):
            v = Vector((g.gauss(0, 1), g.gauss(0, 1), g.gauss(0, 0.8))).normalized() * g.uniform(0.35, 0.85)
            boule(g.choice((0.07, 0.09, 0.12)), g.choice(fl), tuple(b + v), R, (1, 1, 0.7), sub=1)
    for _ in range(170):
        a, r = g.random() * math.tau, g.uniform(0.2, 3)
        boule(0.045, g.choice(fl), (math.cos(a) * r, math.sin(a) * r, 0.02), R, (1, 1, 0.25), sub=1)


def petales(n=420):
    g = random.Random(4)
    fl = [mat(c, 0.75, emis=0.15) for c in ("#f7b6cc", "#fbd0de")]
    R = [vide(f"p{k}") for k in range(3)]
    for i in range(n):
        boule(0.028, fl[i % 2], (g.uniform(-6, 6), g.uniform(-9, 9), g.uniform(0, 9)), R[i % 3], (1, 0.7, 0.3), (g.random() * 3, g.random() * 3, 0), sub=1)
    return R
