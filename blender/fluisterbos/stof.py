"""Schildert de acht herhaalbare grondsoorten (256 x 256, 32 pixels per meter) als pixelart. De game mengt ze bij het laden."""
import numpy as np
from kunst import H, tint
N = 256; yy, xx = np.mgrid[0:N, 0:N]
def pn(f, s, oct=1):                                      # herhalende ruis, f vakken over de tegel
    uit = 0; k = 1; som = 0
    for o in range(oct):
        g = np.random.default_rng(s+o*17).random((f, f)); u, v = xx*f/N, yy*f/N; i, j = u.astype(int), v.astype(int); a, b = u-i, v-j; a, b = a*a*(3-2*a), b*b*(3-2*b); q = lambda di, dj: g[(j+dj) % f, (i+di) % f]
        uit = uit+k*((q(0, 0)*(1-a)+q(1, 0)*a)*(1-b)+(q(0, 1)*(1-a)+q(1, 1)*a)*b); som += k; k *= .5; f *= 2
    return uit/som
def cellen(n, s, ry=1., wr=0):                            # herhalend celpatroon: nummer, afstand tot midden, afstand tot rand, richting
    r = np.random.default_rng(s); px, py = r.random(n)*N, r.random(n)*N; X = xx+wr*(pn(16, s+5)-.5); Y = yy+wr*(pn(16, s+6)-.5); d1 = np.full((N, N), 1e9); d2 = d1.copy(); nr = np.zeros((N, N), int); ex, ey = d1*0, d1*0
    for i in range(n):
        dx = (X-px[i]+N/2) % N-N/2; dy = ((Y-py[i]+N/2) % N-N/2)*ry; d = np.hypot(dx, dy); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); d1 = np.where(m, d, d1); nr[m] = i; ex[m] = dx[m]; ey[m] = dy[m]
    return nr, d1, d2-d1, (-ex-ey)/np.maximum(d1, 1)*.7071  # laatste: 1 = kant naar de zon (linksonder)
def stip(k, x, y, kl): k[int(y) % N, int(x) % N] = kl
GRAS = [H(x) for x in ('24482a', '35602b', '4a7a31', '618f37', '7da43f', '9bb94b', 'bccd60')]
def sprietjes(k, r, n, pal, lo=0.):
    veld_ = pn(6, 71, 2)
    for x, y in sorted(((r.integers(N), r.integers(N)) for _ in range(n)), key=lambda q: -q[1]):
        l = int(r.integers(3, 8)); b = r.uniform(-.45, .55); v = .20+.42*veld_[y, x]+r.uniform(-.08, .14)+lo
        for i in range(l): stip(k, x+b*i, y+i, tint(pal, np.clip(v-.16+.42*i/l, 0, .99)))
        stip(k, x+1, y, tint(pal, .06))
def gras(): r = np.random.default_rng(1); k = tint(GRAS, .16+.34*pn(12, 3, 2)); sprietjes(k, r, 5200, GRAS); return k
def klaver():
    r = np.random.default_rng(2); k = gras(); pal = [H(x) for x in ('2a5a36', '3a7a40', '54994a', '7cba5a')]; dicht = pn(5, 90, 2)
    for _ in range(1500):
        x, y = r.integers(N), r.integers(N)
        if dicht[y, x] < .47: continue
        q = r.integers(1, 3)
        for dx, dy in ((-2, 0), (1, 0), (0, 2)):
            for a in range(2):
                for b in range(2): stip(k, x+dx+a, y+dy+b, pal[min(3, q+(b == 1))])
        stip(k, x, y, pal[0]); stip(k, x+2, y-1, pal[0])
    for _ in range(90):
        x, y = r.integers(N), r.integers(N); kl = H(('f6f1e4', 'ffe27a', 'f4b9d4')[r.integers(3)])
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)): stip(k, x+dx, y+dy, kl)
        stip(k, x+2, y, H('2a5a36'))
    return k
def bosgrond():
    r = np.random.default_rng(3); BOS = [H(x) for x in ('1d2724', '2a332a', '38402e', '474a31', '585636')]; k = tint(BOS, np.clip(.1+.75*pn(18, 11, 3), 0, .99)); BL = [H(x) for x in ('5b4a2a', '7a5a2c', '94692f', 'a98638', '6b6d34', '4f6236', '8a4a2a')]
    for _ in range(1050):                                 # gevallen blaadjes met een lichte rand aan de zonkant
        x, y, h, l = r.integers(N), r.integers(N), r.uniform(0, 3.14), r.uniform(2.2, 4.2); c, s = np.cos(h), np.sin(h); kl = BL[r.integers(7)]*r.uniform(.62, 1.02)
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                p, q = dx*c+dy*s, -dx*s+dy*c; e = (p/l)**2+(q/(l*.48))**2
                if e < 1: stip(k, x+dx, y+dy, kl*(1.22 if dx+dy < -1 else .8 if abs(q) < .5 else 1))
                elif e < 1.6 and dx+dy > 1: stip(k, x+dx, y+dy, BOS[0])
    for _ in range(46):                                   # takjes
        x, y, h, l = r.integers(N), r.integers(N), r.uniform(0, 6.28), r.uniform(8, 22)
        for i in np.arange(0, l, .6): a = h+.3*np.sin(i*.3); stip(k, x+np.cos(a)*i, y+np.sin(a)*i, H('7d6244')); stip(k, x+np.cos(a)*i+1, y+np.sin(a)*i+1, BOS[0])
    return k
AARDE = [H(x) for x in ('43352c', '564638', '6b5745', '816a50', '97805f', 'ae9873', 'c4b089')]
def steentjes(k, n, s, pal, rmin, rmax):
    r = np.random.default_rng(s)
    for _ in range(n):
        x, y, a, b = r.integers(N), r.integers(N), r.uniform(rmin, rmax), r.uniform(.6, .9); t = r.uniform(-.12, .12)
        for dy in range(-7, 8):
            for dx in range(-8, 9):
                e = np.hypot(dx/a, dy/(a*b))
                if e < 1: stip(k, x+dx, y+dy, tint(pal, np.clip(.50+t-.20*(dx+dy)/a, 0, .99)))
                elif np.hypot((dx-1)/a, (dy-1)/(a*b)) < 1.12: stip(k, x+dx, y+dy, k[(y+dy) % N, (x+dx) % N]*.72)
def aarde():
    v = .30+.40*pn(9, 21, 3)+.16*(pn(64, 25)-.5)+.10*(pn(128, 26)-.5); k = tint(AARDE, np.clip(v, 0, .99)); nr, d, rand, l = cellen(46, 27, 1.2, 14); barst = (rand < 1.1) & (pn(8, 28) > .55); k[barst] = k[barst]*.74
    STN = [H(x) for x in ('54524e', '716c62', '8f887a', 'aca390', 'c9bfa6')]; steentjes(k, 150, 4, STN, 1.2, 2.6); steentjes(k, 20, 5, STN, 3, 5.4); return k
def modder():
    v = .28+.34*pn(7, 31, 3)+.10*np.sin((yy+9*pn(5, 33))*2*np.pi*13/N)*.7+.12*(pn(90, 32)-.5); pal = [H(x) for x in ('39352c', '4b4536', '625941', '7c7150', '978a61', 'b2a478')]; k = tint(pal, np.clip(v, 0, .99)); steentjes(k, 120, 8, [H(x) for x in ('4a5250', '66706a', '8a9184', 'b0b39c')], 1.1, 3); return k
def rots():
    nr, d, rand, l = cellen(30, 41, 1.7, 22); t = np.random.default_rng(42).random(30)[nr]; v = .34+.24*t+.17*l*np.clip(1-rand/16, 0, 1)+.18*(pn(40, 43, 2)-.5); v = np.where(rand < 1.5, .06, v); v = np.where((rand < 3.4) & (rand >= 1.5) & (l > .2), v+.2, v); return tint([H(x) for x in ('272f38', '3b4650', '53605f', '6d7870', '8c9480', 'aeb196')], np.clip(v, 0, .99))
def mos():
    nr, d, rand, l = cellen(700, 51, 1.15, 14); v = .36+.13*l*np.clip(d/4, 0, 1)+.17*np.clip(1-d/6, 0, 1)+.30*(pn(6, 52, 3)-.5)+.26*(pn(100, 53)-.5); return tint([H(x) for x in ('1f3f2b', '2b5633', '3b703a', '528a40', '71a34a', '97bd58')], np.clip(v, 0, .99))
def bed():
    nr, d, rand, l = cellen(240, 61, 1.25, 5); r = np.random.default_rng(62); K = np.array([H(x) for x in ('7f8a80', '9a9478', '6a7f84', 'b3a886', '5d6f68', 'a08a6a', '8fa39a')])[r.integers(0, 7, 240)][nr]; s = (.62+.30*l*np.clip(d/7, 0, 1)+.26*np.clip(rand/6, 0, 1)); s = np.floor(s*7)/7; s = np.where(rand < 1.4, .34, s); return K*s[..., None]
def maak(): return np.concatenate([f().astype(np.float32).clip(0, 1) for f in (gras, bosgrond, aarde, modder, rots, mos, bed, klaver)], 0)
