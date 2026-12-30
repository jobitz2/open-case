"""Shared modelling helpers for build_pc.py and build_laptop.py.
Units: 1 = 10 cm. Blender axes: front = -Y, up = Z. Exported as glTF (Y up, front = +Z)."""
import bpy, bmesh, math, sys, os
from mathutils import Vector as V, Matrix
ROOT = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------- materials ----------
MATS = {}
def mat(n):
    if n in MATS: return MATS[n]
    c, me, ro = {
        'alu': ('A9AEB2', .75, .42), 'cast': ('7E8488', .6, .6), 'iron': ('4A4E52', .6, .62), 'steel': ('C3C8CC', .95, .25),
        'dark': ('26292C', .3, .55), 'plastic': ('1D2023', 0, .5), 'rubber': ('141516', 0, .85), 'copper': ('B8693A', .9, .35),
        'red': ('B3261E', .1, .4), 'blue': ('2B5C9E', .1, .45), 'yellow': ('D9A51E', .1, .45), 'white': ('D8DAD6', 0, .5),
        'rust': ('7B5F50', .7, .55), 'heat': ('8F8478', .85, .4), 'green': ('2F7D5B', .1, .5), 'black': ('0D0E0F', .1, .35),
        'ceramic': ('EDEAE2', 0, .3), 'gold': ('B99B52', .8, .4), 'coolant': ('C9D4CF', 0, .35),
        'pcb': ('1E4A3A', .1, .5), 'pcb2': ('17323F', .1, .5), 'chip': ('17181A', .1, .4), 'mirror': ('DDE1E4', 1, .08), 'paste': ('9A9CA0', .1, .8), 'case': ('2B2F33', .4, .5), 'cream': ('E4DFD2', 0, .5), 'glass': ('9FB4BE', .1, .08), 'orange': ('C8641E', .1, .45), 'mesh': ('3A3F44', .3, .6),
        'glow': ('F1F3EE', 0, .5), 'panel': ('2E5C86', 0, .35), 'panel2': ('1C2F45', 0, .35)}[n]
    m = bpy.data.materials.new('m_' + n); m.use_nodes = True
    b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED')
    lin = [((int(c[i:i+2], 16)/255 + .055)/1.055)**2.4 for i in (0, 2, 4)]
    b.inputs['Base Color'].default_value = (*lin, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = ro
    m.diffuse_color = (*lin, 1); m.metallic = me; m.roughness = ro
    if n == 'glass': b.inputs['Alpha'].default_value = .16; m.surface_render_method = 'BLENDED'
    MATS[n] = m; return m

# ---------- a part = several primitives joined into one named mesh ----------
class Part:
    def __init__(s, pid, system, side='', ex=(0, 0, 0)):
        s.pid, s.system, s.side, s.ex, s.bm, s.mats = pid, system, side, ex, bmesh.new(), []
    def _m(s, m):
        m = mat(m) if isinstance(m, str) else m
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _faces(s, rings, m, close=False, caps=True):
        i = s._m(m); n = len(rings[0]); R = [[s.bm.verts.new(p) for p in r] for r in rings]
        for a in range(len(R) if close else len(R)-1):
            A, B = R[a], R[(a+1) % len(R)]
            for k in range(n):
                s.bm.faces.new((A[k], A[(k+1) % n], B[(k+1) % n], B[k])).material_index = i
        if caps and not close:
            s.bm.faces.new(R[0][::-1]).material_index = i; s.bm.faces.new(R[-1]).material_index = i
        return s
    def box(s, c, d, m, bev=.008, rot=None, taper=1):
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
        for v in t.verts:
            k = taper if v.co.z < 0 else 1
            v.co = V((v.co.x*d[0]*k, v.co.y*d[1]*k, v.co.z*d[2]))
        if bev: bmesh.ops.bevel(t, geom=t.edges[:], offset=min(bev, min(d)*.45), segments=2, affect='EDGES', profile=.6)
        M = Matrix.Translation(c) @ (rot.to_4x4() if rot else Matrix())
        i = s._m(m); vs = {v: s.bm.verts.new(M @ v.co) for v in t.verts}
        for f in t.faces: s.bm.faces.new([vs[v] for v in f.verts]).material_index = i
        t.free(); return s
    def lathe(s, o, ax, prof, m, n=28, teeth=0, depth=.004):
        """prof = [(radius, distance along axis)]"""
        ax = V(ax).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); o = V(o); rings = []
        if teeth: n = teeth*4
        for r, h in prof:
            r = max(r, .0004); ring = []
            for k in range(n):
                a = 2*math.pi*k/n; rr = r - (depth if teeth and k % 4 > 1 else 0)
                ring.append(o + ax*h + (u*math.cos(a) + w*math.sin(a))*rr)
            rings.append(ring)
        return s._faces(rings, m)
    def cyl(s, a, b, r, m, n=24, ch=None):
        a, b = V(a), V(b); L = (b-a).length; c = min(r*.18, L*.2) if ch is None else ch
        return s.lathe(a, b-a, [(r-c, 0), (r, c), (r, L-c), (r-c, L)] if c else [(r, 0), (r, L)], m, n)
    def tube(s, pts, r, m, n=12, res=8, smooth=True):
        P = [V(p) for p in pts]
        if smooth and len(P) > 2:
            Q = [P[0]*2-P[1]] + P + [P[-1]*2-P[-2]]; out = []
            for i in range(1, len(Q)-2):
                a, b, c, d = Q[i-1:i+3]
                for k in range(res):
                    t = k/res; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
            P = out + [P[-1]]
        T = (P[1]-P[0]).normalized(); u = T.orthogonal().normalized(); rings = []
        for i, p in enumerate(P):
            t2 = (P[min(i+1, len(P)-1)] - P[max(i-1, 0)]).normalized()
            u = (T.rotation_difference(t2) @ u); u = (u - t2*u.dot(t2)).normalized(); T = t2; w = T.cross(u)
            rr = r[min(i*len(r)//len(P), len(r)-1)] if isinstance(r, (list, tuple)) else r
            rings.append([p + (u*math.cos(2*math.pi*k/n) + w*math.sin(2*math.pi*k/n))*rr for k in range(n)])
        return s._faces(rings, m)
    def coil(s, a, b, R, r, turns, m):
        a, b = V(a), V(b); ax = (b-a).normalized(); u = ax.orthogonal().normalized(); w = ax.cross(u); N = int(turns*18)
        return s.tube([a.lerp(b, i/N) + (u*math.cos(2*math.pi*turns*i/N)+w*math.sin(2*math.pi*turns*i/N))*R for i in range(N+1)], r, m, n=8, smooth=False)
    def bolts(s, pts, ax, r=.007, h=.008, m='steel'):
        for p in pts: s.lathe(p, ax, [(r, 0), (r, h*.8), (r*.8, h)], m, 6)
        return s
    def done(s):
        me = bpy.data.meshes.new(s.pid); bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces[:]); s.bm.to_mesh(me); s.bm.free()
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35))
        return register(bpy.data.objects.new(s.pid, me), s.pid, s.system, s.side, s.ex)
PARTS = []
def register(o, pid, system, side, ex):
    o.name = pid + ('_' + side if side else ''); o.data.name = o.name
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    o['id'] = pid; o['system'] = system; o['side'] = side; o['ex'] = [ex[0], ex[2], -ex[1]]   # glTF axes
    if pid in COVERS: o['cover'] = 1
    PARTS.append(o); return o
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
COVERS = set()   # ids of the panels that the page can turn see-through
P = Part

def frame(p, c, ax, hu, hw, R, D, m, n=64, rnd=.06):
    """Rectangular plate (half sizes hu, hw) with a round hole of radius R, thickness D along ax."""
    ax = V(ax).normalized(); u = V(Z) if abs(ax.z) < .5 else V(X); w = ax.cross(u); c = V(c); rg = []
    for k in range(n):
        a = 2*math.pi*(k+.5)/n; C, S = math.cos(a), math.sin(a); r = min(hu/max(abs(C), 1e-6), hw/max(abs(S), 1e-6)); d = u*C+w*S
        r = min(r, math.hypot(hu, hw)-rnd); rg.append([c+d*r-ax*D/2, c+d*r+ax*D/2, c+d*R+ax*D/2, c+d*R-ax*D/2])
    return p._faces(rg, m, close=True)
def rotor(p, c, ax, R, D, m='dark', nb=9, hub='plastic', pitch=.6):
    ax = V(ax).normalized(); u = V(Z) if abs(ax.z) < .5 else V(X); w = ax.cross(u); c = V(c); p.cyl(c-ax*D*.42, c+ax*D*.42, R*.32, hub, 28)
    for k in range(nb):
        a = 2*math.pi*k/nb; d = u*math.cos(a)+w*math.sin(a); t = ax.cross(d); t2 = t*math.cos(pitch)+ax*math.sin(pitch); n = d.cross(t2)
        p.box(c+d*R*.64, (R*.68, R*.44, .016), m, .004, Matrix((d, t2, n)).transposed())
    return p
def fan(p, c, ax, S, D, m='plastic', blade='dark'):
    ax = V(ax).normalized(); c = V(c); u = V(Z) if abs(ax.z) < .5 else V(X); w = ax.cross(u); R = S*.46
    for s in (-1, 1): frame(p, c+ax*s*(D/2-.015), ax, S/2, S/2, R, .03, m)
    frame(p, c, ax, R+.02, R+.02, R, D-.03, m, rnd=.0) if False else None
    p._faces([[c+(u*math.cos(a)+w*math.sin(a))*r+ax*h for r, h in ((R, -D/2), (R+.02, -D/2), (R+.02, D/2), (R, D/2))] for a in [2*math.pi*k/48 for k in range(48)]], m, close=True)
    for su in (-1, 1):
        for sw in (-1, 1): q = c+(u*su+w*sw)*S*.44; p.cyl(q-ax*D/2, q+ax*D/2, .035, 'rubber', 12)
    for k in range(4): a = math.pi/4+k*math.pi/2; d = u*math.cos(a)+w*math.sin(a); p.tube([c+ax*D*.44+d*R*.2, c+ax*D*.44+d*R], .018, m, 6, smooth=False)
    return rotor(p, c, ax, R*.95, D*.8, blade)
def ribbon(p, pts, n, step, r, m, res=7):
    st = V(step)
    for i in range(n): p.tube([V(q)+st*(i-(n-1)/2) for q in pts], r, m, 7, res)
    return p
def port(p, y, c, d, m='steel', tongue='dark'):
    """Socket on the rear, facing +Y: shell of size d = (x, z), dark opening, tongue."""
    x, z = c; p.box((x, y-.12, z), (d[0], .24, d[1]), m, .008).box((x, y+.001, z), (d[0]-.03, .006, d[1]-.03), 'black', 0)
    if tongue: p.box((x, y+.004, z-d[1]*.12), (d[0]-.07, .008, max(.012, d[1]*.2)), tongue, 0)
    return p

def save(name):
    os.makedirs(f"{ROOT}/model/build", exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=f"{ROOT}/model/build/{name}.glb", export_format='GLB', export_extras=True, export_yup=True, export_apply=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/model/build/{name}.blend")
    print('KINDS', len({o['id'] for o in PARTS}), 'MESHES', len(PARTS), 'FACES', sum(len(o.data.polygons) for o in PARTS))
