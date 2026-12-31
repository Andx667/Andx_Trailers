"""Gives every part its own place on a sheet (second UV set) and bakes edges, recesses and rounded normals. After the KAT1's script of the same name.
Sheets: chassis with wheel (T15), flatbed with boards (T15Bed), fuel pump (KPA) and what is inside it (KPAIn), generator and water trailer the same (GEN, GENIn, WTR, WTRIn), field kitchen: body with chassis and wheel (TFK), roof (TFKRoof), steel (TFKTop). Painted parts keep the camouflage in the first UV set, plain-colour parts take their colour from the sheet.
Run after the export: blender -b export/t15_export.blend -P bake_surface.py -- t15   -> export/surf_*.png, the .fbx files again, metres per sheet in manifest.json. Close Workbench first, it takes the graphics memory"""
import bpy, bmesh, json, math, os, re, subprocess, sys, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True; import manifest
if 'anyway' not in sys.argv and 'Workbench' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout: raise SystemExit('a Workbench is running and holds the graphics memory, baking would take 15 minutes instead of 3: close it, or add -- anyway')
OUT = os.path.dirname(bpy.data.filepath); FBX = os.path.join(OUT, '..', '..', 'addon', 'Assets', 'Vehicles', 'Wheeled', 'Trailers'); SIZE = 4096; O = bpy.data.objects; sc = bpy.context.scene; t0 = time.time()
say = lambda *a: print('SURF %5.1f s' % (time.time() - t0), *a, flush=True)
SHEETS = [s for q, _ in manifest.GROUPS.values() for s in q]; LODS = {}; GROUP = manifest.asked(sys.argv)
if GROUP: SHEETS = manifest.sheets_of(GROUP, SHEETS)
for o in O:
    m = re.match(r'((?:T[^_]+|KPA|GEN|WTR)_(?!Light|\w*Wreck)\w+)_LOD(\d)$', o.name)
    if o.type == 'MESH' and m and (not GROUP or manifest.group_of(m[1]) == GROUP): LODS.setdefault(m[1], {})[int(m[2])] = o
BASE = {n: d[0] for n, d in LODS.items()}; LIFT = manifest.read()['lift']
PICTURE = ('Glass', 'Dials', 'Emblem', 'Net', 'Number_Plate', 'Plate_Digit', 'Sign_', 'Radio', 'Stencil')      # not on the sheets
for o in bpy.context.view_layer.objects: o.hide_set(False); o.select_set(False)


def geometry(me, s=''):
    """corners, faces, normals, and which faces lie on sheet s (nothing: on any)"""
    n = len(me.polygons); v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); lv = np.empty(n * 3, 'i4'); me.loops.foreach_get('vertex_index', lv); no = np.empty(n * 3, 'f4'); me.polygons.foreach_get('normal', no); mi = np.empty(n, 'i4'); me.polygons.foreach_get('material_index', mi)
    return v.reshape(-1, 3), lv.reshape(-1, 3), no.reshape(-1, 3), np.array([not m.name.startswith(PICTURE) and m.name.endswith(s) for m in me.materials])[mi]


def swatches(me): a = np.empty(len(me.polygons), 'i4'); me.attributes['swatch'].data.foreach_get('value', a); return a
def getuv(me, layer): a = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[layer].data.foreach_get('uv', a); return a.reshape(-1, 3, 2)
def setuv(me, layer, a): me.uv_layers[layer].data.foreach_set('uv', a.astype('f4').ravel())


# ---- unwrap: flat projections, all in the same scale; faces nobody can see get little room
rng = np.random.default_rng(1); D = rng.normal(size=(24, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; D = [Vector(d) for d in D]


def seen(me):
    v, lv, no, sh = geometry(me); near = np.where(geometry(me, '_Cab')[3], .15, np.where(geometry(me, '_Room')[3] | geometry(me, '_Bat')[3] | geometry(me, '_Post')[3], .4, 4)); c = v[lv].mean(1); tree = BVHTree.FromPolygons([tuple(x) for x in v], [tuple(int(k) for k in t) for t in lv[sh]]); vis = np.ones(len(lv), bool)
    for i in np.nonzero(sh)[0]:
        n = Vector(no[i]); p = Vector(c[i]) + n * .003
        vis[i] = any(tree.ray_cast(p, d if d.dot(n) > 0 else -d, float(near[i]))[0] is None for d in D)
    return vis


VIS = {n: seen(o.data) for n, o in BASE.items()}; say('visible', {n: round(float(v.mean()), 2) for n, v in VIS.items()})


def islands(lv, uv, sel):
    """number of the connected UV piece of every selected face"""
    par = {}
    def find(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    q = np.round(uv * 200000).astype('i8'); idx = np.nonzero(sel)[0]; key = lambda i, j: (int(lv[i, j]), int(q[i, j, 0]), int(q[i, j, 1]))
    for i in idx:
        k = [key(i, j) for j in range(3)]
        for a in k: par.setdefault(a, a)
        r = find(k[0])
        for a in k[1:]: par[find(a)] = r
    num = {}; out = np.full(len(lv), -1)
    for i in idx: out[i] = num.setdefault(find(key(i, 0)), len(num))
    return out, len(num)


area3 = lambda v, lv: np.linalg.norm(np.cross(v[lv[:, 1]] - v[lv[:, 0]], v[lv[:, 2]] - v[lv[:, 0]]), axis=1) / 2
def area2(uv): a, b = uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]; return np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]) / 2


ISL, METRES = {}, {}; BOOST = {'T15_Wheel': 1.4}; LARGE = {19: .5, 21: .5, 46: .5}      # everybody looks at the wheels, and four of them share one place; walls and floor of the box are large and plain and leave room to everything else
for s in SHEETS:
    G = [(n, o) for n, o in BASE.items() if geometry(o.data, '_' + s)[3].any()]; bpy.ops.object.select_all(action='DESELECT')
    for n, o in G:
        sh = geometry(o.data, '_' + s)[3]; me = o.data; me.uv_layers.active = me.uv_layers['UV_Metres']; me.polygons.foreach_set('hide', ~sh); o.select_set(True)
    bpy.context.view_layer.objects.active = G[0][1]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT'); say(s, 'projected')
    for n, o in G:                                             # rescale every piece around its corner
        v, lv, no, sel = geometry(o.data, '_' + s); uv = getuv(o.data, 'UV_Metres'); isl, cnt = islands(lv, uv, sel); f = isl >= 0; ar = area3(v, lv)
        vis = np.bincount(isl[f], (ar * VIS[n])[f], cnt) / np.maximum(np.bincount(isl[f], ar[f], cnt), 1e-12); k = np.where(vis > .02, 1., .2) * BOOST.get(n, 1)
        if s == 'Front': down = np.bincount(isl[f], (ar * no[:, 2])[f], cnt) / np.maximum(np.bincount(isl[f], ar[f], cnt), 1e-12); k *= np.where((down < -.7) & (np.bincount(isl[f], ar[f], cnt) > .3), .35, 1)      # underside of the cab
        if s in ('Room', 'Post'): one = np.zeros(cnt, int); one[isl[f]] = swatches(o.data)[f]; k *= [LARGE.get(int(i), 1) for i in one]      # by colour
        lo = np.full((cnt, 2), 1e9); np.minimum.at(lo, np.repeat(isl[f], 3), uv[f].reshape(-1, 2)); uv[f] = lo[isl[f]][:, None] + (uv[f] - lo[isl[f]][:, None]) * k[isl[f]][:, None, None]; setuv(o.data, 'UV_Metres', uv)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', shape_method='CONCAVE', scale=True, margin_method='FRACTION', margin=.0006); bpy.ops.object.mode_set(mode='OBJECT'); fill = 0
    for n, o in G:
        v, lv, no, f = geometry(o.data, '_' + s); uv = getuv(o.data, 'UV_Metres'); ISL[n, s] = islands(lv, uv, f); a, b = area3(v, lv), area2(uv); fill += b[f].sum(); w = f & VIS[n] & (a > np.median(a[f])); px = float(np.median(np.sqrt(b[w] / a[w])) * SIZE)
        say(s, n, 'pieces', ISL[n, s][1], 'pixels per metre %.0f' % px); METRES.setdefault(s, round(SIZE / px, 1)); o.data.polygons.foreach_set('hide', np.zeros(len(o.data.polygons), bool))
    say(s, 'sheet used %.0f %%' % (fill * 100))

# ---- lower detail levels: every face goes to the piece of the nearest face that looks the same way


def pattern(n, s): me = LODS[n][0].data; return *geometry(me, '_' + s), getuv(me, 'UV_Metres'), swatches(me), *ISL[n, s]


for (n, s) in ISL:
    d = LODS[n]; v0, lv0, no0, sh0, uv0, s0, isl, cnt = pattern(n, s); f = np.nonzero(sh0)[0]
    A = np.zeros((cnt, 4, 2)); order = f[np.argsort(isl[f])]; cut = np.searchsorted(isl[order], np.arange(cnt + 1))
    for i in range(cnt):
        q = order[cut[i]:cut[i + 1]]; X = v0[lv0[q]].reshape(-1, 3).astype('f8'); m = X.mean(0); Y = uv0[q].reshape(-1, 2).astype('f8'); my = Y.mean(0); B = np.linalg.lstsq(X - m, Y - my, rcond=1e-5)[0]; A[i, :3] = B; A[i, 3] = my - m @ B
    tree = BVHTree.FromPolygons([tuple(x) for x in v0], [tuple(int(k) for k in lv0[i]) for i in f])
    for k, o in d.items():
        if not k: continue
        v, lv, no, sh = geometry(o.data, '_' + s); uv = getuv(o.data, 'UV_Metres'); c = v[lv].mean(1); sw = np.empty(len(lv), 'i4'); o.data.attributes['swatch'].data.foreach_get('value', sw)
        for i in np.nonzero(sh)[0]:
            best, w = None, 1e9
            for r in (.02, .08, .4):
                for co, _, j, dist in tree.find_nearest_range(Vector(c[i]), r):
                    cost = dist + .12 * (1 - float(no0[f[j]] @ no[i])) + .5 * (s0[f[j]] != sw[i])      # the same colour first
                    if cost < w: w, best = cost, j
                if best is not None and w < .5: break
            if best is None: best = tree.find_nearest(Vector(c[i]))[2]
            B = A[isl[f[best]]]; uv[i] = v[lv[i]] @ B[:3] + B[3]
        setuv(o.data, 'UV_Metres', np.clip(uv, -4, 4))
say('lower levels done')
for n, d in LODS.items():      # plain colours: the sheet carries the colour, so both sets are the same
    for o in d.values(): sw = np.empty(len(o.data.polygons), 'i4'); o.data.attributes['swatch'].data.foreach_get('value', sw); q = (sw != 40) & geometry(o.data)[3]; a, b = getuv(o.data, 'UVMap'), getuv(o.data, 'UV_Metres'); a[q] = b[q]; setuv(o.data, 'UVMap', a)

# ---- bake; every model stands alone so that it only shades itself
for o in O: o.hide_render = True
B = []
for i, (n, o) in enumerate(BASE.items()):
    q = O.new('bake_' + n, o.data.copy()); sc.collection.objects.link(q); q.matrix_world = Matrix.Translation((60 * i, 0, LIFT.get(n, 0))); q.data.uv_layers.active = q.data.uv_layers['UV_Metres']; q.data.uv_layers['UV_Metres'].active_render = True; B.append(q)
    k = [i for i, m in enumerate(q.data.materials) if m.name.startswith(PICTURE[1:])]; b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.delete(b, geom=[p for p in b.faces if p.material_index in k], context='FACES'); b.to_mesh(q.data); b.free()      # pictures would darken the paint behind them
    q.data.attributes.new('turns', 'FLOAT', 'FACE').data.foreach_set('value', np.full(len(q.data.polygons), float(n.endswith('_Wheel')), 'f4'))      # a wheel turns: no dust from below
img = {(s, k): bpy.data.images.new(f'surf_{s}_{k}', SIZE, SIZE, alpha=False, float_buffer=False) for s in SHEETS for k in 'ABN'}
for im in img.values(): im.colorspace_settings.name = 'Non-Color'
dummy = bpy.data.images.new('dummy', 16, 16); NODE = []
for m in {m for q in B for m in q.data.materials}:
    m.use_nodes = True; T = m.node_tree; T.nodes.clear(); N = T.nodes.new; L = T.links.new; out = N('ShaderNodeOutputMaterial'); t = N('ShaderNodeTexImage'); t.image = dummy; T.nodes.active = t
    if m.name.startswith(PICTURE): L(N('ShaderNodeBsdfTransparent').outputs[0], out.inputs[0]); continue
    s = m.name.split('_')[1]

    def calc(op, a, b, clamp=False):
        n_ = N('ShaderNodeMath'); n_.operation = op; n_.use_clamp = clamp
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)): n_.inputs[i].default_value = x
            else: L(x, n_.inputs[i])
        return n_.outputs[0]
    def ao(dist): a = N('ShaderNodeAmbientOcclusion'); a.samples = 6; a.inputs['Distance'].default_value = dist; return calc('SUBTRACT', 1, a.outputs['AO'])
    def attr(name): a = N('ShaderNodeAttribute'); a.attribute_name = name; return a.outputs['Fac']
    bev = N('ShaderNodeBevel'); bev.samples = 8; bev.inputs['Radius'].default_value = .006; geo = N('ShaderNodeNewGeometry')
    dot = N('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; L(bev.outputs[0], dot.inputs[0]); L(geo.outputs['Normal'], dot.inputs[1]); edge = calc('MULTIPLY', calc('SUBTRACT', 1, dot.outputs['Value']), 5, True)
    a = N('ShaderNodeCombineColor'); L(ao(.05), a.inputs[0]); L(edge, a.inputs[1]); L(ao(.6), a.inputs[2])
    pz = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Position'], pz.inputs[0]); nz = N('ShaderNodeSeparateXYZ'); L(geo.outputs['True Normal'], nz.inputs[0]); w = attr('turns')
    high = calc('ADD', calc('MULTIPLY', pz.outputs[2], calc('SUBTRACT', 1, w)), calc('MULTIPLY', w, .7)); up = calc('MULTIPLY', nz.outputs[2], calc('SUBTRACT', 1, w))
    b = N('ShaderNodeCombineColor'); L(calc('DIVIDE', calc('ADD', attr('swatch'), .5), 64), b.inputs[0]); L(calc('DIVIDE', high, 3.6, True), b.inputs[1]); L(calc('ADD', calc('MULTIPLY', up, .5), .5), b.inputs[2])
    em = N('ShaderNodeEmission'); pr = N('ShaderNodeBsdfDiffuse'); L(bev.outputs[0], pr.inputs['Normal']); NODE.append((T, t, s, a, b, em, pr, out))
cp = bpy.context.preferences.addons['cycles'].preferences; sc.render.engine = 'CYCLES'
for kind in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try: cp.compute_device_type = kind; cp.get_devices()
    except Exception: continue
    if any(x.type == kind for x in cp.devices):
        for x in cp.devices: x.use = x.type == kind
        sc.cycles.device = 'GPU'; say('baking on', kind); break
sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 4; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; sc.render.bake.normal_space = 'TANGENT'
bpy.ops.object.select_all(action='DESELECT')
for q in B: q.hide_render = False; q.select_set(True)
bpy.context.view_layer.objects.active = B[0]; bpy.ops.object.join(); B = bpy.context.view_layer.objects.active; B.data.uv_layers.active = B.data.uv_layers['UV_Metres']
for k, samples in (('A', 8), ('B', 1), ('N', 8)):
    for T, t, s, a, b, em, pr, out in NODE:
        t.image = img.get((s, k), dummy); T.nodes.active = t
        for l in list(out.inputs[0].links) + list(em.inputs[0].links): T.links.remove(l)
        if k == 'N': T.links.new(pr.outputs[0], out.inputs[0])
        else: T.links.new((a if k == 'A' else b).outputs[0], em.inputs[0]); T.links.new(em.outputs[0], out.inputs[0])
    sc.cycles.samples = samples; bpy.ops.object.bake(type='NORMAL' if k == 'N' else 'EMIT'); say('baked', k)
for (s, k), im in img.items(): im.filepath_raw = os.path.join(OUT, f'surf_{s}_{k}.png'); im.file_format = 'PNG'; im.save()
O.remove(B)

# ---- write the models again
plain = lambda n: re.sub(r'(\.\d{3})?(_used)*(\.\d{3})?$', '', n)
for n in LODS:
    c = bpy.data.collections[n]; own = {o: plain(o.name) for o in c.all_objects}
    for o, b in own.items():
        if o.name == b: continue
        if b in O and O[b] not in own: O[b].name = b + '_used'
        o.name = b
        if o.name != b: raise SystemExit(f'name {b} is taken: {o.name}')
    for o in own:
        if o.type == 'MESH' and 'swatch' in o.data.attributes: o.data.attributes.remove(o.data.attributes['swatch']); o.data.uv_layers.active = o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render = True
    f = os.path.join(FBX, n + '.fbx'); bpy.context.view_layer.update()
    bpy.ops.export_scene.fbx(filepath=f, collection=n, global_scale=1.0, check_existing=False, use_selection=False, object_types={'MESH', 'OTHER', 'EMPTY', 'ARMATURE'}, use_custom_props=True, add_leaf_bones=False, bake_anim=False)
    manifest.no_user_name(f)
manifest.merge({'sheets': METRES}, ('sheets',)); say('done', METRES)
