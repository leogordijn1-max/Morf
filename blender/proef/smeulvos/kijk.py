"""Snelle blik op het model: blender -b -P kijk.py -- <uit.png> [zoom kop|lijf]"""
import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, time, numpy as np, model
from mathutils import Vector as V
uit0, *rest = sys.argv[sys.argv.index('--')+1:]; t0 = time.time(); D = model.maak(.034 if 'grof' in rest else .028); W = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../.werk/proef'); os.makedirs(W, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(W+'/basis.blend')); print('gebouwd', round(time.time()-t0, 1), D['vorm'].telling, flush=True); sc = D['sc']; r = sc.render; c = D['cam']; r.resolution_x = r.resolution_y = 640; h = math.radians(8)
for kop in (0, 1):
  uit = uit0.replace('.png', '_kop.png' if kop else '_lijf.png'); c.data.ortho_scale = 2.7 if kop else 5.6; tegels = []
  for g, ri in ((0, dict(L=-1, R=1)), (270, dict(L=1, R=1)), (180, dict(L=1, R=-1)), (320, dict(L=1, R=1))):
    D['draaier'].rotation_euler.z = math.radians(g); model.vlam_vast(D, ri); m = D['draaier'].matrix_world @ V((0, -1.6, 2.2) if kop else (0, 0, 2.2)); c.rotation_euler = (math.pi/2-h, 0, 0); c.location = m+V((0, -math.cos(h), math.sin(h)))*20; r.filepath = uit+f'_{g}.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(r.filepath); a = np.empty(640*640*4, np.float32); im.pixels.foreach_get(a); tegels.append(a.reshape(640, 640, 4)); os.remove(r.filepath)
  a = np.concatenate([np.concatenate(tegels[2:], 1), np.concatenate(tegels[:2], 1)], 0); a[..., :3] = a[..., :3]+(1-a[..., 3:])*np.array((.93, .94, .96)); a[..., 3] = 1; o = bpy.data.images.new('u', 1280, 1280); o.pixels.foreach_set(a.ravel()); o.filepath_raw = uit; o.file_format = 'PNG'; o.save(); print('KLAAR', round(time.time()-t0, 1), flush=True)
