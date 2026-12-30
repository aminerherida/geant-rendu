"""LA BOUCHE DU GEANT : --scene s01..s15, temps du film en secondes (cales sur voix/temps.json)."""
import os, sys, math, random
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
from base import *
import base, moteur, acteurs as A, place, geant as G, decors
from moteur import lisse, suivre, etirer

rad = math.radians
# debut, fin de chaque plan dans le film
PLANS = {"s01": (0.0, 6.75), "s02": (6.75, 13.3), "s03": (13.3, 16.9), "s04": (16.9, 21.35), "s05": (21.35, 25.45), "s06": (25.45, 28.95),
         "s07": (28.95, 36.6), "s08": (36.6, 41.5), "s09": (41.5, 43.8), "s10": (43.8, 50.45), "s11": (50.45, 54.15),
         "s12a": (54.15, 55.8), "s12b": (55.8, 56.85), "s12c": (56.85, 58.35), "s13": (58.35, 73.0), "s14": (73.0, 80.7),
         "s15": (80.7, 84.5), "s16": (84.5, 88.56), "mini": (0, 6.75)}

LUI = dict(peau="#f6cba8", cheveux="#5a3018", haut="#2f8a66", bas="#3a4258", yeux="#4f9fe0", coiffe="meches", echarpe="#d8452f", tenue="veste", graine=61)
LINA = dict(peau="#f8d0b0", cheveux="#4a2414", haut="#f0b030", bas="#4a4468", yeux="#9a6432", coiffe="longs", tenue="manteau", taille=0.95, graine=62)


def lui(loc=(0, 0, 0), angle=0.0, **k):
    j = A.perso("lui", **{**LUI, **k}); poser(j, loc, angle); return j


def lina(loc=(0, 0, 0), angle=0.0, **k):
    j = A.perso("lina", **{**LINA, "echarpe": "#8a5ab0", **k}); poser(j, loc, angle); return j


def poser(j, loc, angle=None):
    j["R"].location = loc
    if angle is not None:
        j["R"].rotation_euler.z = angle


def cl(t, d=0.0):
    u = (t + d) % 3.1
    return max(0.0, 1 - abs(u - 0.08) / 0.08)


def vers(a, b):
    """Angle pour regarder de a vers b (le perso regarde -Y a 0)."""
    return math.atan2(b[0] - a[0], -(b[1] - a[1]))


HAUTS = ("#c8484a", "#3a8a7a", "#4f68b0", "#d8983a", "#8a5aa0", "#5a7a9a", "#c86a8a", "#6a8a48")


def passant(i, g, loc, angle, **k):
    t = g.random()
    style = dict(peau=A.PEAUX[g.randrange(6)], cheveux=g.choice(("#2a1a10", "#8a5426", "#3a3238", "#b0622a", "#e0b860", "#c8c0b8")),
                 haut=g.choice(HAUTS), bas=g.choice(("#3a4460", "#4a3e48", "#35505a", "#5a4a3a")), yeux=g.choice(("#4f9fe0", "#8a5a2e", "#4a9a6a", "#5a5a7a")),
                 coiffe=g.choice(("meches", "courts", "longs", "carre", "courts")), tenue=g.choice(("veste", "manteau", "pull", "veste", "robe")),
                 echarpe=g.choice((None, "#d8323e", "#f0b030", "#48a890", "#f0e8d8")), bonnet=g.choice((None, None, "#d8323e", "#3a7ab8", "#5a8a4a")),
                 barbe=None, taille=g.uniform(0.92, 1.08), fin=False, graine=100 + i)
    if t < 0.2:
        style.update(taille=g.uniform(0.62, 0.74), bonnet=g.choice(("#d8323e", "#3a7ab8", "#f0b030")))
    elif t < 0.4:
        style.update(barbe=style["cheveux"], coiffe="courts", tenue="veste", echarpe=None)
    if style["tenue"] == "robe":
        style["coiffe"] = g.choice(("longs", "carre"))
    style.update(k)
    j = A.perso(f"g{i}", **style)
    poser(j, loc, angle)
    j["ph"], j["t"] = g.uniform(0, 6), style["taille"]
    return j


def foule(n, graine, libre, but=(0, 16), bornes=(-7, 7, -9, 9), porte=0.3):
    """Gens tournes vers le geant ; libre(x, y) dit si la place est permise."""
    g = random.Random(graine)
    L, essais = [], 0
    while len(L) < n and essais < 9000:
        essais += 1
        x, y = g.uniform(bornes[0], bornes[1]), g.uniform(bornes[2], bornes[3])
        if not libre(x, y) or any(math.hypot(x - a, y - b) < 0.92 for a, b in L) or math.hypot(x - 7.2, y - 9.6) < 2.9:
            continue
        L.append((x, y))
    gens = []
    for i, (x, y) in enumerate(L):
        p = passant(i, g, (x, y, 0), vers((x, y), but) + g.uniform(-0.3, 0.3))
        if g.random() < porte:
            p["objet"] = porter(p, g)
        gens.append(p)
    return gens


def porter(p, g):
    """Objet tenu devant soi (les bras se mettent en consequence)."""
    c = g.choice(("#e23a44", "#3a86d8", "#f0b030", "#48a868", "#a05ac0"))
    if g.random() < 0.6:
        return G.cadeau(p["torse"], (0, -0.42, 0.22), 0.3, c)
    return G.nounours(p["torse"], (0, -0.4, 0.22), 0.8, g.choice(("#c08a52", "#e0b88a", "#d89aac")))


def vivre(gens, t, expr=("peur", "triste", "surpris"), haut=0.38, jette=0.25, marche=0.0):
    for i, p in enumerate(gens):
        ph = p["ph"]
        if "objet" in p:
            A.pose(p, t, marche, ph, g=(1.0, -0.12, 0.55), d=(1.0, -0.12, 0.55))
        elif i % 4 == 0 and jette:
            k = max(0, math.sin(t * 2.4 + ph)) ** 2
            A.pose(p, t, marche, ph, g=(2.6 * k + 0.3, 0.1, 0.4), d=(2.9 * k + 0.2, 0.1, 0.4))
        else:
            A.pose(p, t, marche, ph, g=(0.2 + 0.2 * math.sin(t + ph), 0.05, 0.3), d=(0.3, 0.05, 0.4))
        A.visage(p, expr[i % len(expr)], cl(t, ph), regard=(0.15 * math.sin(t * 0.7 + ph), 0.5 if haut else 0))
        p["tete"].rotation_euler = (-haut + 0.04 * math.sin(t * 1.3 + ph), 0, 0.18 * math.sin(t * 0.6 + ph * 2))


def souffle_geant(g, t):
    A.pose(g, t * 0.35)
    g["torse"].rotation_euler.x = 0.05 + 0.01 * math.sin(t * 0.9)


def tete_basse(g, a=0.2, z=0.0):
    g["tete"].rotation_euler = (a, 0, z)


# ================================================================== plans

def s01(d):
    """Du ciel jusqu'a la bouche, puis dans la foule qui jette."""
    place.decorer((-13, -9, -5))
    g = G.geant()
    gens = foule(46, 3, lambda x, y: y > -2.6 and (abs(x - 0.7) > 1.0 or y > 4))
    off, N = G.offrandes(20), place.neige_qui_tombe(3000)
    C = moteur.Camera([(0.0, (7.5, -17, 19), (-0.4, 18, 19.2), 26, -3), (1.9, (4.4, -6, 21.5), (0, 16, 21.6), 30, -1),
                       (3.7, (2.6, 0.2, 21.8), (0, 15, 21.0), 34, 0), (4.6, (2.0, -5.5, 12.0), (0.2, 13, 15.0), 26, 0),
                       (5.5, (0.9, -8.6, 2.9), (0.3, 8, 7.8), 23, 0), (6.75, (0.75, -7.7, 2.25), (0.2, 8, 8.6), 23, 0)], 0.01)
    C.o.data.clip_start = 0.9  # ne pas filmer l'interieur d'une ampoule
    suivre(g, gens, N, [x[0] for x in off])

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t)
        o = lisse(0.9, 3.2, t)
        A.visage(g, "neutre", cl(t, 1.2), regard=(0.35 * math.sin(t * 0.8), -0.75))
        G.bouche(g, o * (0.97 + 0.03 * math.sin(t * 5)))
        tete_basse(g, 0.1 + 0.1 * o)
        G.lancer(off, t, (0, 14.4, 20.8), 1.6)
        vivre(gens, t)
        C.placer(t)
    return anim, 0.35


def mini(d):
    """Miniature : la place, le geant bouche ouverte, de la place en haut pour le titre."""
    anim, ex = s01(d)
    C = moteur.Camera([(0, (0.9, -8.2, 2.1), (0.1, 8, 10.4), 20, 0), (4.95, (0.9, -8.2, 2.1), (0.1, 8, 10.4), 20, 0), (5.0, (1.6, -5.5, 5.0), (0.0, 13, 17.4), 24, 0), (6.75, (1.6, -5.5, 5.0), (0.0, 13, 17.4), 24, 0)], 0.0)

    def a2(t):
        anim(t); C.placer(t)
    return a2, ex


def s02(d):
    """Cave : un homme cache son chien ; le plafond s'arrache, la main descend et le prend."""
    pl = G.cave()
    H = A.perso("cache", peau="#efbd97", cheveux="#8a5426", haut="#5a7a9a", bas="#4a3e48", yeux="#4a9a6a", coiffe="courts", barbe="#8a5426", tenue="veste", graine=5)
    poser(H, (0.62, 0.75, 0), rad(-8))
    ch, tc, q = G.chien((0, 0, 0), 0, "#d29a5c", dort=False)
    m = G.main_geante(40)
    N = place.neige_qui_tombe(900)
    jour = lumiere("AREA", (0, 1.5, 9), "#c4d6ff", 0, rot=(0, 0, 0), taille=5)
    moteur.valeur(jour.data, "energy")
    C = moteur.Camera([(0, (-1.0, -3.3, 1.35), (0.3, 0.8, 0.72), 34, 0), (2.4, (-0.75, -2.9, 1.15), (0.3, 0.8, 0.85), 33, 0),
                       (3.8, (-0.7, -3.2, 0.75), (0.25, 0.9, 1.75), 24, 0), (5.4, (-0.6, -3.1, 0.75), (0.25, 0.9, 1.55), 24, 0), (6.6, (-0.55, -2.9, 0.85), (0.3, 0.9, 1.75), 25, 0)], 0.012)
    suivre(H, ch, tc, q, G.main_objs(m), pl, N)
    m["R"].scale = (0.36,) * 3

    def anim(t):
        place.tomber(N, t)
        arr = lisse(2.5, 3.3, t)
        for i, o in enumerate(pl):
            u = max(0.0, t - 2.35 - abs(i - 6) * 0.05)
            k = lisse(0, 0.75, u)
            o.location = (-3.15 + i * 0.525 + (i - 6) * 0.35 * k, 1.2 * k, 3.2 + 9 * k * k + (0.02 * math.sin(t * 60 + i) if 1.5 < t < 2.4 else 0))
            o.rotation_euler = (k * (0.8 + i * 0.13), k * (i - 6) * 0.25, k * 0.4)
        jour.data.energy = 900 * arr
        prend, leve = lisse(4.75, 5.3, t), lisse(5.4, 6.6, t)
        z = 5.6 - 4.75 * lisse(3.0, 4.85, t) + leve * 4.5
        m["R"].location = (0.12 + 0.12 * math.sin(t * 2) * (1 - prend), 0.52, z + 0.38)
        m["R"].rotation_euler = (0, 0.12 * math.sin(t * 1.5) * (1 - prend), 0)
        G.plier(m, 0.1 + 0.62 * prend + 0.08 * math.sin(t * 6) * (1 - prend))
        peur = lisse(1.5, 2.2, t)
        # chien : dans les bras puis emporte
        bras = Vector((0.42, 0.45, 0.62))
        ch.location = bras + Vector((0, 0, 0.012 * math.sin(t * 7))) + Vector((0, 0.1 * prend, leve * 4.5 + 0.12 * prend))
        ch.rotation_euler = (0, 0.12 * prend, 0.12)
        tc.rotation_euler = (0.25 * math.sin(t * 2.2), -0.3 * peur, 0.3 * math.sin(t * 1.4))
        q.rotation_euler.z = 0.6 * math.sin(t * 12)
        A.pose(H, t, 0, 0, g=(0.75 + 1.6 * leve, -0.12, 0.85 * (1 - leve)), d=(0.75 + 1.8 * leve, -0.12, 0.85 * (1 - leve)))
        H["corps"].location.z -= 0.05 * peur * (1 - leve)
        A.visage(H, "triste", cl(t), regard=(0.4 * math.sin(t * 2.1) * (1 - peur), 0.7 * peur - 0.3 * (1 - peur)), vers="peur", k=peur)
        H["tete"].rotation_euler.x = 0.12 - 0.55 * peur
        C.placer(t, dp=(0.03 * math.sin(t * 50) * (1.6 < t < 3.3), 0, 0.03 * math.sin(t * 43) * (1.6 < t < 3.3)))
    return anim, 0.45


def s03(d):
    """Les riches jettent des lingots : le geant les recrache."""
    place.decorer((-13, -9, -5))
    g = G.geant()
    r = random.Random(8)
    R = []
    for i, (x, y) in enumerate(((-1.5, -2.6), (-0.2, -1.7), (1.25, -2.5))):
        j = A.perso(f"riche{i}", peau=A.PEAUX[(0, 2, 1)[i]], cheveux=("#d9d4cc", "#3a2a20", "#b0622a")[i], haut=("#2a2a40", "#4a2440", "#1f4a40")[i], bas="#22222e",
                    tenue="costume", chapeau="haut", coiffe="courts", barbe=("#d9d4cc", None, "#b0622a")[i], lunettes=i == 0, graine=i + 3)
        poser(j, (x, y, 0), vers((x, y), (0, 16)))
        j["ph"] = i * 0.8
        j["or"] = G.lingot(j["coude_d"], (0, -0.1, -0.42), 0.62)
        R.append(j)
    for x, y in ((-2.5, -1.2), (2.4, -1.3)):   # caisses d'or
        boite((1.0, 0.6, 0.5), mat("#8a5228", 0.6, grain=0.4), (x, y, 0.25), r=0.04)
        for k in range(12):
            G.lingot(None, (x - 0.3 + (k % 3) * 0.3, y - 0.12 + (k % 2) * 0.22, 0.52 + k // 6 * 0.13), 0.45)
    gens = foule(24, 9, lambda x, y: abs(x) > 3.0 and y < 7 or y > 1.5, porte=0.5)
    V = [(G.lingot(None, (0, 0, -9), 1.5), r.uniform(-3.2, 3.2), r.uniform(-4.4, 2.0), r.uniform(0, 1.1), r.uniform(1, 9)) for _ in range(26)]
    N = place.neige_qui_tombe(1800)
    C = moteur.Camera([(0, (-0.5, -8.6, 1.5), (0.0, 6, 8.2), 23, 0), (1.7, (-0.3, -8.0, 1.4), (0, 7, 9.2), 23, 0), (2.5, (0.0, -8.4, 1.9), (0, 4, 5.4), 23, 0), (3.6, (0.15, -8.9, 2.5), (0, 1, 2.6), 24, 0)], 0.008)
    suivre(g, gens, R, N, [x["or"] for x in R], [v[0] for v in V])

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t)
        cr = lisse(1.55, 1.95, t)
        A.visage(g, "neutre", 0, regard=(0, -0.8), vers="colere", k=cr)
        G.bouche(g, 0.75 - 0.45 * lisse(1.2, 1.6, t) + 0.6 * cr)
        tete_basse(g, 0.2 - 0.16 * lisse(1.2, 1.6, t) + 0.2 * cr)
        for i, j in enumerate(R):
            k = lisse(0.15 + i * 0.2, 0.75 + i * 0.2, t)
            fin = lisse(2.1, 2.7, t)
            A.pose(j, t, 0, j["ph"], g=(0.3 + 2.3 * fin, 0.25, 0.4 + 0.7 * fin), d=(2.9 * math.sin(k * math.pi * 0.62) * (1 - fin) + 2.5 * fin, 0.2, 0.3 + 0.8 * fin))
            j["or"].scale = (1 - (k > 0.55),) * 3
            A.visage(j, "sourire" if fin < 0.4 else "peur", cl(t, i), regard=(0, 0.6))
            j["tete"].rotation_euler.x = -0.35 + 0.5 * fin
            j["corps"].location.z -= 0.12 * fin
        b = Vector((0, 14.2, 20.6))
        for i, (o, x, y, dt, h) in enumerate(V):
            if i < 6:     # a l'aller
                u = (t - 0.45 - i * 0.12) / 0.85
                a, c, hh = Vector(((i % 3 - 1) * 1.4, -2, 2)), b, 4
                if 0 < u < 1:
                    p = a.lerp(c, u); p.z += math.sin(u * math.pi) * hh; o.location = p; o.scale = (0.6,) * 3; o.rotation_euler = (t * 7, t * 5, i); continue
            u = (t - 1.65 - dt * 0.75) / 0.95
            if u < 0:
                o.scale = (0, 0, 0); continue
            o.scale = (1,) * 3 if abs(x) > 0 else (1,) * 3
            sol_ = Vector((x + (2.0 if 0 <= x < 2.0 else -2.0 if -2.0 < x < 0 else 0), y, 0.14))
            v = min(1, u)
            p = b.lerp(sol_, v); p.z += math.sin(v * math.pi) * h * 0.35
            if u > 1:
                p.z += 0.35 * abs(math.sin((u - 1) * 7)) * math.exp(-(u - 1) * 5)
            o.location = p
            w = min(u, 1.15)
            o.rotation_euler = (w * 9 * (1 - lisse(1, 1.15, u)), w * 7 * (1 - lisse(1, 1.15, u)), i + w * 2)
        vivre(gens, t, ("surpris", "peur", "triste"), jette=0)
        C.placer(t, dp=(0, 0, 0.05 * math.sin(t * 40) * math.exp(-max(0, t - 1.6) * 3) * (t > 1.6)))
    return anim, 0.35


def s04(d):
    """Le maire jure qu'il aime sa femme ; la main prend sa voiture."""
    place.decorer((-13, 9, 13))
    M = A.perso("maire", peau="#f3c6a3", cheveux="#c8c0b8", haut="#2c3a5e", bas="#28304a", yeux="#5a7a9a", tenue="maire", coiffe="courts", barbe=None, chapeau="haut", graine=4)
    F = A.perso("femme", peau="#f0c09a", cheveux="#b0522a", haut="#a83a6a", bas="#4a3e58", yeux="#4a9a6a", tenue="robe", coiffe="carre", echarpe="#f0e8d8", taille=0.95, graine=6)
    poser(M, (-0.45, -3.4, 0.36), rad(12)); poser(F, (0.42, -3.35, 0.36), rad(-14))
    rouge = mat("#c8323a", 0.9, grain=0.5, echelle=30)
    boite((3.4, 1.7, 0.36), mat("#a8703c", 0.6, grain=0.4), (0, -3.3, 0.17), r=0.04); boite((3.2, 1.55, 0.04), rouge, (0, -3.3, 0.36), r=0.015)
    vo = G.voiture((0.3, 0.7, 0), rad(38))
    gens = foule(26, 12, lambda x, y: abs(x) > 3.1 or y > 4.2, but=(0, -2), porte=0.3)
    m = G.main_geante(40)
    N = place.neige_qui_tombe(1800)
    C = moteur.Camera([(0, (0.5, -7.2, 1.75), (0.0, -3.4, 1.25), 38, 0), (1.9, (0.4, -7.0, 1.7), (0, -3.2, 1.35), 36, 0), (3.0, (0.2, -7.9, 1.35), (0.1, -1.5, 2.35), 25, 0), (4.5, (0.15, -8.1, 1.3), (0.1, -1.5, 2.7), 24, 0)], 0.007)
    suivre(M, F, vo, G.main_objs(m), gens, N)

    def anim(t):
        place.tomber(N, t)
        prend, leve = lisse(2.55, 2.95, t), lisse(3.0, 4.6, t)
        z = 13 - 10.35 * lisse(1.5, 2.7, t) + leve * 7
        m["R"].location = (0.3, 0.5, z)
        m["R"].rotation_euler = (0, 0, rad(38 + 90))
        G.plier(m, 0.12 + 0.5 * prend)
        vo.location.z = leve * 7
        vo.rotation_euler = (0.06 * math.sin(t * 5) * leve, 0.1 * math.sin(t * 4) * leve, rad(38))
        vu = lisse(2.7, 3.05, t)
        parle = A.bouge_levres(t) * (0.35 < t < 1.75)
        A.pose(M, t, 0.0, 0, g=(1.0 * (1 - vu) + 2.5 * vu, -0.15 + 0.3 * vu, 1.3 * (1 - vu) + 0.2), d=(0.35 + 2.3 * vu, 0.55 - 0.3 * vu, 0.5))
        M["R"].rotation_euler.z = rad(12) + rad(150) * vu
        A.visage(M, "sourire", cl(t), parle=parle, vers="peur", k=vu)
        M["tete"].rotation_euler.x = -0.4 * vu
        A.pose(F, t, 0.0, 2, g=(0.3 + 0.5 * lisse(3.3, 3.7, t), 0.5 * lisse(3.3, 3.7, t), 1.7 * lisse(3.3, 3.7, t)), d=(0.3 + 0.5 * lisse(3.3, 3.7, t), 0.5 * lisse(3.3, 3.7, t), 1.7 * lisse(3.3, 3.7, t)))
        A.visage(F, "sourire", cl(t, 1.5), regard=(-0.8, 0.1) if t > 2.9 else (-0.3, 0.2), vers="colere", k=lisse(2.95, 3.2, t))
        F["tete"].rotation_euler.z = -0.45 * lisse(2.9, 3.2, t)
        vivre(gens, t, ("surpris", "neutre", "sourire"), haut=0.05 + 0.3 * vu, jette=0)
        C.placer(t, dp=(0, 0, 0.04 * math.sin(t * 45) * (2.55 < t < 3.1)))
    return anim, 0.35


def s05(d):
    """Lui, tranquille au milieu des gens qui tremblent."""
    place.decorer((-13, -5, 3, 7))
    H = lui((0.0, 0, 0), 0.0)
    gens = foule(34, 21, lambda x, y: abs(x) > (1.0 if y > 1.2 else 1.35 + 0.28 * (1.2 - y) if y > -1.8 else 2.6), but=(0, -40), bornes=(-6.5, 6.5, -5.5, 9), porte=0.55)
    N = place.neige_qui_tombe(2200)
    C = moteur.Camera([(0, (0.55, -6.6, 1.35), (0, 0.4, 1.2), 34, 0), (4.1, (0.25, -5.2, 1.3), (0, -1.2, 1.22), 40, 0)], 0.007)
    suivre(H, gens, N)

    def anim(t):
        place.tomber(N, t)
        arr = 1 - lisse(2.5, 3.0, t)
        poser(H, (0, 1.6 - 2.6 * min(1, t / 2.9) + 0.0, 0))
        A.pose(H, t, 0.55 * arr, 0, g=(0.35, -0.02, 0.75), d=(0.35, -0.02, 0.75), cadence=6.2)
        A.visage(H, "neutre", cl(t), regard=(0.35 * math.sin(t * 1.1), 0), vers="triste", k=lisse(3.0, 3.6, t))
        H["tete"].rotation_euler = (0.12 * lisse(3.0, 3.7, t), 0, 0.22 * math.sin(t * 1.2) * arr)
        vivre(gens, t, ("peur", "peur", "triste", "surpris"), haut=0.3, jette=0)
        for i, p in enumerate(gens):
            p["corps"].location.x = 0.008 * math.sin(t * 47 + i)    # ils tremblent
        C.placer(t)
    return anim, 0.35


def s06(d):
    """Mars : la meme place, les cerisiers, Lina."""
    place.HIVER[0], place.NUIT[0] = False, False
    place.decorer()
    for k, (x, y) in enumerate(((-3.6, 3.2), (3.7, 4.4), (-4.4, -3.4), (4.8, -1.2), (0.3, 8.6))):
        place.cerisier((x, y, 0), k)
    H = lui((-0.62, 0, 0), rad(62), echarpe=None, haut="#3a9a72")
    L = lina((0.75, 0, 0), rad(-60), echarpe=None, tenue="robe", haut="#f5b83a")
    fl = vide("fleur", (0, 0, 0), L["coude_g"]); fl.location = (0, -0.06, -0.36)
    for k in range(7):
        a = k / 7 * math.tau
        r = 0.05 if k else 0
        tube([(0, 0, 0), (math.cos(a) * r, -0.02, -0.2)], 0.007, mat("#5fa858", 0.6), fl)
        boule(0.045, mat(("#ff8aa8", "#ffd65a", "#fff4f0")[k % 3], 0.6), (math.cos(a) * r, -0.02, -0.22), fl, sub=2)
    gens = foule(12, 31, lambda x, y: y > 3 or abs(x) > 3.2, but=(0, -10), porte=0)
    P = place.petales()
    lumiere("AREA", (-2.5, -5, 3.5), "#fff0dc", 420, rot=(rad(58), 0, rad(-26)), taille=3)
    C = moteur.Camera([(0, (0.9, -5.6, 1.3), (0.1, 0, 1.2), 33, 0), (3.5, (-0.25, -4.3, 1.3), (0.05, 0, 1.18), 41, 0)], 0.006)
    suivre(H, L, gens, P)

    def anim(t):
        for k, p in enumerate(P):
            p.location = (math.sin(t * 0.9 + k) * 0.4 + t * 0.25, 0.1 * math.sin(t + k), -t * (0.55 + 0.12 * k))
        arr = lisse(0.15, 1.35, t)
        poser(L, (2.3 - 1.62 * arr, -0.15 * (1 - arr), 0))
        off = lisse(1.5, 2.1, t)
        A.pose(L, t, 0.7 * (1 - lisse(1.1, 1.4, t)), 0, g=(1.35 * off + 0.5, 0.0, 0.5), d=(0.3, 0.05, 0.4))
        fl.rotation_euler.x = 1.6
        A.visage(L, "joie" if t < 1.5 else "sourire", cl(t, 0.7), regard=(-0.1, 0.1))
        L["tete"].rotation_euler = (0, 0.1 * math.sin(t * 2.2), 0)
        A.pose(H, t, 0, 1, g=(0.3, 0.05, 0.4), d=(0.3 + 1.0 * lisse(2.2, 2.8, t), 0, 0.5))
        A.visage(H, "neutre", cl(t, 2.0), regard=(-0.1, 0.0), vers="sourire", k=lisse(1.5, 1.9, t))
        H["tete"].rotation_euler = (0, -0.07 * lisse(1.5, 2, t), 0)
        vivre(gens, t, ("sourire", "joie", "neutre"), haut=0.0, jette=0)
        C.placer(t)
    return anim, 0.35


def s07(d):
    """Decembre : il ment a Lina ; elle part ; l'oeil du geant a la fenetre."""
    G.appartement()
    H, L = lui((-0.6, -0.5, 0), rad(58)), lina((0.62, -0.45, 0), rad(-56))
    lar = A.larmes(L)
    o, pu, pa = G.oeil_geant((0.0, 4.6, 1.75), 1.55)
    N = place.neige_qui_tombe(1500)
    for n in N:
        n.location.y = 0
    C = moteur.Camera([(0, (0.35, -5.1, 1.75), (0, 0, 1.22), 37, 0), (2.7, (0.1, -4.6, 1.7), (0, 0, 1.2), 37, 0), (4.4, (-0.1, -4.6, 1.65), (0.03, 0, 1.22), 36, 0),
                       (5.6, (0.1, -4.9, 1.6), (-0.1, 0.8, 1.4), 35, 0), (7.65, (0.5, -4.5, 1.55), (-0.14, 1.0, 1.42), 36, 0)], 0.005)
    suivre(H, L, lar, o, pu, pa)
    for n in N:       # dehors seulement
        for c in list(n.children):
            if c.location.y < 2.9:
                c.location.y = 2.9 + (abs(c.location.y) % 9)
    suivre(N)

    def anim(t):
        for k, n in enumerate(N):
            n.location = (math.sin(t * 0.7 + k * 2) * 0.3, 0, -t * (0.6 + k * 0.2))
        dit = lisse(2.6, 2.9, t) * (1 - lisse(3.9, 4.1, t))
        part = lisse(4.35, 5.5, t)
        vu = lisse(6.35, 6.9, t)
        A.pose(H, t, 0, 0, g=(0.35 + 0.25 * lisse(0.9, 1.6, t) * (1 - part), 0.05, 0.6), d=(0.35 + 0.9 * dit, 0.1, 0.6))
        A.visage(H, "triste", cl(t), parle=A.bouge_levres(t) * (2.7 < t < 3.95), regard=(0.15, -0.35 * lisse(2.6, 3.2, t)), vers="peur", k=vu)
        poser(H, (-0.6, -0.5, 0), rad(58) - rad(150) * lisse(6.2, 6.85, t) * -1 if t > 6.1 else rad(58))
        H["tete"].rotation_euler = (0.18 * lisse(4.3, 4.9, t) * (1 - vu) - 0.25 * vu, 0, 0)
        choc = lisse(3.3, 3.8, t)
        poser(L, (0.62 + 2.3 * part, -0.45 - 1.6 * part, 0), rad(-56) + rad(112) * lisse(4.2, 4.6, t))
        A.pose(L, t, 0.8 * lisse(4.3, 4.6, t), 0, g=(0.3 + 0.9 * lisse(4.3, 4.8, t), 0, 0.5 + 1.1 * lisse(4.3, 4.8, t)), d=(0.3, 0, 0.4))
        A.visage(L, "neutre", cl(t, 1.1), regard=(-0.1, 0), vers="pleure", k=choc)
        L["tete"].rotation_euler.x = 0.2 * choc
        A.couler(lar, t, 3.7)
        ouvre = lisse(5.55, 6.1, t)
        o.location = (0.0, 4.6 + 3.5 * (1 - lisse(5.0, 5.7, t)), 1.75 - 7 * (1 - lisse(5.0, 5.7, t)))
        pa.rotation_euler.x = rad(18 - 75 * ouvre + 40 * cl(t, 2.35))
        pu.location = (0.35 * math.sin((t - 5.6) * 2.2) * (1 - lisse(6.6, 6.9, t)) - 0.25 * lisse(6.6, 6.9, t), 0.75 * 1.55, -0.12)
        C.placer(t)
    return anim, 0.35


def s08(d):
    """La bague de sa mere, recrachee a ses pieds."""
    place.decorer((-13, -9))
    g = G.geant()
    H = lui((0, -1.0, 0), math.pi)
    b = G.bague(None, 0.065)
    ec = lumiere("POINT", (0, 0, 0), "#ffe0a0", 9, taille=0.05)
    gens = foule(30, 41, lambda x, y: abs(x) > 1.9 or y > 3.5, porte=0.3)
    N = place.neige_qui_tombe(2400)
    # pave nu devant lui pour que la bague se voie
    C = moteur.Camera([(0, (0.95, -4.6, 1.75), (-0.1, 2.0, 2.9), 27, 0), (1.0, (0.95, -5.2, 1.6), (0, 6, 7.0), 24, 0), (2.4, (1.05, -5.0, 1.3), (0, 8, 9.4), 23, 0), (3.0, (1.0, -4.0, 1.1), (0, 5, 6.2), 25, 0),
                       (3.75, (1.15, -2.6, 0.62), (0.2, 0.0, 0.25), 32, 0, 2.6), (4.9, (0.95, -1.75, 0.42), (0.26, -0.28, 0.2), 38, 0, 1.6)], 0.006)
    suivre(g, H, b, ec, gens, N)

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t)
        cr = lisse(2.55, 2.8, t)
        A.visage(g, "neutre", cl(t), regard=(0, -0.9), vers="colere", k=cr)
        G.bouche(g, 0.95 - 0.8 * lisse(2.05, 2.35, t) + 0.8 * cr - 0.9 * lisse(3.0, 3.4, t))
        tete_basse(g, 0.22 - 0.12 * lisse(2.1, 2.4, t) + 0.14 * cr)
        jet = lisse(0.75, 1.1, t)
        tomb = lisse(3.5, 4.0, t)
        A.pose(H, t, 0, 0, g=(0.3, 0.05, 0.4), d=((0.9 + 2.0 * jet * (1 - lisse(1.3, 1.9, t))) * (1 - tomb) + 0.12 * tomb, 0.05, (0.9 * (1 - jet) + 0.3) * (1 - tomb)))
        A.visage(H, "triste", cl(t), regard=(0, 0.5), vers="peur", k=tomb)
        H["tete"].rotation_euler.x = -0.42 * (1 - tomb) + 0.5 * tomb
        main = Vector((-0.36, -0.62, 1.25))
        gu, sol_ = Vector((0, 14.4, 20.8)), Vector((0.28, -0.42, 0.075))
        if t < 0.98:
            p = main + Vector((0, 0, 0.35 * jet)); k = 1.0
        elif t < 2.1:
            u = (t - 0.98) / 1.12
            p = main.lerp(gu, u); p.z += math.sin(u * math.pi) * 3.5; k = 1.6 + 7 * math.sin(u * math.pi / 2)
        elif t < 2.65:
            p = gu; k = 0.0
        else:
            u = min(1, (t - 2.65) / 0.95)
            p = gu.lerp(sol_, u); p.z += math.sin(u * math.pi) * 2.0; k = 1 + 7 * (1 - u)
            v = t - 3.6
            if v > 0:
                p.z += 0.28 * abs(math.sin(v * 8)) * math.exp(-v * 4.5); p.x -= 0.0
        b.location, b.scale = p, (k,) * 3
        b.rotation_euler = (t * 9 * (t < 3.6) + (t >= 3.6) * (1.45 - 1.2 * math.exp(-(t - 3.6) * 5) * math.cos(t * 20)), 0, t * 6 if t < 4.4 else 4.4 * 6)
        ec.location = p + Vector((0, -0.12, 0.12))
        vivre(gens, t, ("peur", "surpris", "triste"), jette=0.2)
        C.placer(t)
    return anim, 0.35


def s09(d):
    """La main file au-dessus des toits, le geant derriere."""
    place.nuit()
    r = random.Random(3)
    boite((400, 400, 0.4), mat("#c6d0e6", 0.8, grain=0.5, echelle=2), (0, 0, -0.24), r=0)
    coul = ["#c4745c", "#dfae6e", "#7d95bd", "#98ab7c", "#c27a8c", "#e6c896", "#9080a8"]
    k = 0
    for j in range(8):
        y = -46 + j * 11
        x = -25 + (j % 2) * 2
        while x < 25:
            l = r.uniform(4.5, 6.2)
            place.maison((x + l / 2, y, 0), 0, l, r.choice((1, 2, 2, 3)), coul[k % 7], r)
            x += l + 0.1; k += 1
        for x in (-10, -2, 6, 13):
            lumiere("POINT", (x, y - 3.5, 3.2), "#ffbe70", 260, taille=0.3)
            cyl(0.08, 3.2, mat("#2a2c34", 0.4, 0.9), (x, y - 3.5, 1.6)); boite((0.44, 0.44, 0.5), mat("#ffd890", 0.3, emis=8), (x, y - 3.5, 3.4), r=0.07)
    g = G.geant((0, 58, 0)); m = G.main_geante(90)
    N = [vide(f"n{q}") for q in range(3)]
    bl = mat("#f4f8ff", 0.5, emis=1.0)
    for i in range(3200):
        boule(r.uniform(0.015, 0.045), bl, (r.uniform(-12, 12), r.uniform(-60, 45), r.uniform(8, 26)), N[i % 3], sub=1)
    C = moteur.Camera([(0, (2.6, 0.5, 16.0), (0.2, 16, 14.8), 25, -4), (1.2, (1.5, -19.6, 15.2), (0, -4, 13.6), 26, 2), (2.3, (-2.0, -38.6, 14.3), (0, -22, 12.9), 27, 5)], 0.03)
    suivre(m and G.main_objs(m), g, N)

    def anim(t):
        for q, n in enumerate(N):
            n.location = (math.sin(t + q) * 0.3, 0, -t * (0.8 + 0.2 * q))
        A.pose(g, t); A.visage(g, "colere", 0, regard=(0, -0.3)); G.bouche(g, 0); g["bras_g"].scale = (0, 0, 0); g["bras_d"].rotation_euler.x = -1.2
        y = 14 - 18.5 * t
        m["R"].location = (0.5 * math.sin(t * 2.2), y, 12.6 + 0.5 * math.sin(t * 2.6))
        m["R"].rotation_euler = (rad(-90) + 0.06 * math.sin(t * 3), math.pi + 0.18 * math.sin(t * 2.2), 0.04 * math.sin(t * 2))
        G.plier(m, 0.14 + 0.08 * math.sin(t * 5))
        C.placer(t)
    return anim, 0.4


def s10(d):
    """Le quai : la main attrape Lina, avec sa valise. Il reste le billet."""
    G.gare()
    L = lina((0.35, 0.0, 0.0), rad(-10))
    lar = A.larmes(L)
    v = G.valise((0, 0, 0))
    m = G.main_geante(44)
    r = random.Random(5)
    gens = [passant(i, r, (x, y, 0), a, tenue="manteau") for i, (x, y, a) in enumerate(((-1.7, 6.2, 1.2), (1.2, 8.5, -1.0), (-0.6, 11, 0.3), (1.6, 13, 2.0)))]
    N = place.neige_qui_tombe(2400)
    bi = vide("billet")
    boite((0.36, 0.2, 0.006), mat("#fff3d2", 0.7), (0, 0, 0), parent=bi, r=0.002)
    boite((0.36, 0.035, 0.0065), mat("#d8452f", 0.7), (0, 0.078, 0), parent=bi, r=0.002)
    texte("ALLER SIMPLE", mat("#3a2418", 0.8), (0, 0.012, 0.0035), taille=0.05, ep=0.0004, parent=bi)
    texte("31 décembre  00:12", mat("#3a2418", 0.8), (0, -0.05, 0.0035), taille=0.028, ep=0.0003, parent=bi)
    C = moteur.Camera([(0, (-1.5, -6.6, 1.25), (0.35, 0, 1.7), 29, 0), (1.0, (-1.2, -5.8, 1.0), (0.4, 0, 1.75), 29, 0), (2.4, (-1.0, -5.0, 1.15), (0.4, 0, 1.55), 33, 0), (3.6, (-0.8, -4.7, 1.3), (0.4, 0.1, 2.2), 32, 0),
                       (4.7, (-0.5, -3.6, 1.1), (0.35, -0.3, 1.1), 30, 0), (5.6, (0.28, -1.75, 0.85), (0.3, -0.55, 0.0), 38, 0, 1.45), (6.65, (0.3, -1.35, 0.78), (0.3, -0.62, 0.0), 40, 0, 1.05)], 0.006)
    suivre(L, lar, v, G.main_objs(m), N, bi, gens)
    m["R"].scale = (0.55,) * 3

    def anim(t):
        place.tomber(N, t)
        prend, leve = lisse(0.95, 1.3, t), lisse(3.0, 4.6, t) * 7 + 0.35 * lisse(1.3, 2.1, t) + 0.05 * math.sin(t * 2.4) * lisse(1.5, 2, t)
        z = 9 - 7.75 * lisse(-0.1, 1.05, t)
        m["R"].location = (0.42, 0.78, z + leve + 0.12)
        m["R"].rotation_euler = (0, 0.04 * math.sin(t * 2), 0)
        G.plier(m, 0.03 + 0.13 * prend)
        peur = lisse(0.2, 0.6, t)
        poser(L, (0.35, 0.0, leve), rad(-10))
        tri = lisse(1.9, 2.6, t)
        A.pose(L, t, 0, 0, g=(0.35 + 0.8 * peur * (1 - tri), 0.05, 0.6), d=(0.12, 0.08, 0.05))
        for c, s in (("g", 1), ("d", -1)):
            L["jambe_" + c].rotation_euler.x = s * 0.35 * math.sin(t * 7) * prend * math.exp(-max(0, t - 1.3) * 1.2)
        A.visage(L, "peur" if tri < 0.5 else "pleure", cl(t), regard=(0, 0.8 * peur * (1 - tri) - 0.4 * tri))
        L["tete"].rotation_euler.x = -0.4 * peur * (1 - tri) + 0.2 * tri
        A.couler(lar, t, 2.4)
        v.location = (0.35 + 0.42, -0.14, max(0.0, 0.0 + leve - 0.0)); v.rotation_euler = (0, 0.12 * math.sin(t * 3.2) * prend, 0.1)
        u = max(0.0, min(1.0, (t - 3.3) / 1.7))
        w = 1 - u
        bi.location = (0.3 + 0.34 * math.sin(u * 9) * w, -0.62, 0.02 + 2.0 * w * w)
        bi.rotation_euler = (0.5 * math.sin(u * 11) * w, 0.6 * math.cos(u * 9) * w, 0.12 + w * 2)
        bi.scale = (1.0 if t > 3.3 else 0.0,) * 3
        for i, p in enumerate(gens):
            A.pose(p, t, 0, p["ph"], g=(2.2 * peur, 0.1, 0.6)); A.visage(p, "peur" if peur > 0.4 else "neutre", cl(t, i)); p["tete"].rotation_euler.x = -0.3 * peur
        C.placer(t, dp=(0, 0, 0.05 * math.sin(t * 45) * (0.9 < t < 1.35)))
    return anim, 0.35


def s11(d):
    """Il court vers le geant, la foule s'ecarte."""
    place.decorer((-13, -9, -5, -1, 3))
    g = G.geant()
    H = lui((0, -10, 0), math.pi)
    gens = foule(48, 51, lambda x, y: abs(x) > 1.35, porte=0.4)
    N = place.neige_qui_tombe(2600)
    C = moteur.Camera([(0, (0.6, -14.2, 1.05), (0, 2, 5.5), 22, 0), (1.6, (-0.5, -7.6, 1.0), (0, 8, 6.4), 22, -2), (3.7, (0.4, 3.6, 1.05), (-0.6, 16, 9.8), 22, 1)], 0.02)
    suivre(g, H, gens, N)

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t)
        A.visage(g, "neutre", cl(t), regard=(0, -0.95)); G.bouche(g, 0.7); tete_basse(g, 0.3)
        y = -10.6 + 5.0 * t + 0.35 * t * t
        poser(H, (-0.6 * lisse(1.5, 3.7, t), y, 0), math.pi)
        A.pose(H, t, 1.25, 0, g=(0.2, 0, 1.0), d=(0.2, 0, 1.0), cadence=15)
        H["torse"].rotation_euler.x = 0.2
        A.visage(H, "colere", 0, regard=(0, 0.5)); H["tete"].rotation_euler.x = -0.3
        vivre(gens, t, ("surpris", "peur", "surpris"), jette=0)
        for p in gens:      # ils se retournent vers lui
            x, yy = p["R"].location.x, p["R"].location.y
            q = lisse(-3.5, 0.5, y - yy)
            p["tete"].rotation_euler.z = (0.7 if x > 0 else -0.7) * math.sin(q * math.pi)
            p["tete"].rotation_euler.x = -0.35 * (1 - math.sin(q * math.pi))
        C.placer(t)
    return anim, 0.35


def grimpe(H, t, p, angle=math.pi, vit=9.0):
    poser(H, p, angle)
    s = math.sin(t * vit)
    A.pose(H, t, 0, 0, g=(2.75 + 0.35 * s, 0.05, 0.25 - 0.2 * s), d=(2.75 - 0.35 * s, 0.05, 0.25 + 0.2 * s))
    H["jambe_g"].rotation_euler.x = -0.55 - 0.45 * s
    H["jambe_d"].rotation_euler.x = -0.55 + 0.45 * s
    H["torse"].rotation_euler.x = 0.08
    H["tete"].rotation_euler.x = -0.35
    A.visage(H, "colere", 0, regard=(0, 0.7))


def base_grimpe(vide_foule=20):
    place.decorer((-13, -9, -5))
    g = G.geant(); H = lui()
    gens = foule(vide_foule, 61, lambda x, y: abs(x) > 1.5, porte=0.2)
    N = place.neige_qui_tombe(2600)
    suivre(g, H, gens, N)
    return g, H, gens, N


def s12a(d):
    """Les lacets."""
    g, H, gens, N = base_grimpe(14)
    x = 0.128 * 17
    C = moteur.Camera([(0, (x + 3.6, 10.4, 2.6), (x, 15.5, 3.2), 27, 0), (1.65, (x + 3.0, 10.6, 4.4), (x, 15.7, 5.2), 27, 0)], 0.012)

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t); A.visage(g, "neutre", 0, regard=(0, -0.9)); G.bouche(g, 0.6)
        grimpe(H, t, (x, 16.28 - 0.0 * t, 1.75 + 1.15 * t), vit=11)
        vivre(gens, t, ("surpris",), jette=0); C.placer(t)
    return anim, 0.35


def s12b(d):
    """La ceinture."""
    g, H, gens, N = base_grimpe(30)
    C = moteur.Camera([(0, (6.2, 10.0, 10.6), (2.0, 16.0, 11.8), 27, 0), (1.05, (5.6, 9.8, 11.4), (2.0, 16.0, 12.6), 27, 0)], 0.012)

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t); A.visage(g, "neutre", 0, regard=(0, -0.9)); G.bouche(g, 0.6)
        grimpe(H, t, (2.75, 15.88, 10.3 + 1.1 * t), vit=11)
        vivre(gens, t, ("surpris",), jette=0); C.placer(t)
    return anim, 0.35


def s12c(d):
    """La barbe, puis la bouche ouverte au-dessus."""
    g, H, gens, N = base_grimpe(40)
    C = moteur.Camera([(0, (3.4, 6.4, 16.2), (0.1, 14.5, 18.6), 25, 0), (1.5, (2.2, 6.8, 18.2), (0, 14.8, 20.4), 26, 0)], 0.012)

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t); A.visage(g, "surpris", 0, regard=(0, -1.0)); G.bouche(g, 0.95); tete_basse(g, 0.02)
        grimpe(H, t, (0.0, 13.0 + 0.36 * t, 16.6 + 1.25 * t), vit=11)
        vivre(gens, t, ("surpris",), jette=0); C.placer(t)
    return anim, 0.35


def s13(d):
    """Dans la bouche : une seule avancee lente le long de ce qu'il a garde."""
    po, chiens = G.interieur_bouche()
    H = lui((0, -1, 0), math.pi)
    C = moteur.Camera([(0, (0.9, -4.6, 1.75), (0, 4, 1.5), 22, 0), (2.4, (0.6, -2.6, 1.6), (0.1, 5, 1.45), 23, 0),
                       (3.4, (0.35, -0.6, 1.45), (-2.6, 2.4, 1.45), 26, 0), (4.3, (0.1, 0.3, 1.45), (2.7, 3.0, 1.35), 28, 0), (5.3, (0.3, 1.6, 1.05), (-1.7, 3.1, 0.35), 34, 0),
                       (6.6, (0.35, 2.3, 1.2), (-1.5, 5.6, 0.75), 28, 0), (8.4, (0.75, 3.9, 1.5), (-0.6, 8.2, 1.25), 26, 0), (10.2, (1.65, 6.3, 1.5), (-0.5, 7.6, 1.25), 27, 0), (12.2, (0.95, 9.7, 1.45), (0.0, 7.0, 1.28), 30, 0), (14.65, (0.4, 9.6, 1.4), (0.0, 7.0, 1.36), 37, 0)], 0.006)
    suivre(H, po, [c[1] for c in chiens], [c[2] for c in chiens], [c[0] for c in chiens])

    def anim(t):
        po.location = (math.sin(t * 0.3) * 0.15, 0, t * 0.03)
        y = moteur.hermite([(0, (-1.2, 0, 0)), (2.4, (1.4, 0, 0)), (4.3, (3.6, 0, 0)), (7.2, (5.4, 0, 0)), (8.6, (6.5, 0, 0)), (10.5, (7.0, 0, 0)), (14.65, (7.02, 0, 0))], t).x
        y2 = moteur.hermite([(0, (-1.2, 0, 0)), (2.4, (1.4, 0, 0)), (4.3, (3.6, 0, 0)), (7.2, (5.4, 0, 0)), (8.6, (6.5, 0, 0)), (10.5, (7.0, 0, 0)), (14.65, (7.02, 0, 0))], t + 0.05).x
        ma = min(0.75, (y2 - y) / 0.05 * 0.7)
        poser(H, (0.1 * math.sin(t * 0.5), y, 0.08), math.pi)
        A.pose(H, t, ma, 0, g=(0.25, 0.06, 0.35), d=(0.25, 0.06, 0.35), cadence=6.5)
        regard = 0.7 * math.sin(t * 0.75)
        fin = lisse(11.0, 12.0, t)
        vu = lisse(13.6, 13.9, t)
        A.visage(H, "surpris" if t < 9 else "triste", cl(t), regard=(0.3 * math.sin(t * 1.3) * (1 - vu), 0.2 + 0.1 * vu), vers="surpris", k=vu)
        H["tete"].rotation_euler = (-0.08 - 0.1 * math.sin((t - 11) * 1.2) * fin * (1 - vu), 0, regard * (1 - vu) * (1 - 0.4 * fin))
        for k, (c, te, q) in enumerate(chiens):
            c.scale = (1, 1, 1 + 0.03 * math.sin(t * 2.2 + k))
            te.rotation_euler.x = 0.03 * math.sin(t * 2.2 + k)
            q.rotation_euler.z = 0.25 * max(0, math.sin(t * 1.3 + k * 2))
        C.placer(t)
    return anim, 0.0


def s14(d):
    """Lina au fond ; « J'ai menti. »"""
    po, chiens = G.interieur_bouche()
    boite((1.7, 0.8, 0.42), mat("#d9683f", 0.95, grain=0.6, echelle=25), (0.15, 11.6, 0.28), r=0.19, seg=6)
    L = lina((0.2, 11.35, -0.02), 0.0)
    v = G.valise((1.35, 11.2, 0.06)); v.rotation_euler.z = -0.3
    fil = [(-2.4 + k * 0.4, 13.2, 2.35 - 0.42 * math.sin(k / 12 * math.pi)) for k in range(13)]
    tube(fil, 0.012, mat("#3a2420", 0.7))
    for k, p in enumerate(fil):
        boule(0.05, mat(("#ffd98a", "#ff9a7a", "#8fd8e8", "#b8e890")[k % 4], 0.3, emis=5), (p[0], p[1] - 0.03, p[2] - 0.06))
    H = lui((-0.35, 8.0, 0.08), math.pi)
    lL, lH = A.larmes(L), A.larmes(H)
    lumiere("AREA", (1.6, 8.2, 2.7), "#ffe6c4", 110, rot=(rad(52), 0, rad(24)), taille=1.6)
    lumiere("AREA", (-1.8, 11.6, 2.5), "#ffdcb4", 70, rot=(rad(-48), 0, rad(-20)), taille=1.4)
    C = moteur.Camera([(0, (1.1, 7.0, 1.4), (0.1, 11.2, 0.95), 32, 0), (2.0, (0.95, 8.1, 1.2), (0.15, 11.3, 0.95), 38, 0), (4.7, (0.8, 8.5, 1.15), (0.12, 11.2, 0.98), 41, 0),
                       (5.3, (1.6, 11.6, 1.35), (-0.25, 9.95, 1.2), 38, 0), (6.5, (1.45, 11.75, 1.32), (-0.22, 10.0, 1.2), 42, 0), (7.7, (2.2, 9.2, 1.4), (0.0, 10.6, 1.05), 36, 0)], 0.004)
    # deux cameras : champ (0-5) et contrechamp (5-6.55), puis profil
    A1 = [(0, (1.1, 7.0, 1.4), (0.1, 11.2, 0.95), 32, 0), (2.0, (0.95, 8.1, 1.2), (0.15, 11.3, 0.95), 38, 0), (4.95, (0.8, 8.5, 1.15), (0.12, 11.2, 0.98), 41, 0)]
    A2 = [(4.95, (1.32, 11.45, 1.45), (-0.34, 9.9, 1.24), 37, 0), (6.5, (1.2, 11.33, 1.42), (-0.34, 9.9, 1.26), 40, 0)]
    A3 = [(6.5, (2.75, 9.35, 1.3), (-0.02, 10.72, 0.98), 24, 0), (7.7, (2.6, 9.45, 1.25), (0.0, 10.74, 0.98), 25, 0)]

    def jeu(K):
        C.p, C.c = [(c[0], c[1]) for c in K], [(c[0], c[2]) for c in K]
        C.f = [(c[0], (c[3], c[4], (Vector(c[2]) - Vector(c[1])).length)) for c in K]
    suivre(L, H, po, lL, lH, [c[1] for c in chiens], [c[2] for c in chiens])

    def anim(t):
        po.location = (0.1, 0, 0.44 + t * 0.03)
        jeu(A1 if t < 4.95 - 1e-6 else A2 if t < 6.5 - 1e-6 else A3)
        y = 7.9 + 2.0 * lisse(0, 1.5, t)
        poser(H, (-0.36, y, 0.08), math.pi - 0.12)
        em = lisse(6.4, 7.0, t)
        dit = 5.75 < t < 6.4
        A.pose(H, t, 0.6 * (1 - lisse(1.0, 1.5, t)), 0, g=(0.25 + 1.0 * em, -0.02, 0.35), d=(0.25 + 1.1 * em, -0.02, 0.35), cadence=6.5)
        A.visage(H, "triste", cl(t, 0.4), parle=A.bouge_levres(t) * dit, regard=(0, -0.25), vers="pleure", k=lisse(5.2, 5.7, t))
        H["tete"].rotation_euler.x = 0.12
        A.couler(lH, t, 5.6)
        A.pose(L, t, 0, 1, g=(0.75, -0.02, 0.5), d=(0.75, -0.02, 0.5)); A.assis(L)
        L["corps"].location.z += 0.27
        r_ = lisse(1.35, 1.9, t)
        parle = A.bouge_levres(t) * (1.95 < t < 2.9 or 3.4 < t < 4.2)
        A.visage(L, "triste", cl(t, 1.7), regard=(0.12, 0.35 * r_ - 0.5 * (1 - r_)), parle=parle, vers="pleure", k=lisse(3.3, 3.8, t) * (1 - lisse(6.5, 7.0, t)))
        if t > 6.75:
            A.visage(L, "sourire", cl(t, 1.7), regard=(0.12, 0.35))
        L["tete"].rotation_euler = (0.35 * (1 - r_) - 0.16 * r_, 0, 0.1 * r_)
        for c in ("g", "d"):
            L["bras_" + c].rotation_euler.x = -0.75 - 0.6 * em
        A.couler(lL, t, 3.6)
        for k, (c, te, q) in enumerate(chiens):
            te.rotation_euler.x = 0.03 * math.sin(t * 2.2 + k)
        C.placer(t)
    return anim, 0.0


def s15(d):
    """Le geant sourit et les pose par terre."""
    place.decorer((-13, -9))
    g = G.geant(bras=False)
    m = G.main_geante(19)
    H, L = lui(), lina()
    v = G.valise((0, 0, 0))
    gens = foule(40, 71, lambda x, y: abs(x) > 3.2 or (y > 7.0 and abs(x) > 1.2) or y < -8.2, porte=0.4)
    N = place.neige_qui_tombe(2600)
    F = place.feux([(-9, 30, 33, 0.9, "#ffcf6a"), (9, 34, 36, 1.6, "#ff8a9a"), (-2, 38, 41, 2.3, "#8ad0ff"), (12, 30, 28, 2.8, "#b8f08a")])
    C = moteur.Camera([(0, (1.6, -1.5, 18.6), (0, 14, 20.6), 34, 0), (1.2, (1.4, -2.6, 18.0), (0, 12, 18.6), 29, 0), (3.1, (1.5, -9.0, 2.7), (0, 3, 4.2), 25, 0), (3.8, (1.3, -8.4, 2.4), (0, 2.6, 4.0), 26, 0)], 0.008)
    suivre(g, G.main_objs(m), H, L, v, gens, N, [f[0] for f in F])
    bpy.context.view_layer.update()
    LU = [(o, o.data.energy, o.matrix_world.translation.copy()) for o in bpy.data.objects if o.type == "LIGHT" and o.data.type != "SUN"]
    for o, _, _ in LU:
        moteur.valeur(o.data, "energy")

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t); place.eclater(F, t)
        s = lisse(0.45, 0.95, t)
        A.visage(g, "neutre", cl(t, 2.4), regard=(0, -0.6), vers="serein", k=s)
        G.bouche(g, 0)
        tete_basse(g, 0.1 + 0.16 * lisse(1.3, 2.6, t), 0.0)
        z = 15.5 - 15.05 * lisse(0.9, 3.15, t)
        y = 5.6 - 8.8 * lisse(0.9, 3.15, t)
        m["R"].location = (0, y + 5.0, z + 0.05)
        bas = lisse(0.9, 3.15, t)
        m["R"].rotation_euler = (rad(-86), 0, 0)
        m["bras"].rotation_euler = (0.1 + 0.72 * bas, 0.42 - 0.12 * bas, 0)
        G.plier(m, -0.04)
        bpy.context.view_layer.update()
        p = m["R"].matrix_world @ Vector((0, -0.66, 1.75))
        for o, e, c in LU:  # la main ne doit pas etre brulee par une lampe qu'elle frole
            o.data.energy = e * max(0.02, min(1.0, ((c - p).length / 9.0) ** 2))
        for j, dx, a, ph in ((H, -0.42, rad(10), 0), (L, 0.42, rad(-10), 2)):
            poser(j, p + Vector((dx, 0, 0)), a)
        A.pose(H, t, 0, 0, g=(0.3, 0.05, 0.4), d=(0.35, 0.3, 0.1)); A.pose(L, t, 0, 2, g=(0.35, 0.3, 0.1), d=(0.3, 0.05, 0.4))
        A.visage(H, "sourire", cl(t), regard=(0.3, 0)); A.visage(L, "joie", cl(t, 1.2), regard=(-0.3, 0.1))
        H["tete"].rotation_euler.z = 0.25; L["tete"].rotation_euler.z = -0.25
        v.location = p + Vector((1.0, 0.1, 0)); v.rotation_euler.z = 0.2
        vivre(gens, t, ("joie", "surpris", "sourire"), haut=0.1 + 0.28 * (1 - lisse(1.5, 3, t)), jette=1)
        C.placer(t)
    return anim, 0.4


def s16(d):
    """Un an apres : toute la ville fait la queue pour monter."""
    place.decorer((-13, -9))
    g = G.geant()
    ch = G.escalier(12.4, 20.0, 3.0)
    r = random.Random(81)
    file_ = [Vector(p) for p in ((3.0, 12.2, 0), (3.4, 10.4, 0), (3.2, 8.6, 0), (-3.6, 7.4, 0), (-4.0, 5.6, 0), (3.6, 4.4, 0), (4.0, 2.6, 0), (-3.4, 1.6, 0), (-3.8, -0.2, 0), (-1.2, -1.4, 0))]
    chemin = file_[::-1] + ch[1:] + [Vector((-1.2, 13.4, 20.0)), Vector((0, 14.3, 20.2))]
    L_ = [0.0]
    for a, b in zip(chemin, chemin[1:]):
        L_.append(L_[-1] + (b - a).length)

    def sur(s):
        s = max(0, min(L_[-1] - 0.01, s))
        i = next(k for k in range(len(L_) - 1) if L_[k] <= s <= L_[k + 1])
        a, b = chemin[i], chemin[i + 1]
        return a.lerp(b, (s - L_[i]) / max(1e-6, L_[i + 1] - L_[i])), b - a
    n = int(L_[-1] / 1.02)
    gens = [passant(i, r, (0, 0, 0), 0) for i in range(n)]
    for p in gens:
        if r.random() < 0.12:
            p["objet"] = porter(p, r)
    # ceux qui ont retrouve ce qu'ils aimaient
    X = [passant(300, r, (-1.35, -4.2, 0), rad(35), barbe="#8a5426", cheveux="#8a5426", coiffe="courts", tenue="veste", haut="#5a7a9a", taille=1.0, bonnet=None, echarpe=None, fin=True)]
    chn, tc, q = G.chien((-1.0, -4.75, 0), rad(-125), "#d29a5c", dort=False)
    H, L = lui((0.55, -4.0, 0), rad(-6)), lina((1.35, -3.95, 0), rad(-14))
    N = place.neige_qui_tombe(2800)
    F = place.feux([(-10, 32, 34, 0.5, "#ffcf6a"), (10, 36, 38, 1.1, "#ff8a9a"), (-3, 40, 44, 1.7, "#8ad0ff"), (13, 32, 27, 2.2, "#b8f08a"), (-13, 34, 26, 2.7, "#ffb0e0")])
    C = moteur.Camera([(0, (0.3, -9.4, 1.5), (0.1, -3.6, 1.4), 31, 0), (1.0, (0.5, -10.2, 1.9), (0.1, -2.6, 2.3), 28, 0), (2.9, (2.6, -20, 12.0), (0.2, 12, 7.5), 26, 0), (4.1, (3.0, -22, 13.4), (0.2, 13, 8.5), 26, 0)], 0.008)
    C.o.data.clip_start = 1.0
    suivre(g, gens, X, chn, tc, q, H, L, N, [f[0] for f in F])

    def anim(t):
        place.tomber(N, t); souffle_geant(g, t); place.eclater(F, t)
        A.visage(g, "serein", cl(t, 0.9), regard=(0.2 * math.sin(t), -0.5)); G.bouche(g, 0.62); tete_basse(g, 0.0)
        for i, p in enumerate(gens):
            s = (i + 0.4) * 1.02 + t * 0.55
            c, dir_ = sur(s)
            dehors = s < L_[-1] - 0.6
            poser(p, c, math.atan2(dir_.x, -dir_.y))
            p["R"].scale = (p["t"] if dehors else 0.0,) * 3
            por = "objet" in p
            A.pose(p, t, 0.38, p["ph"], g=(1.0, -0.12, 0.55) if por else (0.2, 0.05, 0.3), d=(1.0, -0.12, 0.55) if por else (0.2, 0.05, 0.3), cadence=5)
            A.visage(p, ("joie", "sourire", "serein")[i % 3], cl(t, i), regard=(0, 0.3)); p["tete"].rotation_euler.x = -0.15
        A.pose(X[0], t, 0, 0, g=(0.9, -0.1, 0.5), d=(0.9, -0.1, 0.5)); A.visage(X[0], "joie", cl(t, 0.3), regard=(0.2, -0.5)); X[0]["tete"].rotation_euler.x = 0.25
        chn.location.z = 0.05 * abs(math.sin(t * 7)); tc.rotation_euler.z = 0.2 * math.sin(t * 3); q.rotation_euler.z = 0.7 * math.sin(t * 16)
        A.pose(H, t, 0, 0, g=(0.3, 0.05, 0.4), d=(0.3, 0.3, 0.05)); A.pose(L, t, 0, 2, g=(0.3, 0.3, 0.05), d=(0.3 + 2.3 * lisse(0.2, 0.6, t) * (1 - lisse(1.6, 2.2, t)), 0.15 + 0.2 * math.sin(t * 9), 0.3))
        A.visage(H, "joie", cl(t, 1.0), regard=(0.2, 0)); A.visage(L, "joie", cl(t, 1.9), regard=(-0.1, 0))
        H["tete"].rotation_euler.z = 0.2 * math.sin(t * 1.5)
        C.placer(t)
    return anim, 0.4


if __name__ == "__main__":
    o = moteur.options()
    vider()
    a, b = PLANS[o.scene]
    n0, n1 = round(a * 30), round(b * 30)
    anim, expo = globals()[o.scene]((n1 - n0) / 30)
    moteur.rendre(o, (n1 - n0) / 30, anim, expo)
