"""De vlammen: geen vaste vorm die wiebelt, maar tongen die onderaan ontstaan, langs de vlam omhoog lopen en bovenaan oplossen. Elke lus sluit precies."""
import math, numpy as np
from vorm import kromme, eenheid, ruis
LIJN = [(0, 0), (-.13, .3), (-.2, .62), (-.02, .93), (.36, 1.1), (.72, 1.26), (.92, 1.54), (.78, 1.84), (.42, 1.9)]
NS, NA, NT, NV = 60, 24, 6, 3; TS, TA = 9, 8
def straal(s): return np.interp(s, (0, .08, .2, .33, .47, .6, .72, .84, .93, 1), (.05, .14, .32, .43, .4, .32, .23, .155, .095, .012))
def lus(s, t, p=1., zaad=0.):
    """Ruis die met de tijd omhoog stroomt en na één ronde (t = 1) precies terug is."""
    h = (np.asarray(s)*p-t)*math.tau; q = np.stack([np.cos(h)*.75+zaad, np.sin(h)*.75, np.zeros_like(h)+zaad*.7], 1); return ruis(q, (1, 1, 1))
def vlam(t, ronden=2, zaad=0., wild=1.):
    """Punten van één vlam op tijd t (0..1). Vlak van de vlam: x opzij, z omhoog; y is de dikte. Zelfde volgorde op elk moment, dus bruikbaar als vormsleutels."""
    s = np.linspace(0, 1, NS); P = kromme(LIJN, NS); T = eenheid(np.gradient(P, axis=0)); D = np.stack([T[:, 1], -T[:, 0]], 1); tt = t*ronden
    zwaai = (.085*np.sin(math.tau*(1.1*s-tt)+zaad)+.05*np.sin(math.tau*(2*s-t*(ronden+1))+zaad*2))*s**.8*wild; P = P+D*zwaai[:, None]; T = eenheid(np.gradient(P, axis=0)); D = np.stack([T[:, 1], -T[:, 0]], 1)
    r = straal(s); r1 = r*(1+.34*lus(s, tt, 1, zaad+1)*wild); r2 = r*(1+.34*lus(s, tt, 1, zaad+5)*wild); v = []
    for i in range(NS):
        for j in range(NA): a = j/NA*math.tau; c, q = math.cos(a), math.sin(a); w = (r1 if c > 0 else r2)[i]; v.append((P[i][0]+D[i][0]*c*w, q*r[i]*.55, P[i][1]+D[i][1]*c*w))
    for k in range(NT):                                    # tongen
        p = (tt*.5*2/ronden*max(1, ronden-1)+k/NT+zaad*.13) % 1; kant = (1, -1, -1)[k % 3]; u = .05+.5*p; i = min(NS-2, int(u*(NS-1))); f = u*(NS-1)-i; c = P[i]*(1-f)+P[i+1]*f; d = D[i]*kant; tg = T[i]; g = math.sin(math.pi*p)**.7*(.75+.4*((k*7) % 5)/4)*wild**.5; w = (r1 if kant > 0 else r2)[i]
        A = [c+d*w*.45-tg*.1*g, c+d*(w*.95+.06*g)+tg*.12*g, c+d*(w+.12*g)+tg*.36*g, c+d*(w+.04*g)+tg*.68*g]; Q = kromme(A, TS); B = eenheid(np.gradient(Q, axis=0)); br = .15*g*np.array((.9, 1, .98, .88, .72, .54, .36, .17, .02))+.001
        for i2 in range(TS):
            for j in range(TA): a = j/TA*math.tau; v.append((Q[i2][0]+B[i2][1]*math.cos(a)*br[i2], math.sin(a)*br[i2]*.6, Q[i2][1]-B[i2][0]*math.cos(a)*br[i2]))
    for k in range(NV):                                    # vonken
        p = (t*(1+k % 2)+k/NV+zaad*.21) % 1; g = .052*math.sin(math.pi*p)**.6; c = (.15+.8*((k*5+int(zaad*3)) % 7)/7+.1*math.sin(math.tau*p+k), 1.25+1.0*p+.1*k); v += [(c[0]+g*a, g*b, c[1]+g*1.5*e) for a, b, e in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
    return np.array(v, np.float32)
def dwars(): return np.concatenate([np.tile([math.cos(j/NA*math.tau) for j in range(NA)], NS), np.full(NT*TS*TA+NV*6, .9)]).astype(np.float32)
def vlam_vlakken():
    F = [[i*NA+j, (i+1)*NA+j, (i+1)*NA+(j+1) % NA, i*NA+(j+1) % NA] for i in range(NS-1) for j in range(NA)]; n = NS*NA; s = np.linspace(0, 1, NS); S, E = list(np.repeat(s, NA)), [(1-abs(math.cos(j/NA*math.tau))**1.6)*straal(q) for q in s for j in range(NA)]
    for k in range(NT): F += [[n+i*TA+j, n+(i+1)*TA+j, n+(i+1)*TA+(j+1) % TA, n+i*TA+(j+1) % TA] for i in range(TS-1) for j in range(TA)]; S += [.5]*(TS*TA); E += [(.05+.1*(1-i/TS))*(1-abs(math.cos(j/TA*math.tau))) for i in range(TS) for j in range(TA)]; n += TS*TA
    for k in range(NV): F += [[n+a, n+b, n+c] for a, b, c in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5))]; S += [.5]*6; E += [.13]*6; n += 6
    return F, np.array(S, np.float32), np.array(E, np.float32)
