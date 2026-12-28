"""Meet of poten stilstaan zolang ze op de grond horen, en of niets door de grond zakt."""
import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, beeld, beweging as bw
from mathutils import Vector as V
D = beeld.laad(); rig = D['rig']; o = D['lijf']; D['schil'][0].show_viewport = False
for naam, an in bw.ANIM.items():
    F = bw.bak(rig, naam); n = len(F); laag = []; mis = []; glij = []
    for k in range(n):
        bw.toepassen(D, naam, F[k]); bpy.context.view_layer.update(); B = rig.pose.bones
        for z in 'LR':
            for q in 'VA': mis.append(((B[f'{q}2.{z}'].tail-B[f'{q}ik.{z}'].head).length, f'{q}.{z}', k))
        if k % 2 == 0: e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); c = np.empty(len(e.data.vertices)*3, np.float32); e.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); i = c[:, 2].argmin(); laag.append((round(float(c[i, 2]), 3), k, e.vertex_groups[max(e.data.vertices[i].groups, key=lambda g: g.weight if e.vertex_groups[g.group].name != 'contour' else 0).group].name))
    if naam == 'loop':
        for z in 'LR':
            for q in 'VA': P = [F[k]['m'][f'{q}voet.{z}'].translation for k in range(n)]; d = [(P[(k+1) % n].y-P[k].y)*n-bw.PASLENGTE for k in range(n) if P[k].z < .101 and P[(k+1) % n].z < .101]; glij.append(max(map(abs, d))/bw.PASLENGTE)
    print(f'{naam}: laagste punt {min(laag)}, hoogste laagste {max(laag)[0]}, IK mist max {max(mis)[0]:.3f} ({max(mis)[1]} beeld {max(mis)[2]})', f'glijden {max(glij):.1%}' if glij else '', flush=True)
