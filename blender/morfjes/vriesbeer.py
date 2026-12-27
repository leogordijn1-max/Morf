"""Vrieswelp (vriesbeer), naar blender/creatures/vriesbeer/vrieswelp_ontwerp.png: een pluizig ijsbeertje dat zit, met een boog blauwe kristallen op zijn rug.
Zit in rust, komt overeind om te lopen (STA). De ijsvormen hier gebruiken Kristalbeer en Gletsjerreus ook."""
from anatomie import *
from werkplaats import ruis
import random
ID, NAAM = 'vriesbeer', 'Vrieswelp'
FRAME = (96, 96); PXU = 12; VOET = 16; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.6, 4.8
IJS = dict(ijs='0a2968 0355bd 0793eb 1bcaf8 89f7fb', ijsd='0a2968 0a3d89 0355bd 0793eb 1bcaf8', ijsl='0a2968 0793eb 1bcaf8 89f7fb e7fcfb')
KLEUR = dict(vacht='02062b 5fa9c8 a6d6de d8f1ed f2fdf6', schaduw='02062b 286ba1 4a95be 9cd3dc b1dde1', oor='0e3e80 096bcb 1bcaf8 1bcaf8 6fe2fb', neus='02062b 02062b 0c1e4f 1c3468 525873', mond='02062b 8a3560 c04c7c ee7fa0 f7a8bd') | IJS | oogkleuren('02062b', '1bcaf8')
TOON = (.44, .76, .97); HUID = 'vacht'; LIJN = DRAADKLEUR = '02062b'; PLOOI = .26; ZACHT = ('vacht', 'schaduw'); DRAAD = (); DRADEN = []; NAAD = [('ijs', ('vacht',)), ('ijsd', ('vacht',))]; GEWICHT = dict(neus=2, oor=1.5, ijs=1.3, ijsl=1.4, ijsd=1.2)
globals().update(oogset('rond', '02062b', 'ffffff', '0c1e4f', '096bcb', '1bcaf8')); OOGPATROON = dict(OOGPATROON, open=['.NNNN.', 'NWWDDN', 'NWNNBN', 'NBNNCN', 'NBCCCN', '.NNNN.'], half=['......', 'NNNNNN', 'NBNNCN', 'NBCCCN', '.NNNN.', '......'])
SNUIT = dict(delen=('neus', 'mond'), onder='vacht', breed=11, kleur=dict(H='525873', N='02062b', R='c04c7c', P='ee7fa0'))
SNUITPATROON = dict(open=['...HNNN....', '....NNN....', '.N...N...N.', '..NNNNNNN..', '...NRRRN...', '...NPPPN...', '....NNN....'], groot=['...HNNN....', '....NNN....', '.NNNNNNNNN.', '..NRRRRRN..', '..NRPPPRN..', '...NPPPN...', '....NNN....'], dicht=['...HNNN....', '....NNN....', '.N...N...N.', '..NNN.NNN..'])

# ================= ijs en vacht, voor de hele lijn =================
def kristal(m, bot, a, b, r, zijden=6, buik=.38, draai=0):
    """Geslepen kristal van a naar punt b; de facetten wisselen licht en donker, zodat hij ook klein leest."""
    a, b = V(a), V(b); t = (b-a).normalized(); w = V((0, 0, 1)) if abs(t.z) < .9 else V((0, 1, 0)); u = t.cross(w).normalized(); w = u.cross(t); vs = [a-t*r*.3]; g = lambda i, q, s: a.lerp(b, q)+(u*c_(draai+i*math.tau/zijden)+w*s_(draai+i*math.tau/zijden))*r*s
    for q, s in ((0, .62), (buik, 1)): vs += [g(i, q, s) for i in range(zijden)]
    vs.append(b); n = zijden; f, M, top = [], [], len(vs)-1; W = ('ijsl', 'ijs', 'ijsd')
    for i in range(n): j = (i+1) % n; f += [[0, 1+j, 1+i], [1+i, 1+j, 1+n+j, 1+n+i], [1+n+i, 1+n+j, top]]; M += ['ijsd', W[(i+1) % 3], W[i % 3]]
    m.erbij(vs, f, M, bot, .05)
def ruit(m, bot, c, uit, breed, hoog, dik=.12, op=(0, 0, 1), scheef=0):
    """Platte geslepen ruit op de vacht. uit: richting van het lijf af; scheef: graden gedraaid."""
    c, n = V(c), V(uit).normalized(); w = V(op); w = (w-n*w.dot(n)).normalized(); w = Matrix.Rotation(math.radians(scheef), 3, n) @ w; u = w.cross(n)
    m.erbij([c+n*dik, c+w*hoog, c+u*breed, c-w*hoog, c-u*breed, c-n*dik*2], [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 1], [5, 2, 1], [5, 3, 2], [5, 4, 3], [5, 1, 4]], ['ijs', 'ijsd', 'ijs', 'ijsl', 'ijsd', 'ijsd', 'ijsd', 'ijsd'], bot, .05)
def tint(hoog, basis=.12, val=.26, s=2.6): return lambda p: basis+.06*ruis(p, s)-val*max(0, 1-p.z/hoog)   # vacht: onderaan in de schaduw
def pels(m, mat, bot, a, b, r, dik=.5, op=(0, 0, 1), extra=0, zak=0):
    """Vachtpluk met een donkere wortel, zodat lagen los van elkaar te zien zijn."""
    pluk(m, mat, bot, a, b, r, dik, op, [extra+q for q in (-.3, -.24, -.14, -.05, 0, .04, .05)], zak)
def krans(m, mat, bot, c, straal, aantal, lengte, r, van=0, tot=360, uit=.35, extra=0, zaad=1, dik=.55):
    """Laag hangende vachtplukken rond punt c. straal: (x, y); van/tot in graden (0 = links +X, 270 = voor); uit: hoeveel ze naar buiten wijzen."""
    R = random.Random(zaad); c = V(c)
    for i in range(aantal):
        a = math.radians(van+(tot-van)*(i+(.5 if tot-van >= 360 else 0))/(aantal if tot-van >= 360 else max(1, aantal-1))); d = V((c_(a), s_(a), 0)); p = c+V((d.x*straal[0], d.y*straal[1], 0)); l = lengte*(.85+.35*R.random()); q = (d*uit-V((0, 0, 1))).normalized()
        pels(m, mat, bot, p-q*l*.25-d*r*.25, p+q*l, r, dik, tuple(d), extra=extra)

STA = 0                                                   # 0 = zit, 1 = staat op vier poten
class Welp(Viervoeter):
    sta = 0
    def poten(s, h, voor=((0, 0, 0),)*2, achter=((0, 0, 0),)*2, pv=(0, 0), pa=(0, 0)):
        q = s.sta
        if q: P = h.rig.pose.bones['lijf']; h.bij('lijf', x=21*q); P.location += P.bone.matrix_local.to_3x3().inverted() @ V((0, 0, .3*q)); h.bij('nek', x=-15*q); h.bij('kop', x=-5*q)
        achter = tuple(tuple(V(a)+V((-.22*q, .25*q, 0))) for a in achter); Viervoeter.poten(s, h, voor, achter, pv, pa)
L = Welp(borst=(-.35, 1.5), heup=(.85, .95), nek=(-.3, 1.75), kop=(-.45, 2.15), kruin=(-.6, 3.6), voor=[(.55, -.4, 1.45), (.6, -.25, .8), (.56, -.55, .22), (.56, -.95, .12)], achter=[(1.0, .95, .95), (1.2, .1, 1.0), (1.25, .95, .24), (1.25, .35, .12)], buik=.25, zwaar=.1, stap=.75, til=.26, kin=.85,
         extra=keten('oor.L', [(.85, -.4, 3.2), (1.12, -.35, 3.85)], 'kop') | {'staart': ((0, 1.6, .55), (0, 2.05, .5), 'heup'), 'kam': ((0, .75, 1.9), (0, 1.1, 2.5), 'borst')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'oor', 3.4, .3, 16, 1) | {'staart': (3.5, .35, 20)}

def bouw(m):
    V_ = tint(1.8, .02, .24)
    m.lijf([((0, -.25, 1.45), (.92, .72, .75)), ((0, .45, 1.2), (1.12, .95, .98)), ((0, .85, .85), (1.2, .95, .82)), ((0, .3, 1.75), (.92, .8, .62))], lambda p: 'schaduw' if p.y < -.3 and p.z < 1.15 or p.z < .3 else 'vacht', ['heup', 'borst'], V_)
    # kraag en ruggenplukken
    krans(m, 'vacht', ['borst', 'nek'], (0, -.25, 1.78), (1.0, .8), 9, .62, .34, 180, 360, .4, .14); krans(m, 'vacht', 'borst', (0, -.35, 1.45), (.5, .74), 5, .62, .3, 220, 320, .1, .1, 2)
    krans(m, 'vacht', ['borst', 'heup'], (0, .25, 2.0), (.95, .75), 9, .5, .32, 5, 175, .7, .08, 3)
    for i in range(5): a = math.radians(35+27.5*i); d = V((c_(a), s_(a)*.5, 0)); pels(m, 'vacht', 'staart', V((0, 1.55, .72))+d*.1, V((0, 1.95, .5))+V((d.x*.5, .12, -.28+.1*abs(i-2))), .24, .8, (0, 1, .4), extra=.2)
    m.bol('vacht', 'staart', (0, 1.75, .6), (.36, .32, .32), extra=.2)
    # kristallen in een boog
    for x, y, z, l, r in ((0, .95, 2.22, .66, .32), (.46, .98, 2.05, .5, .26), (-.46, .98, 2.05, .5, .26), (.86, 1.0, 1.82, .5, .24), (-.86, 1.0, 1.82, .5, .24), (0, 1.38, 1.82, .5, .26)): d = V((x*.6, .85, .5)).normalized(); kristal(m, 'kam', V((x, y, z))-d*.12, V((x, y, z))+d*l, r, 6, .42, .3)
    # kop
    def hoofd(p): return 'vacht'
    m.lijf([((0, -.62, 2.75), (1.2, 1.08, .98)), ((.55, -.75, 2.4), (.72, .8, .6)), ((-.55, -.75, 2.4), (.72, .8, .6)), ((0, -1.5, 2.36), (.5, .48, .36))], hoofd, 'kop', lambda p: .16+.05*ruis(p, 3)-.3*max(0, (2.35-p.z)), voxel=.05, glad=8)
    for x, z in kant:
        for a, b, r in (((1.05, -.75, 2.6), (1.52, -.5, 2.6), .26), ((1.0, -.7, 2.3), (1.52, -.4, 2.12), .3), ((.8, -.75, 2.0), (1.2, -.5, 1.68), .3), ((.95, -.2, 2.6), (1.32, .32, 2.3), .32), ((.7, .15, 2.45), (.9, .72, 2.0), .34)): pels(m, 'vacht', 'kop', zij(x, a), zij(x, b), r, .7, (x*.3, -1, .2), extra=.14)
        O = V((x*1.0, -.38, 3.5)); D = Matrix.Rotation(x*.55, 3, 'Z'); m.bol('vacht', 'oor1'+z, O, (.44, .32, .45), D, 18, .16); m.bol('oor', 'oor1'+z, O+D@V((0, -.25, -.04)), (.23, .13, .24), D, 14, .1)
    for x in (-.35, 0, .35): pels(m, 'vacht', 'kop', (x, .1, 2.3), (x*1.1, .52, 1.9), .28, .6, (0, 1, .3), extra=.14)
    ogen(m, .57, 2.83, .24, .27, .35); m.ankers['snuit'] = m.voor(0, 2.62); m.bol('neus', 'kop', m.voor(0, 2.5, -.03), (.21, .14, .13), n=12); m.bol('mond', 'kop', m.voor(0, 2.12, -.02), (.2, .1, .13), n=12)
    # poten: zware bouten, korte voorpoten, voetjes met tenen
    for x, z in kant:
        poot(m, 'vacht', ['boven'+z, 'onder'+z, 'voorpoot'+z], [zij(x, p) for p in ((.5, -.35, 1.35), (.56, -.42, .8), (.56, -.55, .2))], [.44, .37, .35], extra=tint(1.2, .13, .2)); voet(m, 'vacht', 'voorpoot'+z, (x*.56, -.72), (.4, .42, .2), 3, 'vacht', .34, .06)
        m.bol('vacht', 'dij'+z, (x*1.08, .72, .82), (.52, .78, .66), n=22, extra=tint(1.1, .16, .3)); poot(m, 'vacht', ['dij'+z, 'scheen'+z, 'achterpoot'+z], [zij(x, p) for p in ((1.05, .6, .8), (1.18, .75, .5), (1.22, .85, .2))], [.42, .34, .3], extra=0); voet(m, 'vacht', 'achterpoot'+z, (x*1.24, .55), (.36, .5, .2), 3, 'vacht', .34, .06)
        for i in (-1, 0, 1): m.buis('schaduw', 'voorpoot'+z, [(x*.56+(i-.0)*.14+.07*(i < 1)*0, -1.12, .24), (x*.56+i*.14, -1.17, .06)], [.02, .025], 5, extra=-.3)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    f = k/n*math.tau; t = k/max(1, n-1); u = k/n; L.sta = dict(loop=1, aanval=K(t, (0, 0), (.3, .5), (.45, 1), (.7, 1), (1, 0)), geraakt=.3*K(t, (0, 0), (.3, 1), (1, 0)), winst=.0).get(naam, 0); L.beweeg(h, naam, k, n)
    if naam == 'rust': h.bij('oor1.L', y=K(u, (.3, 0), (.36, 14), (.42, 0))); h.bij('oor1.R', y=-K(u, (.7, 0), (.76, 14), (.84, 0))); h.bij('staart', z=9*s_(2*f)); a = (1-c_(2*f))/2; h.maat('kam', *(1+.06*a,)*3)
    elif naam == 'loop': h.bij('staart', z=16*s_(f)); [h.bij('oor1'+z, x=8*s_(2*f)) for x, z in kant]
    elif naam == 'aanval': h.maat('kam', *(1+.35*K(t, (.1, 0), (.4, 1), (.75, .8), (1, 0)),)*3); [h.bij('oor1'+z, x=K(t, (0, 0), (.4, 30), (.7, 20), (1, 0))) for x, z in kant]
    elif naam == 'geraakt': [h.bij('oor1'+z, x=30*(1-t), y=x*20*(1-t)) for x, z in kant]
    elif naam == 'winst': h.bij('staart', z=22*s_(4*f)); [h.bij('oor1'+z, y=x*8*s_(2*f)) for x, z in kant]; h.maat('kam', *(1.08+.08*s_(2*f),)*3)
    elif naam == 'slaap': [h.bij('oor1'+z, y=x*14, x=8) for x, z in kant]
