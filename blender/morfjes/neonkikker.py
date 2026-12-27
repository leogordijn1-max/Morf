"""Neonkikker (neonkikker), naar blender/creatures/neonkikker/neonkikker_ontwerp.png: knalroze gestippelde kikker met gele tenen. Hipt, springt en blaast zijn keel op."""
from gifvisje import *
ID, NAAM = 'neonkikker', 'Neonkikker'
FRAME = (144, 128); PXU = 18.6; VOET = 26; HOOGTE, BREEDTE = 3.8, 5.0
KLEUR = GIF | dict(paarsb=GIF['paars'], rozeb=GIF['roze'], lip='07050b 2c0b3d 4c1460 651e78 8a3aa0', neus='07050b 07050b 3c0c52 5a1a6e 8a3aa0', oogbol='07050b 63850b a3c307 d3ea0e eaff5a') | oogkleuren('07050b', 'd3ea0e')
LIJN = DRAADKLEUR = '07050b'; PLOOI = .27; NAAD = [(a, ('paars', 'roze', 'buik')) for a in ('geel', 'paarsb', 'rozeb')]+[('geel', ('paarsb', 'rozeb'))]; GEWICHT = dict(roze=1.15, geel=1.3, lip=1.5)
OOGMAAT = (8, 8); OOGKLEUR = '07050b fcfcfc 07050b 88a00b d3ea0e 07050b'
OOGPATROON = dict(open=['..NNNN..', '.NCCCCN.', 'NCCNCCCN', 'NCNNNNCN', 'NCCNNNCN', 'NBCCNCBN', '.NBBBBN.', '..NNNN..'], half=['........', '........', '.NNNNNN.', 'NNNNNNNN', 'NCCNNNCN', 'NBCCNCBN', '.NBBBBN.', '..NNNN..'], dicht=['........', '........', '........', '........', 'N......N', 'NN....NN', '.NNNNNN.', '........'], blij=['........', '........', '.NNNNNN.', 'NN....NN', 'N......N', '........', '........', '........'], knijp=['........', 'NNN.....', '..NNN...', '....NNN.', '....NNN.', '..NNN...', 'NNN.....', '........'])
SNUIT = dict()
class Kikker(Viervoeter):
    stand = 1
    def poten(s, h, voor=((0, 0, 0),)*2, achter=((0, 0, 0),)*2, pv=(0, 0), pa=(0, 0)): Viervoeter.poten(s, h, tuple(tuple(V(q)+V((0, d*s.stand, 0))) for q, d in zip(voor, (.18, -.3))), achter, pv, pa)
L = Kikker(borst=(-.45, 1.45), heup=(.95, .95), nek=(-.55, 1.65), kop=(-.75, 2.0), kruin=(-1.2, 2.9), voor=[(.72, -.5, 1.35), (1.02, -.3, .85), (.98, -.72, .3), (1.02, -1.05, .1)], achter=[(.62, 1.15, .75), (1.25, .15, 1.2), (1.3, .95, .3), (1.42, .6, .1)], buik=.45, gang='hop', zwaar=.15, kin=1.15, extra={'keel': ((0, -.95, 1.55), (0, -1.35, 1.3), 'borst')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = {}; DRAAIMEE = {}
def bouw(m):
    st = stippen([((0, -.05, 2.15), (.22, .2, .4)), ((0, .45, 1.95), (.33, .4, .4)), ((0, 1.3, 1.45), (.24, .24, .24)), ((0, 1.7, .95), .15)]+[(zij(x, p), r) for x in (1, -1) for p, r in (((.62, .05, 1.82), (.24, .34, .28)), ((.8, -.35, 1.7), .17), ((.62, .85, 1.5), .19), ((.86, .3, 1.35), .15))])
    def romp(p): return 'buik' if p.y < -.42 and abs(p.x) < .62-.35*max(0, 1.3-p.z) and .82 < p.z < 1.95 else 'roze' if st(p) else 'paars'
    m.lijf([((0, .95, 1.0), (.86, .8, .62)), ((0, .3, 1.3), (.84, .8, .68)), ((0, -.35, 1.5), (.88, .66, .66)), ((0, -.7, 1.55), (.68, .5, .5)), ((0, -.4, 1.95), (.86, .66, .48))], romp, ['heup', 'borst'], lambda p: .06, voxel=.055)
    m.bol('buik', 'keel', (0, -.98, 1.68), (.64, .48, .4), n=20, extra=.02)
    # kop: plat en breed, neus roze, grote ogen bovenop
    kst = stippen([((0, -1.55, 2.5), (.42, .75, .4)), ((0, -.75, 2.72), (.3, .3, .2))]+[(zij(x, p), r) for x in (1, -1) for p, r in (((.85, -.62, 2.05), .14), ((.6, -.8, 2.98), (.4, .45, .2)), ((.62, -.4, 2.62), (.24, .2, .24)))])
    def hoofd(p):
        lijn_ = 2.17+.05*c_(p.x*2.2)-.1*max(0, abs(p.x)-.4)
        return 'buik' if p.z < lijn_ and p.y < -.45 else 'lip' if p.z < lijn_+.05 and p.y < -.5 else 'roze' if kst(p) else 'paars'
    m.lijf([((0, -.75, 2.2), (.92, .72, .5)), ((0, -1.25, 2.22), (.8, .58, .42)), ((0, -1.5, 2.24), (.56, .4, .33)), ((.62, -.85, 2.62), (.4, .4, .42)), ((-.62, -.85, 2.62), (.4, .4, .42))], hoofd, 'kop', lambda p: .06, voxel=.045, glad=5)
    for k_, e in ((1, 'l'), (-1, 'r')):
        n = V((k_*.55, -.84, .08)).normalized(); C = V((k_*.72, -1.06, 2.66)); u = V((-n.y, n.x, 0)).normalized(); D = Matrix((u, n, V((0, 0, 1)))).transposed(); m.bol('roze', 'kop', C-n*.13+V((0, 0, .03)), (.42, .25, .37), D, 20, .02); m.bol('oog'+e, 'kop', C+n*.06, (.32, .16, .32), D, 20); m.bol('iris'+e, 'kop', C+n*.16, (.25, .1, .25), D, 18); m.bol('glans'+e, 'kop', C+n*.24, (.09, .04, .1), D, 8)
    for x in (.16, -.16): m.bol('neus', 'kop', m.voor(x, 2.34), (.045, .05, .04), n=8)
    for x, z in kant:
        va, ac = ['boven'+z, 'onder'+z, 'voorpoot'+z], ['dij'+z, 'scheen'+z, 'achterpoot'+z]; Z = lambda *q: [zij(x, p) for p in q]
        vs_ = stippen([(zij(x, p), r) for p, r in (((.98, -.6, 1.32), (.26, .3, .17)), ((1.2, -.45, .95), (.16, .3, .12)), ((1.1, -.8, .62), .13), ((1.05, -.95, .4), .08))]); poot(m, lambda p, q=vs_: 'roze' if q(p) else 'paars', va, Z((.72, -.45, 1.4), (1.04, -.38, .88), (1.0, -.75, .24)), [.32, .22, .17], extra=.06, n=16)
        ds = stippen([(zij(x, p), r) for p, r in (((1.68, .45, 1.2), (.25, .27, .26)), ((1.3, .05, 1.58), (.22, .24, .12)), ((1.62, .9, .95), .14), ((1.2, 1.4, 1.05), (.32, .3, .24)), ((1.55, .1, .85), .13), ((1.0, .7, 1.45), .13), ((1.45, -.12, 1.25), (.2, .22, .22)), ((1.2, .5, .75), (.25, .3, .16)))])
        m.lijf([(zij(x, (1.08, .85, .95)), (.46, .62, .5)), (zij(x, (1.28, .4, 1.17)), (.4, .48, .46)), (zij(x, (1.3, .08, 1.08)), (.3, .3, .38))], lambda p, q=ds: 'rozeb' if q(p) else 'paarsb', 'dij'+z, .06, voxel=.055, glad=5)
        ss = stippen([(zij(x, (1.42, .6, .72)), .15), (zij(x, (1.45, .85, .5)), .1)]); poot(m, lambda p, q=ss: 'rozeb' if q(p) else 'paarsb', ac[1:], Z((1.25, .1, .85), (1.3, .55, .6), (1.3, .92, .24)), [.28, .24, .17], extra=.04, n=14)
        for a, b in (((1.0, -.8, .2), (.68, -1.3, 0)), ((1.02, -.82, .2), (1.0, -1.42, 0)), ((1.04, -.8, .2), (1.36, -1.25, 0)), ((1.05, -.72, .18), (1.5, -.9, 0))): teen(m, 'voorpoot'+z, zij(x, a), zij(x, b), .115)
        for a, b in (((1.3, .85, .18), (1.18, .25, 0)), ((1.34, .85, .18), (1.55, .3, 0)), ((1.36, .9, .18), (1.88, .6, 0))): teen(m, 'achterpoot'+z, zij(x, a), zij(x, b), .125)
ANIM = dict(STANDAARD, loop=dict(n=10, fps=13, richtingen=8))
def houding(h, naam, k, n):
    f = k/n*math.tau; t = k/max(1, n-1); u = k/n; L.stand = 1 if naam in ('rust', 'geraakt', 'winst') else 0; L.beweeg(h, naam, k, n); keel = lambda a: h.maat('keel', 1+a, 1+a, 1+a)
    if naam == 'rust': keel(.16*max(0, s_(4*f)))                                                                # keel pompt snel
    elif naam == 'aanval': keel(.25*K(t, (0, 0), (.22, 1), (.4, 0)))
    elif naam == 'geraakt': keel(.2*K(t, (0, 1), (.4, .3), (1, 0)))
    elif naam == 'winst': keel(.42*max(0, s_(2*f+1.5)))                                                        # kwaakt met een opgeblazen keel
    elif naam == 'slaap': keel(-.6+.06*(1-c_(f))/2); h.schuif('keel', y=.25, z=-.3)
