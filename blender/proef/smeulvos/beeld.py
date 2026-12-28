"""Rendert het proefmodel. Laadt het gebouwde model, bakt een beweging en zet beelden klaar.
blender -b -P beeld.py -- mooi <uit.png> <beweging> <hoeken 0,270,..> <beelden 0,4,..> [maat] [zoom]"""
import sys, os; sys.dont_write_bytecode = True; HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
import bpy, math, time, numpy as np, model, vlam, beweging as bw
from mathutils import Vector as V, Matrix
WERK = os.path.abspath(os.path.join(HIER, '../../../.werk/proef'))
def laad():
    bpy.ops.wm.open_mainfile(filepath=WERK+'/basis.blend'); O = bpy.data.objects; return dict(sc=bpy.context.scene, rig=O['Skelet'], draaier=O['Draaier'], lijf=O['Smeulvos'], leden=O['Oogleden'], ogen=[O['Oog.L'], O['Oog.R']], vlam={z: O['Vlam.'+z] for z in 'LR'}, lamp={z: O['Vlamlicht.'+z] for z in 'LR'}, cam=O['Camera'], schil=[O['Smeulvos'].modifiers['Contour'], O['Oogleden'].modifiers['Contour']])
def teken(yaw): y = yaw % 360; return dict(L=-1, R=1) if y < 25 or y > 335 else dict(L=1, R=-1) if 155 < y < 205 else dict(L=1, R=1)
HEL = {0: dict(L=0, R=0)}
def zet(D, naam, F, k, yaw, spiegel=False):
    """Eén beeld: houding, gezicht, vlamvorm, vlamlicht en kijkrichting."""
    f = F[k]; bw.toepassen(D, naam, f); d = D['draaier']; d.rotation_euler.z = math.radians(yaw); d.scale.x = -1 if spiegel else 1; an = bw.ANIM[naam]; oy = (360-yaw) % 360 if spiegel else yaw % 360
    schuin = 205 < oy < 335; D['vlammaat'] = {z: f['vlam']*(.92 if schuin else .92) for z in 'LR'}; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); hel = {}
    if 290 < oy < 335: D['rig'].pose.bones['oor1.R'].matrix_basis = D['rig'].pose.bones['oor1.R'].matrix_basis @ (lambda R: (R.inverted() @ Matrix.Rotation(math.radians(48), 3, 'Z') @ R).to_4x4())(D['rig'].data.bones['oor1.R'].matrix_local.to_3x3())   # het verste oor draait zijn schelp naar je toe
    for z in 'LR':
        v = f['v'+z]; vx = (v.x*(-1 if spiegel else 1))*c-v.y*s; k_ = teken(oy)[z]; hel[z] = max(-26, min(26, -vx*4.5*(-1 if spiegel else 1)))+(({'L': 24, 'R': -10}[z]) if schuin else 0)
        e = D['vlam'][z]; zaad = {'L': 0., 'R': 1.7}[z]; r = an['ronden']+(1 if z == 'R' and an['ronden'] > 1 else 0); P = vlam.vlam((f['t']+(.37 if z == 'R' else 0)) % 1, r, zaad); e.data.vertices.foreach_set('co', P.ravel()); e.data.update(); e['tijd'] = (f['t']*r) % 1; e.update_tag(); D['lamp'][z].data.energy = 95*f['vlam']**2*(1+.13*bw.s_(f['t']*(r+2)+zaad)+.07*bw.s_(f['t']*(r+4)+zaad*2))
    oud = {z: teken(oy)[z] for z in 'LR'}; model.vlam_vast(D, oud, hel)
def plaat(D, pad, maat=(640, 640), schaal=5.6, midden=(0, 0, 2.2), helling=8):
    c, r = D['cam'], D['sc'].render; r.resolution_x, r.resolution_y = maat; c.data.ortho_scale = schaal; h = math.radians(helling); c.rotation_euler = (math.pi/2-h, 0, 0); c.location = V(midden)+V((0, -math.cos(h), math.sin(h)))*20; r.filepath = pad; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(pad); a = np.empty(maat[0]*maat[1]*4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(maat[1], maat[0], 4)[::-1]
def bewaar(pad, a):
    h, w, _ = a.shape; a = a.copy(); a[..., :3] = a[..., :3]*a[..., 3:]+(1-a[..., 3:])*np.array((.93, .94, .96)); a[..., 3] = 1; o = bpy.data.images.new('u', w, h); o.pixels.foreach_set(a[::-1].ravel().astype(np.float32)); o.filepath_raw = pad; o.file_format = 'PNG'; o.save()
if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--')+1:]
    if A[0] == 'mooi':
        uit, naam, hk, bk = A[1:5]; maat = int(A[5]) if len(A) > 5 else 420; t0 = time.time(); D = laad(); F = bw.bak(D['rig'], naam); print('gebakken', len(F), round(time.time()-t0, 1), flush=True); rijen = []
        for y in hk.split(','): sp = y[-1] == 'm'; y = float(y.strip('m')); rijen.append(np.concatenate([(zet(D, naam, F, int(b) % len(F), y, sp), plaat(D, uit+'.t.png', (maat, maat), float(A[6]) if len(A) > 6 else 5.8))[1] for b in bk.split(',')], 1))
        bewaar(uit, np.concatenate(rijen, 0)); os.remove(uit+'.t.png'); print('KLAAR', round(time.time()-t0, 1), flush=True)
