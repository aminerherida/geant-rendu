"""Briques de base : matieres, formes arrondies, lumieres. Blender 4.5."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise

_mats, _meshes = {}, {}
MOBILE = [0]  # 0 : texture du monde ; k : texture collee a l'objet, grain x k
DETAIL = [0]  # segments en plus (geant, gros plans)


def vider():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear(); _meshes.clear()


def rgb(h):
    """'#rrggbb' -> couleur lineaire."""
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def mat(coul, rugo=0.55, metal=0.0, emis=0.0, grain=0.0, echelle=8.0, sss=0.0, coat=0.0, alpha=1.0, verre=False, var=0.0):
    """Matiere PBR ; grain = relief procedural, var = variation de teinte (usure)."""
    mob = MOBILE[0] if (grain or var) else 0
    cle = (coul, rugo, metal, emis, grain, echelle, sss, coat, alpha, verre, var, mob)
    if cle in _mats:
        return _mats[cle]
    m = bpy.data.materials.new(f"m{len(_mats)}")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    c = rgb(coul)
    p.inputs["Base Color"].default_value = c
    p.inputs["Roughness"].default_value = rugo
    p.inputs["Metallic"].default_value = metal
    p.inputs["Coat Weight"].default_value = coat
    if emis:
        p.inputs["Emission Color"].default_value = c
        p.inputs["Emission Strength"].default_value = emis
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Scale"].default_value = 0.08
    if verre:
        # verre mince : laisse passer la lumiere et garde les reflets
        out = nt.nodes["Material Output"]
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Roughness"].default_value = 0.03
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs["Fac"].default_value = 0.09
        tr.inputs["Color"].default_value = c
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(gl.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    if grain or var:
        tc = nt.nodes.new("ShaderNodeTexCoord" if mob else "ShaderNodeNewGeometry")
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = echelle * (mob or 1)
        n.inputs["Detail"].default_value = 6
        nt.links.new(tc.outputs["Object" if mob else "Position"], n.inputs["Vector"])
        if grain:
            b = nt.nodes.new("ShaderNodeBump")
            b.inputs["Strength"].default_value = grain
            b.inputs["Distance"].default_value = 0.05
            nt.links.new(n.outputs["Fac"], b.inputs["Height"])
            nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
        if var:
            r = nt.nodes.new("ShaderNodeValToRGB")
            r.color_ramp.elements[0].position = 0.35
            r.color_ramp.elements[0].color = tuple(x * (1 - var) for x in c[:3]) + (1,)
            r.color_ramp.elements[1].position = 0.7
            r.color_ramp.elements[1].color = c
            nt.links.new(n.outputs["Fac"], r.inputs["Fac"])
            nt.links.new(r.outputs["Color"], p.inputs["Base Color"])
    _mats[cle] = m
    return m


def lier(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o


def vide(nom="e", loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(nom, None)
    o.location = loc
    return lier(o, parent)


def _objet(me, m, loc, rot, parent, echelle=(1, 1, 1)):
    o = bpy.data.objects.new("o", me)
    o.location, o.rotation_euler, o.scale = loc, rot, echelle
    lier(o, parent)
    if m:
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = m
    return o


def _mesh(cle, construire, lisse=True):
    if cle not in _meshes:
        bm = bmesh.new()
        construire(bm)
        me = bpy.data.meshes.new(str(cle[0]))
        bm.to_mesh(me); bm.free()
        me.materials.append(None)
        if lisse:
            me.shade_smooth()
            me.set_sharp_from_angle(angle=math.radians(40))
        _meshes[cle] = me
    return _meshes[cle]


def boite(dim, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, r=0.03, seg=3, haut=1.0):
    """Boite aux aretes arrondies ; haut = largeur du dessus / largeur du bas."""
    r = min(r, min(dim) * 0.48)
    seg += DETAIL[0]
    cle = ("boite", tuple(round(d, 4) for d in dim), round(r, 4), seg, haut)

    def c(bm):
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            k = haut if v.co.z > 0 else 1.0
            v.co = Vector((v.co.x * dim[0] * k, v.co.y * dim[1] * k, v.co.z * dim[2]))
        if r > 0:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=0.5, affect="EDGES")
    return _objet(_mesh(cle, c), m, loc, rot, parent)


def boule(ray, m, loc=(0, 0, 0), parent=None, echelle=(1, 1, 1), rot=(0, 0, 0), sub=3):
    sub = min(5, sub + (1 if DETAIL[0] else 0))
    cle = ("boule", round(ray, 4), sub)
    return _objet(_mesh(cle, lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=ray)),
                  m, loc, rot, parent, echelle)


def cyl(ray, long, m, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, seg=24, r2=None, bouts=True):
    r2 = ray if r2 is None else r2
    seg += DETAIL[0] * 4
    cle = ("cyl", round(ray, 4), round(long, 4), seg, round(r2, 4), bouts)
    return _objet(_mesh(cle, lambda bm: bmesh.ops.create_cone(bm, cap_ends=bouts, segments=seg, radius1=ray, radius2=r2, depth=long)),
                  m, loc, rot, parent)


def tube(points, ray, m, parent=None):
    """Tuyau / cable / arceau passant par les points."""
    cu = bpy.data.curves.new("t", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = ray, 3
    s = cu.splines.new("POLY")
    s.points.add(len(points) - 1)
    for i, p in enumerate(points):
        s.points[i].co = (*p, 1)
    cu.materials.append(m)
    o = bpy.data.objects.new("t", cu)
    return lier(o, parent)


def lumiere(genre, loc, coul, watts, parent=None, rot=(0, 0, 0), taille=0.1, spot=None):
    l = bpy.data.lights.new("l", genre)
    l.color, l.energy = rgb(coul)[:3], watts
    if genre == "AREA":
        l.size = taille
    elif genre == "SUN":
        l.angle = math.radians(taille)
    else:
        l.shadow_soft_size = taille
    if spot:
        l.spot_size, l.spot_blend = math.radians(spot), 0.6
    o = bpy.data.objects.new("l", l)
    o.location, o.rotation_euler = loc, rot
    return lier(o, parent)


def meches(cle, liste, m, parent=None, loc=(0, 0, 0), cotes=8):
    """Un seul maillage fait de meches effilees : liste de (points, rayons, aplatissement)."""
    def c(bm):
        for pts, ray, plat in liste:
            pts = [Vector(p) for p in pts]
            anneaux, ref = [], None
            for i, p in enumerate(pts):
                d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
                if ref is None:
                    ref = d.cross(Vector((0, 0, 1)))
                    if ref.length < 0.05:
                        ref = d.cross(Vector((0, 1, 0)))
                u = (ref - d * ref.dot(d)).normalized()
                ref = u
                v = d.cross(u)
                r = ray[i]
                if r < 1e-4:
                    anneaux.append([bm.verts.new(p)])
                else:
                    anneaux.append([bm.verts.new(p + u * math.cos(a) * r + v * math.sin(a) * r * plat)
                                    for a in (k / cotes * math.tau for k in range(cotes))])
            for a, b in zip(anneaux, anneaux[1:]):
                for k in range(cotes):
                    q = [a[k % len(a)], a[(k + 1) % len(a)], b[(k + 1) % len(b)], b[k % len(b)]]
                    q = list(dict.fromkeys(q))
                    if len(q) > 2:
                        bm.faces.new(q)
            if len(anneaux[0]) > 1:
                bm.faces.new(anneaux[0][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _objet(_mesh(("meche", cle), c), m, loc, (0, 0, 0), parent)


def texte(t, m, loc, rot=(0, 0, 0), taille=1.0, ep=0.03, parent=None):
    cu = bpy.data.curves.new("txt", "FONT")
    cu.body, cu.size, cu.extrude, cu.bevel_depth = t, taille, ep, ep * 0.35
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(m)
    o = bpy.data.objects.new("txt", cu)
    o.location, o.rotation_euler = loc, rot
    return lier(o, parent)


def monde(o, p=(0, 0, 0)):
    bpy.context.view_layer.update()
    return o.matrix_world @ Vector(p)
