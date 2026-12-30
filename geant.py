"""Le geant, sa main, les objets, le quai, l'appartement, la cave, l'interieur de la bouche."""
import math, random
from mathutils import Vector
import base
from base import *
import acteurs as A, decors, place

T = 17.0
MANTEAU, PEAU, BLANC = "#3f5f9a", "#efb48f", "#f0ebe0"
rad = math.radians


def geant(pos=(0, 19.0, 0), bras=True):
    base.DETAIL[0], base.MOBILE[0] = 4, 5
    j = A.perso("geant", peau=PEAU, cheveux="#e6e0d6", haut=MANTEAU, bas="#6a4a36", yeux="#4fa8b8", coiffe="courts",
                tenue="veste", taille=T, graine=77)
    base.MOBILE[0] = 5
    j["R"].location = pos
    te = j["tete"]
    C = mat("#f0ebe0", 0.6, grain=0.25, echelle=30, var=0.12)
    g = random.Random(5)
    L = []
    for q in range(3):          # longue barbe en meches
        n = 40 - q * 6
        for k in range(n):
            u = (k + 0.5 * (q % 2)) / (n - 1) * 2 - 1
            if abs(u) > 1:
                continue
            x = u * 0.285
            y = -0.225 + max(0, abs(u) - 0.72) * 0.75 - q * 0.02
            z0 = 0.17 + max(0, abs(u) - 0.6) * 0.25 if abs(u) > 0.62 else -0.045 - q * 0.01
            l = (0.40 - 0.24 * abs(u) ** 1.5) * g.uniform(0.85, 1.1)
            w = g.uniform(-0.03, 0.03)
            L.append(([(x, y + 0.03, z0), (x * 1.05, y - 0.03, z0 - l * 0.25), (x * 0.95 + w, y - 0.045, z0 - l * 0.6), (x * 0.72 - w, y - 0.03, z0 - l * 0.85), (x * 0.6 + w, y - 0.01, z0 - l)],
                      [0.02, 0.03, 0.028, 0.017, 0], 0.7))
    bn = vide("barbe", (0, 0, 0), te)
    j["barbe"] = bn
    meches(("barbe_geant", 1), L, C, bn)
    L = []
    for s in (-1, 1):           # moustache
        for q in range(4):
            z = 0.165 - q * 0.006
            L.append(([(s * 0.008, -0.255, z), (s * 0.08, -0.275, z + 0.004 - q * 0.004), (s * 0.16, -0.262, z - 0.012 - q * 0.012), (s * 0.235, -0.235, z + 0.012 - q * 0.02)],
                      [0.017, 0.026, 0.019, 0], 0.8))
    meches(("moust_geant", 1), L, C, te)
    # interieur de la bouche : lueur chaude, langue, dents
    b = j["bouche"]
    b.location.z = 0.055
    for o in list(b.children):
        bpy.data.objects.remove(o)
    boule(0.05, mat("#6a1c1c", 0.5, emis=0.35), (0, 0.004, 0), b, (1.1, 0.16, 1))
    boule(0.036, mat("#3a0c10", 0.6), (0, -0.0008, 0.005), b, (1.15, 0.17, 0.85))
    for x, z in ((-0.022, 0.012), (-0.009, 0.02), (0.006, 0.013), (0.02, 0.018), (0.0, 0.002), (-0.016, -0.002), (0.017, 0.003)):
        boule(0.0021, mat("#ffc070", 0.4, emis=14), (x, -0.0068, z), b, (1, 0.5, 0.8), sub=2)
    boule(0.03, mat("#d8686a", 0.4, coat=0.4), (0, -0.004, -0.028), b, (1.25, 0.3, 0.6))
    em = mat("#fbf3e2", 0.25, coat=0.5)
    for k in range(6):
        x = -0.0325 + k * 0.013
        boite((0.0122, 0.01, 0.017), em, (x, -0.007, 0.0385 - (x / 0.05) ** 2 * 0.022), parent=b, r=0.0035)
    for k in range(5):
        x = -0.024 + k * 0.012
        boite((0.0112, 0.01, 0.012), em, (x, -0.007, -0.041 + (x / 0.05) ** 2 * 0.02), parent=b, r=0.0035)
    # rides, neige sur les epaules
    for s in (-1, 1):
        for q in range(3):
            tube([(s * 0.2, -0.226, 0.21 - q * 0.017), (s * 0.235, -0.215, 0.205 - q * 0.024)], 0.0025, mat("#cf8f6c", 0.6), te)
    for z in (0.415, 0.432):
        tube([(-0.09, -0.239, z), (0, -0.241, z + 0.006), (0.09, -0.239, z)], 0.0028, mat("#cf8f6c", 0.6), te)
    base.MOBILE[0] = 0
    NE = mat("#eef3fd", 0.6, grain=0.7, echelle=3)
    for s in (-1, 1):
        for _ in range(16):
            boule(g.uniform(0.02, 0.05), NE, (s * g.uniform(0.17, 0.37), g.uniform(-0.1, 0.1), 0.5 - 0.02 * g.random() + (0.02 if g.random() < 0.3 else 0)), j["torse"], (1.4, 1.2, 0.42))
        if not bras:
            j["bras_g" if s < 0 else "bras_d"].scale = (0, 0, 0)
    base.DETAIL[0] = 0
    p = Vector(pos)
    lumiere("AREA", p + Vector((-3, -15, 7)), "#ffd2a0", 3400, rot=(rad(112), 0, rad(-8)), taille=9)     # chaude, de la place
    lumiere("AREA", p + Vector((-15, -6, 27)), "#a9c4ff", 5200, rot=(rad(68), 0, rad(-65)), taille=8)     # lune de cote
    lumiere("AREA", p + Vector((12, 9, 28)), "#ffb78a", 4200, rot=(rad(-70), 0, rad(-40)), taille=6)      # contre-jour
    j["y"] = 0
    return j


def bouche(j, k):
    """0 fermee .. 1 grande ouverte."""
    j["bouche"].scale = (1.0 + k * 1.75, 1.6, 0.1 + k * 2.0) if k > 0.03 else (0, 0, 0)
    for n, o in j["traits"].items():
        if k > 0.03:
            o.scale = (0, 0, 0)
    j["bouche"].location.z = 0.075 - k * 0.022
    j["barbe"].location.z = 0.062 * (1 - k)


def point_bouche(j):
    return monde(j["bouche"], (0, -0.012, 0))


def main_geante(longueur=34):
    """Main, doigts vers -Z, paume vers -Y, bras vers +Z."""
    base.DETAIL[0], base.MOBILE[0] = 4, 1
    R = vide("main")
    P = mat(PEAU, 0.5, sss=0.18, grain=0.12, echelle=3)
    PL = mat("#d99a76", 0.6)
    H = mat(MANTEAU, 0.88, grain=0.35, echelle=9, var=0.18)
    boite((3.1, 1.25, 2.7), P, (0, 0, 2.7), parent=R, r=0.55, seg=6)
    boule(0.62, P, (-1.05, -0.42, 2.75), R, (1, 0.7, 1.5))
    for a_, b_ in (((-1.0, -0.66, 3.1), (0.9, -0.66, 2.6)), ((-1.1, -0.66, 2.5), (1.1, -0.66, 2.15))):
        tube([a_, ((a_[0] + b_[0]) / 2, -0.655, (a_[2] + b_[2]) / 2 - 0.12), b_], 0.028, PL, R)
    av = vide("avant_bras", (0, 0, 3.9), R)
    boule(1.0, P, (0, 0, 3.8), R, (1.35, 0.75, 0.8))
    boite((3.3, 2.3, 0.9), mat("#efe6d6", 0.95, grain=0.9, echelle=10), (0, 0, 0.25), parent=av, r=0.32, seg=5)
    boite((3.05, 2.1, longueur), H, (0, 0, 0.6 + longueur / 2), parent=av, r=0.8, seg=5, haut=1.25)
    for z in (5.4, 6.4):
        boule(0.26, mat("#e0ad50", 0.25, 1.0), (1.0, 1.05, z - 3.9), av, (1, 0.45, 1))
    doigts = []
    for k in range(4):
        l = (0.9, 1.0, 0.97, 0.82)[k]
        a = vide("doigt", (-1.15 + k * 0.77, 0, 1.5), R)
        boite((0.7, 0.82, 1.35 * l), P, (0, 0, -0.55 * l), parent=a, r=0.33, seg=6)
        b = vide("ph", (0, 0, -1.1 * l), a)
        boite((0.66, 0.76, 1.1 * l), P, (0, 0, -0.42 * l), parent=b, r=0.32, seg=6)
        c = vide("ph2", (0, 0, -0.85 * l), b)
        boite((0.62, 0.7, 0.95 * l), P, (0, 0, -0.32 * l), parent=c, r=0.3, seg=6)
        boite((0.42, 0.08, 0.5), mat("#fbdcc8", 0.25, coat=0.6), (0, 0.335, -0.5 * l), parent=c, r=0.038, seg=4)
        for q, n in ((a, 0.0), (b, 0.0)):
            for dz in (-0.05, 0.05):
                tube([(-0.2, 0.4, n + dz), (0, 0.425, n + dz * 1.4), (0.2, 0.4, n + dz)], 0.016, PL, q)
        doigts.append((a, b, c))
    p1 = vide("pouce", (-1.45, -0.25, 3.0), R)
    boite((0.85, 0.9, 1.5), P, (0, 0, -0.6), parent=p1, r=0.4, seg=6)
    p2 = vide("pouce2", (0, 0, -1.2), p1)
    boite((0.76, 0.82, 1.25), P, (0, 0, -0.42), parent=p2, r=0.36, seg=6)
    boite((0.48, 0.08, 0.55), mat("#fbdcc8", 0.25, coat=0.6), (0, 0.39, -0.62), parent=p2, r=0.038, seg=4)
    base.DETAIL[0] = base.MOBILE[0] = 0
    return {"R": R, "bras": av, "doigts": doigts, "pouce": (p1, p2)}


def main_objs(m):
    return [m["R"], m["bras"], *m["pouce"]] + [x for d in m["doigts"] for x in d]


def plier(m, k):
    """0 ouverte, 1 fermee sur un objet."""
    for i, (a, b, c) in enumerate(m["doigts"]):
        a.rotation_euler = (-k * (0.75 + i * 0.03) + 0.08, (i - 1.5) * 0.07 * (1 - k), 0)
        b.rotation_euler.x = -k * 1.0 - 0.06
        c.rotation_euler.x = -k * 0.75 - 0.06
    p1, p2 = m["pouce"]
    p1.rotation_euler = (-k * 1.05 - 0.15, 0.75 - k * 0.95, 0)
    p2.rotation_euler = (-k * 0.5, -k * 0.35, 0)


# ------------------------------------------------------------------ objets

def nounours(parent, loc, k=1.0, coul="#b07a4a"):
    R = vide("nounours", loc, parent)
    R.scale = (k,) * 3
    m = mat(coul, 0.95, grain=1.0, echelle=45)
    clair, noir = mat("#f0d8b4", 0.95, grain=0.8, echelle=45), mat("#120c0a", 0.1)
    boule(0.17, m, (0, 0, 0.0), R, (1, 0.85, 1.15))
    boule(0.11, clair, (0, -0.07, 0.0), R, (1, 0.8, 1.15))
    boule(0.14, m, (0, -0.02, 0.27), R)
    boule(0.065, clair, (0, -0.13, 0.24), R, (1, 0.7, 0.8))
    boule(0.02, noir, (0, -0.175, 0.26), R, sub=2)
    for s in (-1, 1):
        boule(0.06, m, (s * 0.11, 0, 0.39), R, (1, 0.6, 1))
        boule(0.022, noir, (s * 0.055, -0.137, 0.31), R, sub=2)
        boule(0.075, m, (s * 0.18, -0.03, 0.04), R, (0.85, 0.85, 1.35), (0, s * -0.6, 0))
        boule(0.085, m, (s * 0.11, -0.11, -0.16), R, (1, 1.35, 0.85))
        boule(0.045, clair, (s * 0.11, -0.215, -0.16), R, (1, 0.4, 1), sub=2)
    boite((0.2, 0.06, 0.04), mat("#d8323e", 0.6), (0, -0.13, 0.15), parent=R, r=0.018)
    return R


def cadeau(parent, loc, t=0.3, coul="#c8303a"):
    R = vide("cadeau", loc, parent)
    ru = mat("#f6dc8a", 0.3, 0.6)
    boite((t, t, t * 0.8), mat(coul, 0.4, coat=0.3), (0, 0, 0), parent=R, r=t * 0.06)
    boite((t * 1.05, t * 0.17, t * 0.85), ru, (0, 0, 0), parent=R, r=t * 0.03)
    boite((t * 0.17, t * 1.05, t * 0.85), ru, (0, 0, 0), parent=R, r=t * 0.03)
    for s in (-1, 1):
        boule(t * 0.16, ru, (s * t * 0.16, 0, t * 0.48), R, (1.3, 0.6, 0.7), (0, -s * 0.5, 0), sub=2)
    return R


def lingot(parent, loc=(0, 0, 0), k=1.0):
    return boite((0.62 * k, 0.28 * k, 0.2 * k), mat("#ffc23c", 0.2, 1.0, emis=0.06), loc, parent=parent, r=0.045 * k, haut=0.8, seg=4)


def guitare(parent, loc, k=1.0):
    R = vide("guitare", loc, parent)
    R.scale = (k,) * 3
    b = mat("#c8782e", 0.25, grain=0.15, echelle=20, var=0.25, coat=0.6)
    boule(0.24, b, (0, 0, 0), R, (1, 0.3, 1)); boule(0.18, b, (0, 0, 0.27), R, (1, 0.36, 1))
    cyl(0.07, 0.02, mat("#1a0f0a", 0.6), (0, -0.075, 0.13), (math.pi / 2, 0, 0), R)
    boite((0.06, 0.05, 0.7), mat("#4a2c18", 0.5), (0, -0.03, 0.72), parent=R, r=0.015)
    boite((0.1, 0.05, 0.16), mat("#2e1a0e", 0.5), (0, -0.02, 1.1), parent=R, r=0.015)
    for q in range(4):
        tube([(-0.018 + q * 0.012, -0.085, -0.1), (-0.018 + q * 0.012, -0.065, 1.05)], 0.0022, mat("#e8e0d0", 0.3, 1.0), R)
    return R


def chien(loc, angle=0.0, coul="#d29a5c", dort=True, parent=None):
    base.MOBILE[0] = 1
    R = vide("chien", loc, parent)
    R.rotation_euler.z = angle
    m = mat(coul, 0.95, grain=0.9, echelle=35, var=0.2)
    f = mat(A._fonce(coul, 0.6), 0.95, grain=0.9, echelle=35)
    cl = mat("#f3e3c8", 0.95, grain=0.9, echelle=35)
    h = 0.0 if dort else 0.2
    boite((0.62, 0.34, 0.28), m, (0, 0, 0.15 + h), parent=R, r=0.13, seg=6)
    t = vide("tete_chien", (-0.36, -0.02, 0.2 + h * 1.9), R)
    boite((0.3, 0.32, 0.27), m, (0, 0, 0), parent=t, r=0.11, seg=6)
    boite((0.16, 0.19, 0.13), cl, (-0.17, 0, -0.05), parent=t, r=0.055, seg=5)
    boule(0.036, mat("#150d0a", 0.15, coat=1), (-0.255, 0, -0.015), t)
    for s in (-1, 1):
        boite((0.11, 0.055, 0.21), f, (0.03, s * 0.175, 0.01), (s * 0.3, 0, 0), t, r=0.027)
        if dort:
            tube([(-0.148, s * 0.085 - 0.03, 0.045), (-0.155, s * 0.085, 0.028), (-0.148, s * 0.085 + 0.03, 0.045)], 0.008, f, t)
            boite((0.22, 0.1, 0.1), cl, (-0.28, s * 0.13, 0.05), parent=R, r=0.045)
        else:
            boule(0.032, mat("#150d0a", 0.1, coat=1), (-0.145, s * 0.08, 0.05), t)
            for x in (-0.21, 0.21):
                boite((0.1, 0.1, 0.26), m, (x, s * 0.11, 0.13), parent=R, r=0.045)
                boite((0.12, 0.11, 0.07), cl, (x - 0.01, s * 0.11, 0.035), parent=R, r=0.03)
    tube([(-0.205, a, z - 0.2 + 0.2) for a, z in ((-0.0, 0.0),)] + [(-0.2, 0.0, 0.01)], 0.001, f, R)
    q = vide("queue", (0.3, 0, 0.2 + h), R)
    tube([(0, 0, 0), (0.12, -0.05, -0.05 if dort else 0.12), (0.16, -0.16, -0.11 if dort else 0.24)], 0.042, m, q)
    tube([(math.cos(a / 14 * math.tau) * 0.145 - 0.22, math.sin(a / 14 * math.tau) * 0.15 - 0.01, 0.17 + h * 1.5 + math.cos(a / 14 * math.tau) * 0.05) for a in range(15)], 0.02, mat("#d8323e", 0.5), R)
    base.MOBILE[0] = 0
    return R, t, q


def valise(loc, parent=None, k=1.0):
    R = vide("valise", loc, parent)
    R.scale = (k,) * 3
    cuir = mat("#a55a30", 0.4, grain=0.3, echelle=20, var=0.3)
    fer = mat("#d8a850", 0.3, 1.0)
    boite((0.5, 0.2, 0.36), cuir, (0, 0, 0.19), parent=R, r=0.05, seg=4)
    for x in (-0.14, 0.14):
        boite((0.05, 0.215, 0.375), mat("#4a2818", 0.5), (x, 0, 0.19), parent=R, r=0.012)
        boite((0.055, 0.02, 0.045), fer, (x, -0.115, 0.28), parent=R, r=0.006)
    for x, z, c in ((0.0, 0.14, "#3f8f9f"), (-0.02, 0.27, "#e8c04a")):
        boule(0.05, mat(c, 0.6), (x, -0.1, z), R, (1, 0.12, 0.8), sub=3)
    tube([(-0.09, 0, 0.37), (-0.07, 0, 0.44), (0.07, 0, 0.44), (0.09, 0, 0.37)], 0.018, fer, R)
    return R


def voiture(loc, angle=0.0, coul="#c22a30"):
    """Belle auto ancienne ; avant vers -Y."""
    base.DETAIL[0] = 1
    R = vide("voiture", loc)
    R.rotation_euler.z = angle
    c, ch, n = mat(coul, 0.2, coat=1.0, metal=0.2), mat("#e8e8ea", 0.12, 1.0), mat("#15151a", 0.6)
    cr = mat("#f3e6c8", 0.3, coat=0.8)
    boite((1.35, 3.5, 0.42), c, (0, 0, 0.55), parent=R, r=0.16, seg=6)
    boite((0.95, 1.35, 0.42), c, (0, -1.0, 0.85), parent=R, r=0.18, seg=6, haut=0.86)
    boite((1.3, 1.65, 0.66), cr, (0, 0.55, 1.15), parent=R, r=0.2, seg=6, haut=0.84)
    v = mat("#5f86a8", 0.05, 0.4, coat=1.0)
    boite((1.0, 0.05, 0.4), v, (0, -0.24, 1.22), (0.16, 0, 0), R, r=0.02)
    for s in (-1, 1):
        for y in (0.2, 0.95):
            boite((0.05, 0.6, 0.36), v, (s * 0.615, y, 1.22), (0, -s * 0.16, 0), R, r=0.02)
        for y in (-1.12, 1.12):
            boite((0.36, 1.0, 0.3), c, (s * 0.72, y, 0.68), parent=R, r=0.14, seg=6)
            cyl(0.36, 0.2, n, (s * 0.72, y, 0.36), (0, math.pi / 2, 0), R, seg=36)
            cyl(0.23, 0.215, cr, (s * 0.72, y, 0.36), (0, math.pi / 2, 0), R, seg=36)
            cyl(0.1, 0.235, ch, (s * 0.72, y, 0.36), (0, math.pi / 2, 0), R, seg=24)
        boite((0.28, 1.2, 0.06), n, (s * 0.76, 0, 0.42), parent=R, r=0.02)
        cyl(0.17, 0.2, ch, (s * 0.52, -1.75, 0.9), (math.pi / 2, 0, 0), R, seg=28)
        boule(0.145, mat("#fff0c0", 0.2, emis=9), (s * 0.52, -1.84, 0.9), R, (1, 0.45, 1))
    boite((0.6, 0.08, 0.5), ch, (0, -1.72, 0.8), parent=R, r=0.03)
    for k in range(7):
        boite((0.03, 0.1, 0.42), n, (-0.24 + k * 0.08, -1.735, 0.8), parent=R, r=0.006)
    boite((1.6, 0.14, 0.14), ch, (0, -1.92, 0.45), parent=R, r=0.05)
    boite((1.6, 0.14, 0.14), ch, (0, 1.88, 0.45), parent=R, r=0.05)
    boule(0.05, ch, (0, -1.6, 1.12), R, (0.6, 1, 1.4))
    base.DETAIL[0] = 0
    return R


def bague(parent=None, r=0.05):
    R = vide("bague", (0, 0, 0), parent)
    tube([(math.cos(a / 28 * math.tau) * r, 0, math.sin(a / 28 * math.tau) * r) for a in range(29)], r * 0.17, mat("#ffc83c", 0.12, 1.0, emis=0.25), R)
    boule(r * 0.38, mat("#8fe0ff", 0.05, coat=1, emis=1.6), (0, 0, r * 1.25), R, sub=2)
    return R


def offrandes(n=16, graine=8):
    g = random.Random(graine)
    res = []
    for i in range(n):
        c = g.choice(("#e23a44", "#3a86d8", "#f0b030", "#48a868", "#a05ac0"))
        k = i % 4
        if k in (0, 2):
            R = cadeau(None, (0, 0, -9), 0.55, c)
        elif k == 1:
            R = nounours(None, (0, 0, -9), 1.6, g.choice(("#c08a52", "#e0b88a", "#d89aac")))
        else:
            R = guitare(None, (0, 0, -9), 1.0)
        res.append((R, Vector((g.uniform(-5, 5), g.uniform(-4, 8), 1.7)), g.uniform(-1.1, 1.1), g.uniform(-0.6, 0.5), i / n * 3.0 + g.uniform(-0.1, 0.1), g.uniform(4, 9)))
    return res


def lancer(objets, t, but, t0=0.0, cycle=3.0):
    """Arcs de la foule jusque DANS la bouche (l'objet rapetisse en y entrant)."""
    for i, (R, a, dx, dz, dec, h) in enumerate(objets):
        w = t - t0 - dec
        u = (w % cycle) / 1.5
        if w < 0 or u > 1:
            R.scale = (0, 0, 0)
            continue
        b = Vector(but) + Vector((dx, -0.2, dz))
        p = a.lerp(b, u)
        p.z += math.sin(u * math.pi) * h * 0.45
        R.location = p
        k = min(1, u * 8) * (1 - max(0, u - 0.9) / 0.1)
        s0 = {0: 1.0, 1: 1.6, 2: 1.0, 3: 1.0}[i % 4]
        R.scale = (k * s0,) * 3
        R.rotation_euler = (t * 2.4 + i, t * 1.6 + i * 2, t + i)


# ------------------------------------------------------------------ lieux

def gare():
    g = random.Random(12)
    place.nuit()
    pm, pb, pc = place.mat, place.boite, place.boule
    boite((90, 130, 0.4), mat("#e6ecf8", 0.6, grain=0.7, echelle=3, sss=0.2), (0, 0, -1.0), r=0)
    pierre = [mat(c, 0.5, grain=0.5, echelle=10, var=0.3) for c in ("#8d8a98", "#7c7c8c", "#9a93a0")]
    y = -14.0
    while y < 22:
        for i in range(10):
            boite((0.56, 0.56, 0.5), g.choice(pierre), (-3.3 + i * 0.6, y + (i % 2) * 0.3, -0.25 + g.uniform(-0.006, 0.006)), r=0.025, seg=2)
        boite((0.3, 0.58, 0.07), mat("#f2c23a", 0.6), (2.45, y, 0.02), r=0.015)
        y += 0.6
    for _ in range(300):
        x, y = g.uniform(-3.5, 2.2), g.uniform(-14, 20)
        if -1.8 < x < 1.9 and g.random() < 0.93:
            continue
        boule(g.uniform(0.07, 0.2), mat("#eef3fd", 0.55, grain=0.8, echelle=9), (x, y, 0.0), echelle=(1.3, 1.2, 0.25), sub=3)
    tr = vide("train_gare", (5.4, 0, -0.9))
    y = -30.0
    for i in range(5):
        decors.wagon_dore(y, 13.0, tr, genre=1 if i % 2 else 2, graine=i)
        y += 13.6
    for s in (-1, 1):
        boite((0.12, 90, 0.16), mat("#5a5d68", 0.35, 0.9), (5.4 + s * 1.25, 0, -0.88), r=0.02)
    fer = mat("#2c5a4e", 0.4, 0.5, var=0.25, echelle=4)
    neige = mat("#eef3fd", 0.55, grain=0.8, echelle=7)
    for y in range(-12, 21, 5):
        cyl(0.12, 3.6, fer, (-2.8, y, 1.8), seg=18)
        cyl(0.2, 0.3, fer, (-2.8, y, 0.15), seg=18)
        tube([(-2.8, y, 2.9), (-2.2, y, 3.5), (-1.2, y, 3.62)], 0.05, fer)
        tube([(-2.8 + math.cos(a * 0.4) * (0.35 - a * 0.02), y, 3.1 + math.sin(a * 0.4) * (0.35 - a * 0.02)) for a in range(14)], 0.025, fer)
        boite((0.34, 0.34, 0.4), mat("#ffd890", 0.3, emis=8), (-1.0, y, 3.3), r=0.07, haut=1.25)
        boite((0.5, 0.5, 0.1), fer, (-1.0, y, 3.55), r=0.035)
        lumiere("POINT", (-1.0, y, 3.0), "#ffc070", 260, taille=0.25)
    boite((2.6, 34, 0.16), fer, (-2.6, 3, 3.75), (0, -0.12, 0), r=0.04)
    boite((2.4, 34, 0.18), neige, (-2.6, 3, 3.92), (0, -0.12, 0), r=0.085)
    for k in range(120):
        cyl(0.03, g.uniform(0.08, 0.28), mat("#dcebff", 0.08, coat=1.0, emis=0.2), (-1.33, -13 + k * 0.28, 3.72), (math.pi, 0, 0), seg=8, r2=0.002)
    bois = mat("#9a6236", 0.5, grain=0.4, echelle=12, var=0.3)
    for y in (-6, 7):
        for i in range(3):
            boite((0.14, 1.7, 0.06), bois, (-2.35 + i * 0.16, y, 0.48), r=0.02)
            boite((0.05, 1.7, 0.11), bois, (-2.45, y, 0.62 + i * 0.14), r=0.02)
        for s in (-0.7, 0.7):
            boite((0.5, 0.08, 0.46), fer, (-2.2, y + s, 0.23), r=0.02)
    cyl(0.5, 0.18, mat("#2a241c", 0.4, 0.8), (-1.9, 4.5, 2.9), (math.pi / 2, 0, 0), seg=48)
    cyl(0.43, 0.2, mat("#fff0cc", 0.5, emis=1.6), (-1.9, 4.5, 2.9), (math.pi / 2, 0, 0), seg=48)
    for a, l, e in ((0.02, 0.36, 0.03), (0.06, 0.26, 0.045)):
        o = boite((e, 0.03, l), mat("#15100a", 0.4), (-1.9 + math.sin(a) * l / 2, 4.39, 2.9 + l / 2), (0, a, 0), r=0.008)
    for k in range(12):
        a = k / 12 * math.tau
        boite((0.025, 0.02, 0.06), mat("#15100a", 0.4), (-1.9 + math.sin(a) * 0.37, 4.39, 2.9 + math.cos(a) * 0.37), (0, a, 0), r=0.004)
    for k, y in enumerate((-7, -1, 5, 11, 17)):
        place.maison((-9, y, -0.8), math.pi / 2, 5.9, 2 + k % 2, ("#c4745c", "#7d95bd", "#dfae6e", "#98ab7c", "#c27a8c")[k], g)
    for k, (x, y, c) in enumerate(((-1.7, 1.6, 0), (-1.75, 2.15, 1), (-1.3, 9.0, 2))):
        v = valise((x, y, 0)); v.rotation_euler.z = 0.4 * k
    lumiere("AREA", (-2.2, -5, 3.2), "#ffe0bc", 260, rot=(rad(62), 0, rad(-28)), taille=2.5)


def appartement():
    """Petit salon chaud ; grande fenetre au fond (y = 2,4)."""
    g = random.Random(9)
    decors.ciel(haut="#1d3270", bas="#8a86c4", nuage="#b08fb8", force=1.0)
    par = [mat(c, 0.35, grain=0.25, echelle=9, var=0.3, coat=0.3) for c in ("#b0763f", "#a56c38", "#bd8448")]
    for i in range(24):
        for k in range(4):
            boite((0.24, 1.6, 0.06), par[(i + k * 2) % 3], (-2.8 + i * 0.245, -4.2 + k * 1.62 + (i % 2) * 0.8, -0.03), r=0.008, seg=2)
    mur, bl = mat("#5f9088", 0.9, grain=0.15, echelle=30), mat("#f3ead8", 0.6)
    boite((1.3, 0.2, 3.0), mur, (-2.35, 2.5, 1.5), r=0); boite((1.3, 0.2, 3.0), mur, (2.35, 2.5, 1.5), r=0)
    boite((3.6, 0.2, 0.6), mur, (0, 2.5, 0.3), r=0); boite((3.6, 0.2, 0.42), mur, (0, 2.5, 2.8), r=0)
    for s in (-1, 1):
        boite((0.2, 8, 3.0), mur, (s * 3.05, -1.4, 1.5), r=0)
        boite((0.06, 8, 0.16), bl, (s * 2.93, -1.4, 0.08), r=0.02)
    boite((6, 0.06, 0.16), bl, (0, 2.38, 0.08), r=0.02); boite((6.2, 8, 0.1), mat("#f7f0e2", 0.9), (0, -1.4, 3.05), r=0)
    # fenetre
    for x in (-1.72, 0, 1.72):
        boite((0.09, 0.14, 2.06), bl, (x, 2.44, 1.6), r=0.02)
    for z in (0.6, 1.85, 2.6):
        boite((3.5, 0.14, 0.08), bl, (0, 2.44, z), r=0.02)
    boite((3.7, 0.34, 0.07), bl, (0, 2.32, 0.57), r=0.025)
    boite((3.4, 0.2, 0.1), mat("#eef3fd", 0.6, grain=0.8, echelle=20), (0, 2.62, 0.64), r=0.045)
    rid = mat("#d9683f", 0.85, grain=0.3, echelle=30)
    for s in (-1, 1):
        for k in range(6):
            cyl(0.06, 2.3, rid, (s * (1.66 + k * 0.085), 2.28 - (k % 2) * 0.04, 1.62), seg=14)
    tube([(-2.4, 2.26, 2.8), (2.4, 2.26, 2.8)], 0.025, mat("#d8a850", 0.3, 1.0))
    for k in range(22):
        boule(0.035, mat(("#ffd37a", "#ff8a6a", "#9fd8ff", "#b8f09a")[k % 4], 0.4, emis=9), (-1.7 + k * 0.162, 2.3, 2.62 - 0.1 * abs(math.sin(k * 0.58))), sub=2)
    # canape, tapis, table, bibliotheque
    cv = mat("#c2553f", 0.9, grain=0.35, echelle=40, var=0.15)
    R = vide("canape", (-2.35, 0.2, 0)); R.rotation_euler.z = math.pi / 2
    boite((1.9, 0.85, 0.42), cv, (0, 0, 0.25), parent=R, r=0.12, seg=5); boite((1.9, 0.26, 0.85), cv, (0, 0.36, 0.52), parent=R, r=0.12, seg=5)
    for s in (-1, 1):
        boite((0.26, 0.85, 0.62), cv, (s * 0.93, 0, 0.36), parent=R, r=0.11, seg=5)
        boite((0.42, 0.18, 0.4), mat(("#f0c860", "#5a86a8")[s > 0], 0.9, grain=0.5, echelle=40), (s * 0.5, 0.12, 0.65), (-0.25, s * 0.15, 0), R, r=0.08, seg=5)
    cyl(1.55, 0.03, mat("#e9d8b8", 0.95, grain=0.9, echelle=30), (0, -0.4, 0.012), seg=64); cyl(1.25, 0.035, mat("#b8483a", 0.95, grain=0.9, echelle=30), (0, -0.4, 0.014), seg=64)
    cyl(0.95, 0.04, mat("#e9d8b8", 0.95, grain=0.9, echelle=30), (0, -0.4, 0.016), seg=64)
    bo = mat("#8a5228", 0.45, grain=0.4, echelle=12, var=0.35)
    for z in (0.1, 0.6, 1.1, 1.6, 2.1):
        boite((0.36, 1.7, 0.045), bo, (2.75, 0.9, z), r=0.01)
        if z < 2:
            y = 0.14
            while y < 1.6:
                w = g.uniform(0.04, 0.08)
                if g.random() < 0.12:
                    boule(0.1, mat(g.choice(("#e8c04a", "#5a9a86")), 0.4), (2.72, y + 0.1, z + 0.12)); y += 0.24; continue
                h = g.uniform(0.26, 0.4)
                boite((0.22, w, h), mat(g.choice(("#c8443a", "#3a6fa8", "#e0a83a", "#5a8a5a", "#8a5a9a", "#efe4cc")), 0.7), (2.7, y, z + 0.02 + h / 2), r=0.008)
                y += w + 0.004
    for y in (0.05, 1.75):
        boite((0.36, 0.05, 2.1), bo, (2.75, y, 1.05), r=0.01)
    for k, (x, z, c) in enumerate(((-2.4, 1.9, "#f0c060"), (-2.45, 1.35, "#7fb0c8"), (2.42, 2.45, "#e88a6a"))):
        boite((0.42, 0.05, 0.5), mat("#f3ead8", 0.5), (x, 2.36, z), r=0.015); boite((0.34, 0.055, 0.42), mat(c, 0.7), (x, 2.355, z), r=0.01)
    tube([(0.35, 0.3, 3.0), (0.35, 0.3, 2.62)], 0.012, mat("#3a2a20", 0.6))
    cyl(0.34, 0.26, mat("#f0b84a", 0.5), (0.35, 0.3, 2.5), r2=0.12, seg=40); boule(0.1, mat("#ffe6b8", 0.4, emis=10), (0.35, 0.3, 2.4))
    lumiere("POINT", (0.35, 0.3, 2.25), "#ffd09a", 45, taille=0.15)
    cyl(0.17, 0.3, mat("#e8e0d0", 0.5), (1.55, 2.1, 0.16), r2=0.21)
    for k in range(16):
        a = k * 2.4
        l = g.uniform(0.35, 0.75)
        tube([(1.55, 2.1, 0.3), (1.55 + math.cos(a) * 0.1, 2.1 + math.sin(a) * 0.08, 0.3 + l * 0.7), (1.55 + math.cos(a) * 0.28, 2.1 + math.sin(a) * 0.14, 0.3 + l)], 0.012, mat("#4f8a4a", 0.6))
        boule(0.1, mat("#5fa858", 0.5), (1.55 + math.cos(a) * 0.29, 2.1 + math.sin(a) * 0.14, 0.31 + l), None, (1, 0.7, 0.25), (0.4, 0.3, a), sub=2)
    cyl(0.02, 1.5, mat("#d8a850", 0.3, 1.0), (-2.6, 1.75, 0.75)); cyl(0.16, 0.03, mat("#d8a850", 0.3, 1.0), (-2.6, 1.75, 0.02))
    cyl(0.24, 0.3, mat("#ffe2ac", 0.6, emis=3), (-2.6, 1.75, 1.6), r2=0.15)
    lumiere("POINT", (-2.45, 1.5, 1.6), "#ffc27a", 70, taille=0.2)
    lumiere("AREA", (-0.8, -3.6, 2.7), "#ffe2bc", 150, rot=(rad(58), 0, rad(-12)), taille=2.2)
    lumiere("AREA", (2.0, -1.0, 2.8), "#ffcf9a", 60, rot=(rad(10), rad(20), 0), taille=1.2)
    lumiere("AREA", (0, 3.2, 2.4), "#a9c4ff", 160, rot=(rad(-65), 0, 0), taille=2.6)
    for k in range(7):
        place.maison((-14 + k * 4.8, 17, -7), 0, 4.7, 2 + k % 2, ("#c4745c", "#7d95bd", "#dfae6e", "#98ab7c")[k % 4], g)


def oeil_geant(loc, ech=2.3):
    """L'oeil du geant colle a la vitre. Renvoie (racine, pupille, paupiere)."""
    base.DETAIL[0] = 3
    R = vide("oeil_geant", loc)
    P = mat(PEAU, 0.55, sss=0.15, grain=0.25, echelle=4)
    boite((6 * ech, 1.0, 5 * ech), P, (0, 0.95 * ech, 0), parent=R, r=0.45, seg=6)
    boule(1.0 * ech, mat("#fbf8f4", 0.15, coat=0.8), (0, 0.75 * ech, 0), R, (1.12, 0.62, 0.95))
    pu = vide("iris", (0, 0.75 * ech, 0), R)
    boule(0.55 * ech, mat("#1f5a68", 0.1, coat=1), (0, -0.42 * ech, 0), pu, (1, 0.45, 1))
    boule(0.5 * ech, mat("#4fb4c6", 0.1, coat=1, grain=0.8, echelle=14, var=0.45), (0, -0.46 * ech, 0), pu, (1, 0.45, 1))
    boule(0.25 * ech, mat("#07080a", 0.05, coat=1), (0, -0.62 * ech, 0), pu, (1, 0.35, 1))
    boule(0.11 * ech, mat("#ffffff", 0.1, emis=4), (-0.2 * ech, -0.7 * ech, 0.2 * ech), pu, (1, 0.4, 1))
    pa = vide("paup", (0, 0.75 * ech, 0), R)

    def coque(bm):
        bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.12 * ech)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.01], context="VERTS")
    o = base._objet(base._mesh(("coque_g", ech), coque), P, (0, 0, 0), (0, 0, 0), pa)
    o.scale = (1.1, 0.68, 0.95)
    C = mat("#f0ebe0", 0.6, grain=0.25, echelle=6)
    g = random.Random(2)
    meches(("sourcil_g", 1), [([(-1.3 * ech + k * 0.13 * ech, 0.3 * ech, 1.25 * ech + 0.25 * math.sin(k * 0.15) * ech), (-1.2 * ech + k * 0.13 * ech, 0.12 * ech, 1.35 * ech + 0.25 * math.sin(k * 0.15) * ech),
                                (-0.95 * ech + k * 0.13 * ech, 0.2 * ech, (1.42 + 0.25 * math.sin(k * 0.15) + g.uniform(-0.08, 0.1)) * ech)], [0.09 * ech, 0.1 * ech, 0], 0.6) for k in range(18)], C, R)
    base.DETAIL[0] = 0
    return R, pu, pa


def cave():
    """Cave voutee a tonneaux ; le plafond de planches (y 0..) s'arrache. Renvoie les planches."""
    g = random.Random(6)
    decors.ciel(haut="#1d3270", bas="#8a86c4", nuage="#b08fb8", force=1.1)
    pi = [mat(c, 0.85, grain=0.6, echelle=8, var=0.3) for c in ("#a08870", "#8d7864", "#b39a80")]
    for i in range(12):
        for k in range(12):
            boite((0.58, 0.58, 0.1), g.choice(pi), (-3.2 + i * 0.6, -3.6 + k * 0.6, -0.05 + g.uniform(-0.01, 0.01)), r=0.03, seg=2)
    for z in range(9):
        for i in range(10):
            boite((0.68, 0.3, 0.33), g.choice(pi), (-3.2 + i * 0.7 + (z % 2) * 0.35, 3.1 + g.uniform(-0.03, 0.03), 0.17 + z * 0.35), r=0.05, seg=2)
            for s in (-1, 1):
                boite((0.3, 0.68, 0.33), g.choice(pi), (s * (3.2 + g.uniform(-0.03, 0.03)), -3.4 + i * 0.7 + (z % 2) * 0.35, 0.17 + z * 0.35), r=0.05, seg=2)
    so = mat("#5a4a3e", 0.9)
    boite((8, 9, 0.2), so, (0, 0, -0.16), r=0); boite((8, 0.2, 3.2), so, (0, 3.24, 1.6), r=0)
    for s in (-1, 1):
        boite((0.2, 8, 3.2), so, (s * 3.34, 0, 1.6), r=0)
    bois, cer = mat("#a8703c", 0.5, grain=0.4, echelle=10, var=0.35), mat("#4a4a54", 0.4, 0.9)
    for x, y, k in ((-2.35, 2.2, 1), (-1.25, 2.4, 1), (2.4, 2.2, 1), (2.45, 1.0, 0.85), (-2.45, 0.9, 0.85)):
        R = vide("tonneau", (x, y, 0)); R.scale = (k,) * 3
        cyl(0.4, 0.5, bois, (0, 0, 0.25), parent=R, seg=28, r2=0.5); cyl(0.5, 0.5, bois, (0, 0, 0.75), parent=R, seg=28, r2=0.4)
        for z, r in ((0.12, 0.435), (0.38, 0.485), (0.62, 0.485), (0.88, 0.435)):
            cyl(r, 0.06, cer, (0, 0, z), parent=R, seg=28)
        for q in range(14):
            a = q / 14 * math.tau
            boite((0.012, 0.012, 0.9), mat("#5a3a1e", 0.8), (math.cos(a) * 0.455, math.sin(a) * 0.455, 0.5), parent=R, r=0.004)
    for z in (1.3, 1.9):
        boite((2.6, 0.35, 0.06), bois, (0.9, 2.82, z), r=0.015)
        for k in range(12):
            x = -0.25 + k * 0.21
            if k % 3 == 2:
                cyl(0.075, 0.2, mat(g.choice(("#e0a040", "#c84a3a", "#8ab05a")), 0.15, coat=0.8), (x, 2.8, z + 0.13), seg=18); cyl(0.08, 0.04, mat("#d8323e", 0.7), (x, 2.8, z + 0.25), seg=18)
            else:
                cyl(0.055, 0.24, mat("#3f7a4a", 0.08, coat=1), (x, 2.8, z + 0.15), seg=16); cyl(0.02, 0.12, mat("#3f7a4a", 0.08, coat=1), (x, 2.8, z + 0.32), seg=12)
    for x, y in ((1.7, -0.2), (-1.8, -1.0)):
        boite((0.7, 0.7, 0.55), bois, (x, y, 0.28), (0, 0, 0.3 * x), r=0.03)
    boite((0.16, 0.16, 0.24), mat("#ffd890", 0.3, emis=14), (1.7, -0.2, 0.68), r=0.04)
    lumiere("POINT", (1.55, -0.45, 0.95), "#ffbe70", 75, taille=0.12)
    lumiere("AREA", (-0.5, -4.2, 2.5), "#ffdcb0", 90, rot=(rad(62), 0, rad(-6)), taille=2)
    pl = []
    for i in range(13):
        o = boite((0.52, 7.0, 0.09), bois, (-3.15 + i * 0.525, 0, 3.2), r=0.02)
        pl.append(o)
    for y in (-1.8, 1.9):
        boite((6.6, 0.22, 0.26), mat("#7a4a26", 0.6, grain=0.5, echelle=9, var=0.3), (0, y, 3.0), r=0.03) if y > 0 else None
    return pl


def interieur_bouche():
    """Caverne chaude et bien rangee : tapis, etageres, coussins, lanternes."""
    g = random.Random(44)
    decors.ciel(haut="#5a2a30", bas="#8a4a48", nuage="#6a3438", force=0.5)
    chair = [mat(c, 0.42, sss=0.3, grain=0.3, echelle=2.2, var=0.18) for c in ("#a8505e", "#b86470", "#964454")]
    langue = mat("#c27480", 0.4, sss=0.3, grain=0.6, echelle=9, var=0.15, coat=0.15)
    for i in range(30):
        y = -2 + i * 0.75
        r = 5.0 - max(0, i - 18) * 0.22
        tube([(math.sin(rad(a)) * r * 1.05, y + math.sin(a * 0.07 + i) * 0.12, 0.3 + math.cos(rad(a)) * r * 0.82) for a in range(-104, 105, 8)], 0.55 + 0.12 * math.sin(i * 2.1), chair[i % 3])
    boule(3.0, chair[0], (0, 18.5, 1.2), echelle=(1.9, 1, 1.3), sub=4)
    nx, ny = 70, 110
    vs = [(-5.2 + i / nx * 10.4, -5 + j / ny * 27, -0.1 + (abs(-5.2 + i / nx * 10.4) / 5.2) ** 3 * 1.2 + 0.03 * math.sin((-5 + j / ny * 27) * 1.7) * math.cos((-5.2 + i / nx * 10.4) * 1.3)) for j in range(ny + 1) for i in range(nx + 1)]
    fs = [(a, a + 1, a + nx + 2, a + nx + 1) for j in range(ny) for i in range(nx) for a in [j * (nx + 1) + i]]
    me = bpy.data.meshes.new("langue"); me.from_pydata(vs, [], fs); me.shade_smooth(); me.materials.append(langue); lier(bpy.data.objects.new("langue", me))
    email = mat("#fdf6e6", 0.22, coat=0.7, sss=0.15)
    base.DETAIL[0] = 3
    for k in range(13):
        a = rad(-78 + k * 13)
        boite((0.92, 0.6, 1.05), email, (math.sin(a) * 4.5, -2.3, 0.3 + math.cos(a) * 3.55), (0, a, 0), r=0.28, haut=1.2)
    for x in (-4.3, -3.4, 3.4, 4.3):
        boite((0.8, 0.6, 0.9), email, (x, -1.9, 0.75), r=0.27, haut=0.78)
    base.DETAIL[0] = 0
    # long tapis
    boite((2.3, 15.5, 0.05), mat("#27566e", 0.95, grain=0.8, echelle=22, var=0.12), (0, 5.4, 0.045), r=0.02)
    for s in (-1, 1):
        boite((0.12, 15.5, 0.055), mat("#f0c860", 0.9, grain=0.8, echelle=22), (s * 0.98, 5.4, 0.046), r=0.02)
    for k in range(17):
        boite((0.42, 0.42, 0.056), mat("#f0c860" if k % 2 else "#e07a4a", 0.9, grain=0.8, echelle=22), (0, -2.0 + k * 0.92, 0.046), (0, 0, math.pi / 4), r=0.02)
    bois = mat("#a86c3a", 0.45, grain=0.4, echelle=10, var=0.3)
    vif = ("#e23a44", "#3a86d8", "#f0b030", "#48a868", "#a05ac0", "#f0e8d8")
    ours = ("#c08a52", "#e6c096", "#9a6a42", "#e0a4b4", "#9ac0dc")
    for s in (-1, 1):
        for iy, y in enumerate((1.2, 4.2, 7.2, 10.2, 13.2)):
            genre = (iy + (s > 0)) % 3
            for iz, z in enumerate((0.5, 1.2, 1.9, 2.6)):
                boite((0.7, 2.7, 0.07), bois, (s * 3.45, y, z), r=0.02)
                for k in range(7):
                    yy = y - 1.17 + k * 0.39
                    q = (genre + iz) % 4
                    if q == 0:
                        n = nounours(None, (s * 3.42, yy, z + 0.25), 0.85, ours[(k + iz) % 5]); n.rotation_euler.z = -s * math.pi / 2
                    elif q == 1:      # alliances dans leurs ecrins
                        boite((0.24, 0.24, 0.13), mat(vif[(iy + iz) % 5], 0.6), (s * 3.3, yy, z + 0.1), r=0.025)
                        b = bague(None, 0.075); b.location = (s * 3.28, yy, z + 0.25); b.rotation_euler.z = math.pi / 2
                    elif q == 2:
                        cadeau(None, (s * 3.4, yy, z + 0.17), 0.29, vif[(k + iy) % 5])
                    else:
                        cyl(0.115, 0.3, mat("#dff0f6", 0.0, verre=True), (s * 3.35, yy, z + 0.2), seg=18); cyl(0.12, 0.04, mat("#d8a850", 0.3, 1.0), (s * 3.35, yy, z + 0.36), seg=18)
                        boule(0.06, mat(("#ffd36a", "#9fe0ff", "#ffa0b8")[k % 3], 0.3, emis=6), (s * 3.35, yy, z + 0.17), sub=2)
                    boite((0.012, 0.13, 0.08), mat("#fbf3de", 0.8), (s * 3.09, yy, z - 0.005), r=0.004)   # etiquette
            for dy in (-1.33, 1.33):
                boite((0.1, 0.1, 3.1), bois, (s * 3.14, y + dy, 1.5), r=0.02)
    chiens = []
    for k, (x, y, a, c) in enumerate(((-1.85, 3.0, 165, "#d29a5c"), (1.9, 4.4, 15, "#f0dcc0"), (-1.9, 5.9, 190, "#6a4c3a"), (1.9, 7.4, -10, "#c0763e"))):
        cyl(0.55, 0.16, mat(("#4f8a9a", "#d9683f", "#8a5a9a", "#5a9a6a")[k], 0.95, grain=0.7, echelle=25), (x, y, 0.13), seg=36)
        tube([(x + math.cos(q / 24 * math.tau) * 0.55, y + math.sin(q / 24 * math.tau) * 0.55, 0.2) for q in range(25)], 0.11, mat("#f3e6cc", 0.95, grain=0.9, echelle=30))
        chiens.append(chien((x, y, 0.2), rad(a), c))
        boite((0.34, 0.4, 0.13), mat(("#e8b84a", "#4f7ab0", "#d8505a", "#f0e0c0")[k], 0.95, grain=0.7, echelle=30), (x + 0.12 * math.cos(rad(a)), y + 0.12 * math.sin(rad(a)), 0.445), (0, 0, rad(a)), r=0.06, seg=5)
    for x, y in ((-1.9, 0.9), (1.95, 1.8), (2.0, 12.6)):
        guitare(None, (x, y, 0.35), 0.9).rotation_euler = (-0.12, 0, -0.5 * x)
    voiture((-2.0, 9.5, 0.02), rad(8))
    for k in range(17):
        x, y = (-1.5, 1.5, 0.0)[k % 3] + g.uniform(-0.3, 0.3), -0.8 + k * 0.85
        z = g.uniform(2.75, 3.3)
        tube([(x, y, 4.3), (x, y, z + 0.1)], 0.008, mat("#5a3a20", 0.8))
        boule(0.12, mat(("#ffce80", "#ffb060", "#ffe0a0")[k % 3], 0.4, emis=11), (x, y, z), echelle=(1, 1, 1.25))
        cyl(0.05, 0.05, mat("#d8a850", 0.3, 1.0), (x, y, z + 0.16), seg=16)
        lumiere("POINT", (x, y, z - 0.25), "#ffd8a8", 40, taille=0.2)
    lumiere("AREA", (0, -3.6, 2.8), "#b8ccff", 420, rot=(rad(78), 0, 0), taille=3)
    lumiere("AREA", (0, 9.0, 3.4), "#ffe0b8", 160, rot=(rad(38), 0, 0), taille=2)
    lumiere("POINT", (0, 15, 2.4), "#ffb070", 300, taille=1.0)
    po = vide("poussiere")
    pm = mat("#ffe0b0", 0.5, emis=1.2)
    for _ in range(300):
        boule(g.uniform(0.003, 0.008), pm, (g.uniform(-3.0, 3.0), g.uniform(-2, 14), g.uniform(0.3, 3.4)), po, sub=1)
    return po, chiens


def escalier(y=12.6, haut=20.2, x0=3.0):
    """Echafaudage en bois en zigzag jusqu'a la bouche ; renvoie le chemin des pieds."""
    b, f = mat("#c08248", 0.55, grain=0.4, echelle=8, var=0.3), mat("#8a5228", 0.6, grain=0.4, echelle=8, var=0.3)
    n, ch = 7, [Vector((x0, y - 0.6, 0))]
    dz = haut / n
    for k in range(n):
        s = 1 if k % 2 == 0 else -1
        a, c = Vector((s * x0, y, k * dz)), Vector((-s * x0, y, (k + 1) * dz))
        m = 13
        for i in range(m):
            p = a.lerp(c, (i + 0.5) / m)
            boite((0.5, 0.95, 0.08), b, tuple(p + Vector((0, 0, -0.04))), r=0.015)
        ang = math.atan2(c.z - a.z, abs(c.x - a.x)) * (1 if s > 0 else -1)
        for dy in (-0.5, 0.5):
            boite(((c - a).length + 0.3, 0.07, 0.2), f, tuple((a + c) / 2 + Vector((0, dy, -0.18))), (0, ang, 0), r=0.015)
        boite(((c - a).length, 0.06, 0.07), f, tuple((a + c) / 2 + Vector((0, -0.5, 0.85))), (0, ang, 0), r=0.02)
        for i in range(7):
            p = a.lerp(c, i / 6)
            boite((0.05, 0.05, 0.9), f, tuple(p + Vector((0, -0.5, 0.42))), r=0.012)
            boule(0.06, mat(("#ffd37a", "#ff8a6a", "#9fd8ff", "#b8f09a")[i % 4], 0.4, emis=9), tuple(p + Vector((0, -0.55, 0.92))), sub=2)
        boite((0.95, 1.1, 0.1), b, tuple(c + Vector((-s * 0.35, 0, -0.06))), r=0.02)
        ch += [a, c]
    for sx in (-1, 1):
        for dy in (-0.5, 0.5):
            boite((0.16, 0.16, haut), f, (sx * (x0 + 0.62), y + dy, haut / 2), r=0.03)
    boite((3.0, 2.0, 0.12), b, (-x0 + 1.6, y + 1.0, haut - 0.05), r=0.02)
    return ch
