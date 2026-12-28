"""Tekening (verkleind), oud en nieuw op spelgrootte, vergroot naast elkaar: blender -b -P naast.py -- <pxmap> <uit.png> [zoom]"""
import sys, os; sys.dont_write_bytecode = True; HIER = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HIER+'/../../..'); sys.path[:0] = [HIER, ROOT+'/blender/morfjes']
import numpy as np, json, werkplaats as w, beeld
A = sys.argv[sys.argv.index('--')+1:]; px, uit = A[:2]; Z = int(A[2]) if len(A) > 2 else 5; d = json.load(open(HIER+'/backup/smeulvos_vel.json')); a = w.laad(HIER+'/backup/smeulvos.png').copy(); H, W = a.shape[0]//d['rijen'], a.shape[1]//d['kolommen']; O, e = w.ontwerp('smeulvos'); q = d['anim']['rust']; N = np.load(px+'/rust_0647.npz' if os.path.exists(px+'/rust_0647.npz') else px+'/rust.npz'); R = list(N['r'])
def knip(f, b=112, h=112, voet=0): r = np.nonzero(f[..., 3].any(1))[0][-1]; c = np.nonzero(f[..., 3].any(0))[0]; m = (c[0]+c[-1])//2; T = np.zeros((h, b, 4)); y0 = r+3-h; x0 = m-b//2; s = f[max(0, y0):r+3, max(0, x0):x0+b]; T[h-s.shape[0]:, max(0, -x0):max(0, -x0)+s.shape[1]] = s; return T
rij = [[], [], []]
for i, ri in enumerate((0, 6, 4, 7)):
    o = O[i]; n = (int(o.shape[0]*e*17), int(o.shape[1]*e*17)); yy = ((np.arange(n[0])+.5)/(e*17)).astype(int).clip(0, o.shape[0]-1); xx = ((np.arange(n[1])+.5)/(e*17)).astype(int).clip(0, o.shape[1]-1); rij[0].append(knip(o[yy][:, xx])); y, x = q['rij']+ri, q['kolom']; rij[1].append(knip(a[y*H:(y+1)*H, x*W:(x+1)*W])); rij[2].append(knip(N['f'][R.index(ri)][0]/255.))
kop = 'kop' in A; T = np.concatenate([np.concatenate([f[58:96, 28:84] if kop else f for f in ((r[0], r[1], r[3]) if kop else r)], 1) for r in rij], 0).repeat(Z, 0).repeat(Z, 1); T = np.where(T[..., 3:] > .5, T, np.array((.42, .58, .3, 1))); beeld.bewaar(uit, T.astype(np.float32)); os._exit(0)
