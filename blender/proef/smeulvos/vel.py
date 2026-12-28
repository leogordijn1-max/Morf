"""Rendert alle spelbeelden van één of meer bewegingen en zet ze om naar pixelart.
blender -b -P vel.py -- <uitmap> <beweging>[:richtingen] ... [--proef]   (richtingen bv. 0,7; zonder = alles wat de game nodig heeft)"""
import sys, os; sys.dont_write_bytecode = True; HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import bpy, math, time, numpy as np, OpenImageIO as oiio, beeld, beweging as bw, pixels
from concurrent.futures import ThreadPoolExecutor
from mathutils import Vector as V
FRAME, PXU, VOET, HOEK, HOEKEN = (160, 152), 17, 22, 17, (0, 32, 80, 138, 180, 222, 280, 328)
def lees(pad):
    D = {}
    for i in range(oiio.ImageBuf(pad).nsubimages): q = oiio.ImageBuf(pad, i, 0); a = q.get_pixels(oiio.FLOAT); [D.__setitem__(tuple(n.split('.')[-2:]), a[..., j]) for j, n in enumerate(q.spec().channelnames)]
    laag = lambda k: np.stack([next(D[k, c] for c in cc if (k, c) in D) for cc in (('R', 'X'), ('G', 'Y'), ('B', 'Z'))], -1); return laag('kaart'), laag('licht'), D['Combined', 'A']
def klaar(D, ss=pixels.SS):
    r = D['sc'].render; W, H = FRAME; r.resolution_x, r.resolution_y = W*ss, H*ss; r.filter_size = 0; D['sc'].eevee.taa_render_samples = 8; [setattr(s, 'show_render', False) for s in D['schil']]; i = r.image_settings; i.media_type = 'MULTI_LAYER_IMAGE'; i.file_format = 'OPEN_EXR_MULTILAYER'; i.color_depth = '32'; i.exr_codec = 'NONE'
    c = D['cam']; c.data.ortho_scale = max(W, H)/PXU; h = math.radians(HOEK); c.rotation_euler = (math.pi/2-h, 0, 0); c.location = V((0, -math.cos(h), math.sin(h)))*30+V((0, math.sin(h), math.cos(h)))*((H/2-VOET)/PXU); D['draaier'].scale.z = 1/math.cos(h)
def richting(D, naam, F, k, ri): sp = ri in (1, 2, 3); beeld.zet(D, naam, F, k, HOEKEN[ri], sp)
def oogstreep(D, f):
    """Dichte ogen zijn op spelgrootte dunner dan een pixel. Geeft de lidrand als beeldpunten (x, y, diepte), zodat pixels.py er een nette lijn van maakt."""
    if sum(f['gezicht'].get(q, 0) for q in ('dicht', 'blij', 'knijp')) < .6: return None
    bpy.context.view_layer.update(); o = D['leden'].evaluated_get(bpy.context.evaluated_depsgraph_get()); M = o.matrix_world; c = D['cam'].matrix_world.inverted(); uit = []
    for oog in (0, 1):
        P = [c @ (M @ o.data.vertices[oog*450+i*9].co) for i in range(5, 20)]; P = np.array([(FRAME[0]/2+p.x*PXU, FRAME[1]/2-p.y*PXU, -p.z) for p in P]); s = np.linspace(0, 14, 60); uit.append(np.stack([np.interp(s, range(15), P[:, j]) for j in range(3)], 1))
    return uit
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--')+1:]; STAP = 5 if '--proef' in A else 1; A = [a for a in A if a != '--proef']; uit = A[0]; os.makedirs(uit, exist_ok=True); D = beeld.laad(); klaar(D); r = D['sc'].render; t0 = time.time(); pool = ThreadPoolExecutor(3)
    for w in A[1:]:
        naam, _, q = w.partition(':'); an = bw.ANIM[naam]; F = bw.bak(D['rig'], naam); R = [int(c) for c in q.split(',')] if q else list(range(8)) if an.get('acht') else [7, 1]; B = []
        for ri in R:
            for k in range(0, an['n'], STAP):
                richting(D, naam, F, k*an['sub'], ri); r.filepath = f'{uit}/_{naam}{ri}_{k}.exr'; bpy.ops.render.render(write_still=True); pad = r.filepath
                def werk(p, streep=None if naam == 'rust' else oogstreep(D, F[k*an['sub']])): x = lees(p); os.remove(p); return pixels.pixel(*x, streep)
                B.append(pool.submit(werk, pad))
        P = np.array([b.result() for b in B]).reshape(len(R), -1, FRAME[1], FRAME[0], 4); rnd = P[:, :, 0, :, 3].any() or P[:, :, -1, :, 3].any() or P[..., 0, 3].any() or P[..., -1, 3].any(); np.savez_compressed(f'{uit}/{naam}'+('_'+q.replace(',', '') if q else '')+'.npz', f=P, r=R); print(naam, P.shape, 'AFGESNEDEN' if rnd else 'past', round(time.time()-t0, 1), flush=True)
        Z = 3; T = np.concatenate([np.concatenate(list(p[::max(1, len(p)//5)][:6]), 1) for p in P], 0).repeat(Z, 0).repeat(Z, 1)/255.; T = np.where(T[..., 3:] > 0, T, np.array((.42, .58, .3, 1))); beeld.bewaar(f'{uit}/{naam}.png', T.astype(np.float32))
