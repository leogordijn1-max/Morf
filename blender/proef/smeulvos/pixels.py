"""Van meetlagen naar pixelart. Per spelpixel wordt gekozen (niet gemiddeld): welk onderdeel, welke toon, vlamgloed, randlicht en lijn. Daarna worden losse pixels opgeruimd."""
import numpy as np
from materiaal import RAMP, RAND, GLOED, LAVA, LIJN
SS = 6; hx = lambda s: np.array([int(s[i:i+2], 16) for i in (0, 2, 4)], float); P = lambda s: np.array([hx(c) for c in s.split()])
GEWICHT = {1: 1, 2: 1.15, 3: 1, 4: 1.7, 5: 1.2, 6: 2.2, 7: 1.3, 8: 1.3, 9: 1.2, 10: 1.9, 11: 1.75, 12: 1.5, 13: 1}
TOON = (.29, .46, .7, .9); IRIS = P('c2340e f58a10 ffc41c ffe970'); VLAM = P('f51616 ff6a08 ffa814 ffdc22'); VAST = {5: hx(LIJN), 6: hx('241030'), 7: hx('4a0a24'), 8: hx('e8586c'), 9: hx('fff2d8'), 11: hx('2a0418'), 12: hx('fffdf0')}; ZONE = {1: 'paars', 2: 'wit', 3: 'rood'}
sch = lambda a, dy, dx: np.roll(a, (dy, dx), (0, 1)); BUUR = ((0, 1), (0, -1), (1, 0), (-1, 0))
def rustig(t, m, n=1):
    """Ruimt eenlingen op: een pixel met een andere toon dan al zijn buren van hetzelfde onderdeel neemt de toon van de meerderheid over."""
    for _ in range(n):
        T = np.stack([np.where(sch(m, *b) == m, sch(t, *b), -1) for b in BUUR]); zelfde = (T == t).sum(0); k = np.stack([(T == i).sum(0) for i in range(5)]); best = k.argmax(0); t = np.where((zelfde == 0) & (k.max(0) >= 2), best, t)
    return t
def pixel(kaart, licht, alfa, extra=None):
    H, W = kaart.shape[0]//SS, kaart.shape[1]//SS; blok = lambda a: a.reshape(H, SS, W, SS).transpose(0, 2, 1, 3).reshape(H, W, -1); vol = blok(alfa) > .5; idr = np.where(vol, np.rint(blok(kaart[..., 0])), 0).astype(int); tr, dr, gr, rr = blok(kaart[..., 1]), blok(kaart[..., 2]), blok(licht[..., 0]), blok(licht[..., 1])
    tel = np.stack([(idr == i).sum(-1)*g for i, g in GEWICHT.items()], -1).astype(float); idn = np.array(list(GEWICHT)); m = idn[tel.argmax(-1)]; masker = vol.mean(-1) > .42; m[~masker] = 0; eig = idr == m[..., None]; n = np.maximum(eig.sum(-1), 1); gem = lambda a: np.where(eig, a, 0).sum(-1)/n; toon, gloed, rim = gem(tr), gem(gr), gem(rr); diep = np.where(masker, np.where(vol, dr, 0).sum(-1)/np.maximum(vol.sum(-1), 1), 99.)
    pup = (idr == 11).sum(-1); oog0 = np.isin(m, (10, 11, 12))     # houd de pupil zichtbaar: per rij oogpixels wint de plek met de meeste pupil
    for y, x in zip(*np.nonzero(oog0 & (pup >= SS*SS*.16))):
        if pup[y, x] >= max(pup[y, max(0, x-1)], pup[y, min(W-1, x+1)]): m[y, x] = 11
    m[oog0 & (m == 12)] = 10; hoog = (idr == 12).sum(-1); m[oog0 & (hoog > SS*SS*.45)] = 12; eig = idr == m[..., None]; n = np.maximum(eig.sum(-1), 1)
    # een lijn uit het model telt alleen als hij echt een lijn is; pupil blijft minstens één pixel als het oog open is
    oog = np.isin(m, (10, 11, 12)); t = sum((toon > q).astype(int) for q in TOON); t = rustig(t, m, 2); lijf = np.isin(m, (1, 2, 3)); lijn = np.zeros((H, W), bool); half = lijn.copy()
    for b in BUUR: d = diep-sch(diep, *b); v = masker & sch(masker, *b) & ~oog & (m != 13) & (sch(m, *b) != 13); half |= v & (d > .15); lijn |= v & (d > .34)
    t = np.where(half & lijf & (t > 0), np.maximum(t-1, 0), t); uit = np.zeros((H, W, 4)); uit[masker, 3] = 255; kl = np.zeros((H, W, 3))
    g = np.where(rustig((gloed > .31)*1+(gloed > .55)*1, m, 2) > 0, (gloed > .31)*1+(gloed > .55)*1, 0); g = np.where(lijn | half, np.minimum(g, 1), g)
    for i, z in ZONE.items():
        q = m == i; R = P(RAMP[z]); G = hx(GLOED[z]); c = R[t]; f = np.array((0, .42, .7))[g][..., None]; G1 = hx('8a1f4a') if z == 'paars' else G; kl[q] = (c*(1-f)+np.where((g > 1)[..., None], G, G1)*f)[q]; boven = ~sch(masker, 1, 0) | (sch(diep, 1, 0)-diep > .15); kl[q & (rim > .5) & ~sch(masker, 1, 0) & (t > 0)] = hx(RAND[z])
    q = m == 4; kl[q] = P(LAVA)[np.clip(((toon > .16).astype(int)+(toon > .33)+(toon > .52)), 0, 3)][q]; q = m == 13; v = rustig((toon > .09).astype(int)+(toon > .56)+(toon > .66), m, 2); kl[q] = VLAM[v][q]; q = m == 10; kl[q] = IRIS[np.clip((sch(m, 1, 0) != 10)*0+1+(~np.isin(sch(m, 1, 0), (10, 11, 12)))*0+np.isin(sch(m, 1, 0), (10, 11, 12))*1, 0, 3)][q]
    for i, c in VAST.items(): kl[m == i] = c
    wimper = masker & ~oog & (m != 13) & (sch(oog, -1, 0) | ((sch(oog, 0, 1) | sch(oog, 0, -1)) & ~sch(oog, 1, 0)))   # donkere lijn boven en naast het oog, zoals in de tekening
    kl[lijn & ~oog & (m != 4)] = hx(LIJN); kl[lijn & (m == 2)] = hx('43132c'); kl[masker & ~oog & (m != 13) & sch(oog, 1, 0) & np.isin(m, (1, 2, 3, 5))] = hx('6a1430'); kl[wimper] = hx(LIJN); 
    for S in extra or ():                                  # dichte ogen: per kolom één pixel, alleen waar de lidrand echt te zien is
        X, Y = S[:, 0].astype(int), S[:, 1]
        for x in np.unique(X):
            q = X == x; y = int(Y[q].mean()); d = S[q, 2].mean()
            if 0 <= x < W and 0 <= y < H and masker[y, x] and m[y, x] not in (13, 4) and abs(diep[y, x]-d) < .16: kl[y, x] = hx('cdb6f5'); y+1 < H and masker[y+1, x] and kl.__setitem__((y+1, x), hx(LIJN))   # licht, met een donkere rand eronder
    rand = np.zeros((H, W), bool); vr = rand.copy()
    for b in BUUR: r = sch(masker, *b) & ~masker; vb = r & (sch(m, *b) == 13); vr |= vb; rand |= r & ~vb
    kl[rand] = hx(LIJN); kl[vr & ~rand] = hx('d30f1e'); uit[..., :3] = kl; uit[rand | vr, 3] = 255; return uit.round().astype(np.uint8)
