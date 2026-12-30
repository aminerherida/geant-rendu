"""Moteur v2 : enregistrement rapide des mouvements, camera continue, rendu Cycles."""
import bpy, math, sys, argparse, os, time
import numpy as np
from mathutils import Vector, Matrix, noise
from base import *

FPS = 30
_suivis, _valeurs = [], []


def options():
    a = argparse.ArgumentParser()
    a.add_argument("--sortie", default="rendus")
    a.add_argument("--images", default="")
    a.add_argument("--plage", default="")
    a.add_argument("--largeur", type=int, default=720)
    a.add_argument("--samples", type=int, default=40)
    a.add_argument("--scene", default="s1")
    return a.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])


def suivre(*objs):
    """Objets dont la position change ; accepte listes et personnages."""
    for o in objs:
        if isinstance(o, (list, tuple)):
            suivre(*o)
        elif isinstance(o, dict):
            import acteurs
            suivre(*acteurs.os_(o))
        elif o not in _suivis:
            _suivis.append(o)


def valeur(bloc, chemin):
    _valeurs.append((bloc, chemin))


def lisse(a, b, t):
    u = max(0.0, min(1.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


def ressort(a, t, f=9.0, am=5.0):
    """0 -> 1 avec un leger depassement."""
    u = t - a
    return 0.0 if u <= 0 else 1 - math.exp(-am * u) * math.cos(f * u)


def hermite(cles, t):
    if t <= cles[0][0]:
        return Vector(cles[0][1])
    if t >= cles[-1][0]:
        return Vector(cles[-1][1])
    i = next(k for k in range(len(cles) - 1) if cles[k][0] <= t <= cles[k + 1][0])
    (t0, p0), (t1, p1) = cles[i], cles[i + 1]
    p0, p1, d = Vector(p0), Vector(p1), t1 - t0

    def pente(k):
        if k in (0, len(cles) - 1):
            return Vector((0, 0, 0))
        # pente limitee : pas de depassement entre deux arrets
        a, b, c = (Vector(cles[q][1]) for q in (k - 1, k, k + 1))
        da, db = (b - a) / (cles[k][0] - cles[k - 1][0]), (c - b) / (cles[k + 1][0] - cles[k][0])
        return Vector([0 if x * y <= 0 else 2 * x * y / (x + y) for x, y in zip(da, db)])
    u = (t - t0) / d
    u2, u3 = u * u, u * u * u
    return p0 * (2 * u3 - 3 * u2 + 1) + pente(i) * d * (u3 - 2 * u2 + u) + p1 * (3 * u2 - 2 * u3) + pente(i + 1) * d * (u3 - u2)


class Camera:
    """cles : (temps, position, cible, focale, roulis, [distance de nettete])."""

    def __init__(self, cles, tremble=0.006, ouverture=2.8):
        self.p = [(c[0], c[1]) for c in cles]
        self.c = [(c[0], c[2]) for c in cles]
        self.f = [(c[0], (c[3], c[4], c[5] if len(c) > 5 else (Vector(c[2]) - Vector(c[1])).length)) for c in cles]
        self.k = tremble
        cam = bpy.data.cameras.new("cam")
        cam.sensor_fit, cam.sensor_height = "VERTICAL", 36
        cam.clip_start, cam.clip_end = 0.03, 3000
        cam.dof.use_dof, cam.dof.aperture_fstop = True, ouverture
        self.o = lier(bpy.data.objects.new("cam", cam))
        self.o.rotation_mode = "QUATERNION"
        bpy.context.scene.camera = self.o
        suivre(self.o)
        valeur(cam, "lens")
        valeur(cam.dof, "focus_distance")

    def placer(self, t, dp=(0, 0, 0), dc=(0, 0, 0)):
        p, c, f = hermite(self.p, t) + Vector(dp), hermite(self.c, t) + Vector(dc), hermite(self.f, t)
        n = lambda a, b: noise.noise(Vector((t * a, b, 0.5)))
        p += Vector((n(1.1, 0), n(0.9, 7), n(1.3, 3))) * self.k
        q = (c - p).to_track_quat("-Z", "Y") @ Matrix.Rotation(math.radians(f.y + n(0.8, 11) * self.k * 25), 4, "Z").to_quaternion()
        self.o.location, self.o.rotation_quaternion = p, q
        self.o.data.lens, self.o.data.dof.focus_distance = f.x, max(0.1, f.z)


def etirer(o, a, b):
    """Place un cylindre de longueur 1 (axe Z) entre deux points."""
    a, b = Vector(a), Vector(b)
    o.rotation_mode = "QUATERNION"
    o.location, o.rotation_quaternion = (a + b) / 2, (b - a).to_track_quat("Z", "Y")
    o.scale.z = max(0.01, (b - a).length)


def _ecrire(bloc, chemin, idx, images, vals):
    ad = bloc.id_data if hasattr(bloc, "id_data") and bloc.id_data else bloc
    if bloc is not ad:
        chemin = bloc.path_from_id() + "." + chemin
    if not ad.animation_data:
        ad.animation_data_create()
    if not ad.animation_data.action:
        ad.animation_data.action = bpy.data.actions.new("a")
    fc = ad.animation_data.action.fcurves.new(chemin, index=idx) if idx >= 0 else ad.animation_data.action.fcurves.new(chemin)
    da = ad.animation_data
    if da.action_slot is None:
        da.action_slot = da.action.slots[0]
    fc.keyframe_points.add(len(images))
    fc.keyframe_points.foreach_set("co", np.column_stack((images, vals)).ravel())
    fc.keyframe_points.foreach_set("interpolation", [1] * len(images))
    fc.update()


def enregistrer(images, animer):
    O = [(o, "rotation_quaternion" if o.rotation_mode == "QUATERNION" else "rotation_euler") for o in _suivis]
    D = np.zeros((len(images), len(O), 10))
    V = np.zeros((len(images), len(_valeurs)))
    for i, im in enumerate(images):
        animer(im / FPS)
        for k, (o, r) in enumerate(O):
            q = tuple(getattr(o, r))
            if len(q) == 4 and i and np.dot(D[i - 1, k, 3:7], q) < 0:
                q = tuple(-x for x in q)
            D[i, k, :3], D[i, k, 3:3 + len(q)], D[i, k, 7:] = o.location, q, o.scale
        for k, (b, c) in enumerate(_valeurs):
            V[i, k] = getattr(b, c)
    for k, (o, r) in enumerate(O):
        for ch, base_, n in (("location", 0, 3), (r, 3, 4 if "quat" in r else 3), ("scale", 7, 3)):
            for q in range(n):
                v = D[:, k, base_ + q]
                if np.ptp(v) > 1e-6:
                    _ecrire(o, ch, q, images, v)
    for k, (b, c) in enumerate(_valeurs):
        if np.ptp(V[:, k]) > 1e-6:
            _ecrire(b, c, -1, images, V[:, k])


def reglages(o, expo=0.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.samples, cy.use_adaptive_sampling, cy.adaptive_threshold, cy.adaptive_min_samples = o.samples, True, 0.04, 12
    cy.use_denoising, cy.denoiser, cy.denoising_input_passes = True, "OPENIMAGEDENOISE", "RGB_ALBEDO_NORMAL"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transparent_max_bounces, cy.transmission_bounces = 4, 2, 2, 10, 2
    cy.sample_clamp_indirect, cy.sample_clamp_direct = 4.0, 20.0
    cy.caustics_reflective = cy.caustics_refractive = False
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for genre in ("OPTIX", "CUDA"):
            prefs.compute_device_type = genre
            prefs.get_devices()
            if [d for d in prefs.devices if d.type == genre]:
                for d in prefs.devices:
                    d.use = d.type == genre
                cy.device = "GPU"
                print("GPU", genre, flush=True)
                break
    except Exception as e:
        print("CPU", e)
    r = sc.render
    r.resolution_x, r.resolution_y, r.fps = o.largeur, o.largeur * 16 // 9, FPS
    r.use_motion_blur, r.motion_blur_shutter = True, 0.45
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    sc.view_settings.view_transform, sc.view_settings.look = "AgX", "AgX - Medium High Contrast"
    sc.view_settings.exposure = expo
    sc.use_nodes = True
    nt = sc.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    rl, gl, le, out = N("CompositorNodeRLayers"), N("CompositorNodeGlare"), N("CompositorNodeLensdist"), N("CompositorNodeComposite")
    gl.glare_type, gl.quality = "BLOOM", "HIGH"
    for nom, v in (("Threshold", 1.4), ("Strength", 0.32), ("Size", 0.5)):
        if nom in gl.inputs:
            gl.inputs[nom].default_value = v
    le.inputs["Dispersion"].default_value = 0.006
    le.use_fit = True
    L(rl.outputs["Image"], gl.inputs["Image"]); L(gl.outputs["Image"], le.inputs["Image"]); L(le.outputs[0], out.inputs["Image"])


def rendre(o, duree, animer, expo=0.0):
    sc = bpy.context.scene
    n = int(round(duree * FPS))
    if o.images:
        liste = [int(x) for x in o.images.split(",")]
        cles = sorted({k for x in liste for k in (x - 1, x, x + 1)})
    else:
        a, b = (int(x) for x in o.plage.split(":")) if o.plage else (0, n)
        liste = list(range(a, min(b, n)))
        cles = list(range(a - 1, min(b, n) + 1))
    t0 = time.time()
    enregistrer(cles, animer)
    sc.frame_start, sc.frame_end = -2, n + 2
    reglages(o, expo)
    print(f"PRET objets={len(bpy.data.objects)} cles en {time.time() - t0:.0f} s", flush=True)
    os.makedirs(o.sortie, exist_ok=True)
    for img in liste:
        t0 = time.time()
        sc.frame_set(img)
        sc.render.filepath = os.path.join(os.path.abspath(o.sortie), f"{o.scene}_{img:05d}.png")
        bpy.ops.render.render(write_still=True)
        print(f"IMAGE {o.scene} {img} en {time.time() - t0:.1f} s", flush=True)
