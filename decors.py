"""Decors : ciel, neige, ville, train, interieur de wagon.
X = cote, Y = sens du train, Z = haut. Plancher des wagons a z = 1.0."""
import math, random
from mathutils import noise, Vector
from base import *

SOL = 1.0          # plancher
L2, HAUT = 2.0, 3.0  # demi-largeur et hauteur des murs


def ciel(haut="#5d80a8", bas="#d7e2ec", nuage="#f2f4f8", force=0.85):
    w = bpy.data.worlds.new("ciel")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    N = nt.nodes
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    r = N.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position, r.color_ramp.elements[0].color = 0.0, rgb(bas)
    r.color_ramp.elements[1].position, r.color_ramp.elements[1].color = 0.45, rgb(haut)
    nt.links.new(sep.outputs["Z"], r.inputs["Fac"])
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 3.5)
    nt.links.new(tc.outputs["Generated"], mp.inputs[0])
    n = N.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Roughness"].default_value = 2.2, 9, 0.62
    nt.links.new(mp.outputs[0], n.inputs["Vector"])
    rn = N.new("ShaderNodeMapRange")
    rn.inputs["From Min"].default_value, rn.inputs["From Max"].default_value = 0.46, 0.7
    nt.links.new(n.outputs["Fac"], rn.inputs["Value"])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(rn.outputs[0], mix.inputs["Factor"])
    nt.links.new(r.outputs["Color"], mix.inputs["A"])
    mix.inputs["B"].default_value = rgb(nuage)
    bg = N["Background"]
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = force


def relief(x, y):
    d = max(0.0, abs(x) - 5.0)
    k = min(1.0, d / 14.0)
    bosses = noise.noise(Vector((x * 0.55, y * 0.3, 7))) * 0.16 * min(1.0, max(0.0, abs(x) - 2.2))
    return -0.45 + bosses + k * (noise.noise(Vector((x * 0.035, y * 0.035, 0))) * 2.8 + noise.noise(Vector((x * 0.17, y * 0.17, 3))) * 0.45 + 0.6)


def neige():
    nx, ny = 220, 280
    def ax(i, n, lim):  # plus fin pres de la voie
        u = i / n * 2 - 1
        return lim * (u * 0.25 + u ** 3 * 0.75)
    verts = []
    for j in range(ny + 1):
        y = ax(j, ny, 420) + 60
        for i in range(nx + 1):
            x = ax(i, nx, 300)
            verts.append((x, y, relief(x, y)))
    faces = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
             for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new("neige")
    me.from_pydata(verts, [], faces)
    me.shade_smooth()
    me.materials.append(mat("#e9eef6", 0.62, grain=0.5, echelle=2.5, var=0.06, sss=0.15))
    lier(bpy.data.objects.new("neige", me))
    # rails et traverses
    acier = mat("#3a3d44", 0.35, 0.9)
    bois = mat("#4a3424", 0.85, grain=0.6, echelle=6, var=0.4)
    for s in (-1, 1):
        boite((0.12, 700, 0.16), acier, (s * 1.25, 60, -0.3), r=0.02)
    for k in range(-90, 190):
        boite((3.6, 0.34, 0.14), bois, (0, k * 1.1, -0.42), r=0.03)


def ville(graine=4):
    g = random.Random(graine)
    beton = [mat(c, 0.7, var=0.2, echelle=0.5) for c in ("#5c6878", "#77808c", "#4d5766")]
    vitre = mat("#233246", 0.1, 0.6)
    chaud = mat("#ffc36b", 0.4, emis=4.0)
    neige_t = mat("#eef2f8", 0.6, grain=0.4, echelle=1.5)
    for k in range(70):
        s = g.choice((-1, 1))
        x, y = s * g.uniform(28, 190), g.uniform(-150, 330)
        lx, ly, h = g.uniform(7, 14), g.uniform(7, 14), g.uniform(10, 52)
        boite((lx, ly, h), g.choice(beton), (x, y, h / 2 - 1), r=0.25, seg=2)
        boite((lx + 0.7, ly + 0.7, 1.4), neige_t, (x, y, h - 0.6), r=0.65, seg=4)
        for z in range(3, int(h) - 2, 3):
            boite((lx * 0.86, 0.12, 1.3), vitre, (x, y - ly / 2, z), r=0)
            boite((0.12, ly * 0.86, 1.3), vitre, (x - s * lx / 2, y, z), r=0)
            if g.random() < 0.18:
                boite((1.1, 0.14, 1.1), chaud, (x + g.uniform(-0.3, 0.3) * lx, y - ly / 2 - 0.02, z), r=0)
    # poteaux et fils
    noir = mat("#23262c", 0.6)
    pts = []
    for k in range(-8, 16):
        y = k * 22.0
        cyl(0.16, 9, noir, (-7.5, y, 4.0), seg=10)
        boite((1.8, 0.14, 0.14), noir, (-7.5, y, 8.1), r=0.02)
        pts.append(y)
    for dx in (-0.8, 0.8):
        p = []
        for y in pts[:-1]:
            for i in range(6):
                u = i / 6
                p.append((-7.5 + dx, y + u * 22, 8.2 - math.sin(u * math.pi) * 0.6))
        tube(p, 0.025, noir)


def _bogie(y, parent):
    fer = mat("#1d1f25", 0.45, 0.85)
    boite((2.5, 3.0, 0.3), fer, (0, y, 0.38), parent=parent, r=0.06)
    for dy in (-0.95, 0.95):
        for s in (-1, 1):
            cyl(0.48, 0.2, fer, (s * 1.25, y + dy, 0.26), (0, math.pi / 2, 0), parent, seg=28)
            cyl(0.16, 0.26, mat("#8d744a", 0.35, 1.0), (s * 1.27, y + dy, 0.26), (0, math.pi / 2, 0), parent, seg=12)


def coque(y0, L, parent=None, fenetres=True):
    """Carrosserie d'un wagon avec de grandes baies sur les deux cotes."""
    vert = mat("#15352f", 0.32, 0.55, var=0.35, echelle=1.2, grain=0.08)
    toit = mat("#14171c", 0.4, 0.6, var=0.3, echelle=1.5)
    or_ = mat("#b98a3e", 0.28, 1.0)
    neige_t = mat("#e9eef6", 0.6, grain=0.6, echelle=4)
    cy = y0 + L / 2
    boite((4.3, L, 0.35), toit, (0, cy, SOL - 0.2), parent=parent, r=0.05)
    n = max(1, int(L // 3.2))
    pas = L / n
    for s in (-1, 1):
        x = s * 2.08
        boite((0.16, L, 0.95), vert, (x, cy, SOL + 0.45), parent=parent, r=0.03)
        boite((0.16, L, 0.55), vert, (x, cy, SOL + 2.72), parent=parent, r=0.03)
        for z in (SOL + 0.96, SOL + 2.43):
            boite((0.21, L, 0.07), or_, (x, cy, z), parent=parent, r=0.015)
        for i in range(n + 1):
            y = y0 + i * pas
            boite((0.19, 0.5, 1.5), vert, (x, min(max(y, y0 + 0.25), y0 + L - 0.25), SOL + 1.7), parent=parent, r=0.04)
        for i in range(n):
            y = y0 + (i + 0.5) * pas
            for dy in (-pas / 2 + 0.3, 0, pas / 2 - 0.3):
                boite((0.2, 0.06, 1.45), or_, (x, y + dy, SOL + 1.7), parent=parent, r=0.012)
            boite((0.03, pas - 0.55, 1.42), mat("#cfe0e8", 0.0, verre=True), (x - s * 0.02, y, SOL + 1.7), parent=parent, r=0)
    # toit bombe
    for i in range(9):
        a = math.radians(-64 + i * 16)
        boite((0.62, L - 0.15, 0.12), toit, (math.sin(a) * 2.35, cy, SOL + 1.95 + math.cos(a) * 1.45), (0, a, 0), parent, r=0.03)
    g = random.Random(int(y0 * 7) % 997)
    nx, ny = 14, int(L * 5)
    vs, fs = [], []
    for j in range(ny + 1):
        y = y0 + 0.15 + (L - 0.3) * j / ny
        for i in range(nx + 1):
            u = i / nx * 2 - 1
            bord = 0.85 + 0.45 * noise.noise(Vector((y * 0.9, u * 2, 1)))
            x = u * bord * 1.25
            ep = max(0.0, 1 - u * u) ** 0.5 * (0.16 + 0.13 * noise.noise(Vector((x * 1.8, y * 1.1, 0))))
            vs.append((x, y, SOL + 1.95 + math.cos(x / 2.35) * 1.45 + 0.04 + max(0.0, ep)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new("manteau")
    me.from_pydata(vs, [], fs)
    me.shade_smooth()
    me.materials.append(neige_t)
    lier(bpy.data.objects.new("manteau", me), parent)
    for i in range(int(L // 1.6)):
        tube([(math.sin(math.radians(a)) * 2.42, y0 + 0.8 + i * 1.6, SOL + 1.95 + math.cos(math.radians(a)) * 1.52)
              for a in range(-70, 71, 14)], 0.03, or_, parent)
    _bogie(y0 + 2.4, parent); _bogie(y0 + L - 2.4, parent)


def wagon_dore(y0, L, parent=None, genre=0, graine=0):
    """Wagon eclaire vu par les baies : serre, salon ou dortoir."""
    g = random.Random(graine)
    coque(y0, L, parent)
    murs = ["#d9c9a0", "#8c2f2a", "#2f5a66"][genre]
    boite((3.9, L - 0.4, 0.06), mat("#7a4a2a", 0.3, grain=0.2), (0, y0 + L / 2, SOL + 0.02), parent=parent, r=0)
    boite((3.6, L - 0.4, 0.08), mat(murs, 0.8), (0, y0 + L / 2, SOL + 2.95), parent=parent, r=0)
    for y in (y0 + 0.15, y0 + L - 0.15):
        boite((4.0, 0.14, 2.9), mat(murs, 0.7), (0, y, SOL + 1.45), parent=parent, r=0.02)
    n = int(L // 3)
    for i in range(n):
        y = y0 + (i + 0.5) * L / n
        boule(0.2, mat("#ffd08a", 0.5, emis=14), (0, y, SOL + 2.6), parent)
        lumiere("POINT", (0, y, SOL + 2.35), "#ffc57a", 90, parent, taille=0.25)
        if genre == 0:
            boite((1.1, 2.2, 0.55), mat("#6a4a30", 0.7), (0, y, SOL + 0.28), parent=parent)
            for k in range(38):
                boule(g.uniform(0.1, 0.3), mat(g.choice(("#3f7d35", "#5a9c3e", "#2e6a3a")), 0.6),
                      (g.uniform(-0.6, 0.6), y + g.uniform(-1.1, 1.1), SOL + 0.6 + g.random() * 0.8), parent, sub=2)
        else:
            for s in (-1, 1):
                boite((0.8, 0.8, 0.06), mat("#f1e7d4", 0.5), (s * 1.1, y, SOL + 0.8), parent=parent, r=0.02)
                cyl(0.07, 0.8, mat("#3a2418", 0.5), (s * 1.1, y, SOL + 0.4), parent=parent, seg=10)
                for dy in (-0.7, 0.7):
                    boite((0.55, 0.14, 0.9), mat("#a8302c", 0.7, grain=0.3, echelle=30), (s * 1.1, y + dy, SOL + 0.65), parent=parent, r=0.06)


def locomotive(y0, parent=None):
    noir = mat("#15161b", 0.35, 0.75, var=0.5, echelle=2.0, grain=0.15)
    cuivre = mat("#b0623a", 0.3, 1.0, var=0.4, echelle=3)
    boite((3.9, 11, 2.0), noir, (0, y0 + 5.5, SOL + 0.9), parent=parent, r=0.25)
    cyl(1.55, 8, noir, (0, y0 + 9, SOL + 2.2), (math.pi / 2, 0, 0), parent, seg=40)
    for k in range(5):
        cyl(1.6, 0.14, cuivre, (0, y0 + 5.6 + k * 1.7, SOL + 2.2), (math.pi / 2, 0, 0), parent, seg=40)
    cyl(1.0, 0.2, cuivre, (0, y0 + 13.1, SOL + 2.2), (math.pi / 2, 0, 0), parent)
    cyl(0.4, 1.3, noir, (0, y0 + 10.5, SOL + 4.1), parent=parent, r2=0.55)
    for x, z in ((-1.2, 3.5), (1.2, 3.5), (0, 3.9)):
        boule(0.24, mat("#fff1c8", 0.4, emis=40), (x, y0 + 13.0, SOL + z - 0.6), parent)
    boite((4.4, 2.6, 1.0), noir, (0, y0 + 12.6, 0.25), (math.radians(28), 0, 0), parent, r=0.08)
    _bogie(y0 + 2.4, parent); _bogie(y0 + 8.6, parent)


def train(parent):
    y = 0.4
    for i in range(7):
        wagon_dore(y, 13.0, parent, genre=i % 3, graine=i)
        boite((2.0, 0.6, 2.3), mat("#0c0d10", 0.9), (0, y + 13.3, SOL + 1.2), parent=parent, r=0.1)
        y += 13.6
    locomotive(y, parent)


# ---------- interieur du dernier wagon (y de -16 a 0) ----------
def porte(y, parent=None, neon="#ff4a3c"):
    fer = mat("#23262d", 0.4, 0.85, var=0.5, echelle=2.5, grain=0.2)
    rivet = mat("#6a5a40", 0.35, 1.0)
    n = mat(neon, 0.4, emis=9)
    for s in (-1, 1):
        boite((1.0, 0.22, 3.0), fer, (s * 1.5, y, SOL + 1.5), parent=parent, r=0.03)
        boite((0.05, 0.3, 2.45), n, (s * 0.99, y, SOL + 1.22), parent=parent, r=0.012)
    boite((2.1, 0.22, 0.6), fer, (0, y, SOL + 2.75), parent=parent, r=0.03)
    boite((2.0, 0.3, 0.05), n, (0, y, SOL + 2.46), parent=parent, r=0.012)
    battants = []
    for s in (-1, 1):
        b = vide("battant", (s * 0.49, y, SOL + 1.22), parent)
        boite((0.97, 0.12, 2.44), fer, (0, 0, 0), parent=b, r=0.025)
        for z in (-0.85, 0, 0.85):
            boite((0.8, 0.16, 0.09), fer, (0, 0, z), parent=b, r=0.03)
            for dx in (-0.36, 0.36):
                boule(0.03, rivet, (dx, -0.09, z), b, sub=2)
        battants.append((b, s))
    return battants


def interieur(y0=-16.0, L=16.4, graine=9):
    """Wagon des oublies : couchettes, linge, ampoules, tuyaux."""
    g = random.Random(graine)
    coque(y0, L)
    cy = y0 + L / 2
    bois = mat("#4d3020", 0.55, grain=0.5, echelle=7, var=0.5)
    mur = mat("#3b2b1f", 0.8, grain=0.6, echelle=5, var=0.45)
    fer = mat("#2b2c31", 0.45, 0.8, var=0.4, echelle=3)
    k = 0
    x = -1.8
    while x < 1.85:  # plancher a lattes
        boite((0.37, L, 0.06), mat(("#3d281a", "#4a3120", "#352317")[k % 3], 0.38, grain=0.35, echelle=9, var=0.35),
              (x, cy, SOL + 0.0), parent=None, r=0.012)
        x += 0.39; k += 1
    for s in (-1, 1):  # parois opaques
        boite((0.06, L, 2.4), mur, (s * 1.97, cy, SOL + 1.2), r=0.01)
    for i in range(10):  # voute interieure + arceaux
        a = math.radians(-63 + i * 14)
        boite((0.52, L, 0.06), mur, (math.sin(a) * 2.2, cy, SOL + 1.9 + math.cos(a) * 1.35), (0, a, 0), r=0.01)
    for i in range(8):
        y = y0 + 0.5 + i * 2.2
        tube([(math.sin(math.radians(a)) * 2.12, y, SOL + 1.9 + math.cos(math.radians(a)) * 1.28) for a in range(-66, 67, 11)], 0.055, fer)
        for s in (-1, 1):
            boite((0.14, 0.14, 2.45), fer, (s * 1.9, y, SOL + 1.22), r=0.03)
    for x_, z_, r_ in ((-1.75, 2.55, 0.06), (-1.6, 2.72, 0.035), (1.72, 2.6, 0.08)):
        tube([(x_, y0, SOL + z_), (x_, y0 + L, SOL + z_)], r_, mat("#8a5a34", 0.35, 1.0, var=0.5, echelle=2))
    couv = ("#6d5138", "#4f5b52", "#7a3a30", "#8a7a58")
    for i in range(6):  # couchettes
        y = y0 + 1.6 + i * 2.2
        for s in (-1, 1):
            for z in (0.55, 1.6):
                boite((0.7, 1.75, 0.08), bois, (s * 1.6, y, SOL + z), r=0.015)
                boite((0.62, 1.6, 0.13), mat(g.choice(couv), 0.95, grain=0.9, echelle=14), (s * 1.62, y, SOL + z + 0.1), r=0.055)
                boite((0.5, 0.34, 0.14), mat("#c9bca4", 0.95, grain=0.8, echelle=20), (s * 1.62, y + 0.6, SOL + z + 0.21), r=0.065)
            for dy in (-0.85, 0.85):
                boite((0.07, 0.07, 2.1), bois, (s * 1.27, y + dy, SOL + 1.05), r=0.012)
    for i in range(12):  # caisses, tonneaux, lanternes
        s = g.choice((-1, 1)); y = y0 + g.uniform(1, L - 1)
        if g.random() < 0.5:
            boite((0.34, 0.34, 0.34), bois, (s * 1.55, y, SOL + 0.2), (0, 0, g.random()), r=0.02)
        else:
            cyl(0.17, 0.42, bois, (s * 1.55, y, SOL + 0.23))
            for z in (0.1, 0.36):
                cyl(0.178, 0.04, fer, (s * 1.55, y, SOL + z))
    for i in range(5):  # linge suspendu
        y = y0 + 2.6 + i * 2.7
        tube([(-1.9, y, SOL + 2.62), (0, y, SOL + 2.5), (1.9, y, SOL + 2.62)], 0.008, fer)
        for x_ in (-1.15, -0.65, 0.7, 1.2):
            boite((g.uniform(0.28, 0.42), 0.025, g.uniform(0.3, 0.55)), mat(g.choice(couv), 0.95, grain=0.7, echelle=30),
                  (x_, y, SOL + 2.28), (g.uniform(-0.1, 0.1), g.uniform(-0.06, 0.06), 0), r=0.008)
    for i in range(4):  # ampoules
        y = y0 + 1.8 + i * 4.0
        tube([(0, y, SOL + 3.15), (0, y, SOL + 2.72)], 0.008, fer)
        cyl(0.05, 0.08, fer, (0, y, SOL + 2.74), seg=10)
        boule(0.09, mat("#ffd9a0", 0.3, emis=30), (0, y, SOL + 2.65), echelle=(1, 1, 1.25))
        lumiere("POINT", (0, y, SOL + 2.45), "#ffc27d", 120, taille=0.25)
    for y in (y0 + 3.0, y0 + 7.5, y0 + 12.0):
        lumiere("AREA", (0, y - 1.8, SOL + 2.55), "#ffe3c4", 28, rot=(math.radians(48), 0, 0), taille=1.6)
    # contre-jour froid au fond + liseres neon au sol
    lumiere("AREA", (0, -0.9, SOL + 2.3), "#7fb4ff", 45, rot=(math.radians(-70), 0, 0), taille=1.4)
    for s in (-1, 1):
        boite((0.03, L - 0.4, 0.03), mat("#ff5a3a", 0.4, emis=5), (s * 1.22, cy, SOL + 0.045), r=0.006)
    porte(y0 + L - 0.35, neon="#58e08a")           # porte du fond
    return porte(y0 + 0.1, neon="#ff4a3c")          # porte d'entree (s'ouvre)


def flocons(n=2600, graine=2):
    g = random.Random(graine)
    blanc = mat("#ffffff", 0.6, emis=0.35)
    R = vide("flocons")
    for i in range(n):
        x = g.uniform(-24, 24)
        y = g.uniform(-60, 70)
        z = g.uniform(0.1, 20)
        if abs(x) < 2.6 and z < 4.8:
            continue
        boule(g.uniform(0.012, 0.035), blanc, (x, y, z), R, sub=1)
    return R
