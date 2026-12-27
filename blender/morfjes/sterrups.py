"""Sterrups, naar blender/creatures/sterrups/sterrups_ontwerp.png: een paars rupsje met een bol hoofd, sterren in zijn ogen en op zijn voelsprieten. Een golf loopt door zijn segmenten.
Hier staan ook de vormen voor de hele kosmoslijn: ster en sikkel."""
from anatomie import *
from vonkkuiken import plak, tussen, beide

# ================= gedeeld: ster en sikkel =================
def ster(m, mat, bot, c, r, punten=4, binnen=.32, dik=.08, n=(0, -1, 0), lang=1, extra=.05, draai=0):
    """Ster met een verhoogd hart, aan beide kanten. n: waar hij naar kijkt; lang: hoeveel langer de staande punten zijn."""
    c, n = V(c), V(n).normalized(); w = V((0, 0, 1)); w = w-n*w.dot(n); w = w.normalized() if w.length > .1 else V((0, 1, 0)); u = w.cross(n); N = punten*2; vs = []
    for k in range(N): a = draai+k*math.pi/punten; q = r*(1 if k % 2 == 0 else binnen); vs.append(c+u*q*s_(a)+w*q*c_(a)*(lang if k % 2 == 0 else 1))
    vs += [c+n*dik, c-n*dik]; m.erbij(vs, [f for k in range(N) for f in ([k, (k+1) % N, N], [(k+1) % N, k, N+1])], mat, bot, [extra-.12*(k % 2 == 0) for k in range(N)]+[extra+.25]*2)
def sikkel(R, op=90, dikte_=.5, n=16):
    """Omtrek (u, v) van een maansikkel met straal R; op: graden waar de opening heen wijst (0 = +u, 90 = omhoog); dikte_: 0..1."""
    d = R*dikte_; r = R*.86; t = math.acos(max(-1, min(1, (R*R+d*d-r*r)/(2*R*d)))); b = math.atan2(R*s_(t), R*c_(t)-d); f = math.radians(op); L = [(R*c_(f+t+(math.tau-2*t)*i/n), R*s_(f+t+(math.tau-2*t)*i/n)) for i in range(n+1)]
    return L+[(d*c_(f)+r*c_(f-b-(math.tau-2*b)*i/n), d*s_(f)+r*s_(f-b-(math.tau-2*b)*i/n)) for i in range(1, n)]

# ================= de rups =================
ID, NAAM = 'sterrups', 'Sterrups'
FRAME = (104, 104); PXU = 14.6; VOET = 18; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 4.4, 4.2
KLEUR = dict(huid='13052a 552198 7940bb a56cd9 d7a6f3', seg='13052a 3d0f7f 622aae 8f57d0 b37ee7', buik='2c0b57 a56cd9 d5a0df e5afe6 f2d4ed', gezicht='2c0b57 d5a0df f2d4ed fee8de fff4ee', poot='2c0b57 bb8ad6 e5afe6 f6dcee fff0f0', goud='1f080c c15422 f08f2c faa63c fde069', mond='1f080c 512227 8a2f45 c14a5c e58080') | oogkleuren('2c0b57', 'fde069')
TOON = (.4, .68, .96); HUID = 'gezicht'; LIJN = DRAADKLEUR = '13052a'; PLOOI = .2; ZACHT = (); DRAAD = (); DRADEN = []; NAAD = [('poot', ('buik', 'seg', 'huid'))]; GEWICHT = dict(goud=1.7)
globals().update(oogset('rond', '2c0b57', 'fff6c8', '3d0f7f', 'faa63c', 'fde069'))
OOGMAAT = (7, 7); OOGPATROON = dict(open=['..NNN..', '.NNCNN.', 'NNNCNNN', 'NCCWCCN', 'NNCCCNN', '.NCNCN.', '..NNN..'], half=['.......', '.......', 'NNNNNNN', 'NCCWCCN', 'NNCCCNN', '.NCNCN.', '..NNN..'], dicht=['.......', '.......', '.......', 'N.....N', 'NN...NN', '.NNNNN.', '.......'], blij=['.......', '.......', '.NNNNN.', 'NN...NN', 'N.....N', '.......', '.......'], knijp=['.......', 'NN.....', '..NNN..', '....NNN', '..NNN..', 'NN.....', '.......'])
SNUIT = dict(delen=('mond',), onder='gezicht', breed=5, kleur=dict(N='3a1030', R='c14a5c', P='f08c8c'))
SNUITPATROON = dict(open=['NNNNN', 'NRPRN', '.NNN.'], groot=['NNNNN', 'NRRRN', 'NPPPN', '.NNN.'], dicht=['N...N', '.NNN.'])
SEG = [('lijf', -.38, 1.12, (.84, .52, .74)), ('rug1', .15, .95, (.96, .5, .84)), ('rug2', .68, .8, (.93, .47, .7)), ('rug3', 1.18, .69, (.84, .45, .59)), ('rug4', 1.62, .6, (.7, .43, .5))]
L = Kruiper(midden=(-.3, 1.1), kop=(-.65, 1.5), kruin=(-.9, 2.75), poten=[((.4, -.5, .8), (.56, -.62, .46), (.42, -.62, .14)), ((.46, .15, .8), (.66, .12, .46), (.5, .1, .14)), ((.46, .75, .75), (.66, .72, .44), (.5, .7, .14)), ((.38, 1.3, .7), (.56, 1.27, .42), (.42, 1.25, .14))], rug=[(-.1, 1.05), (.45, .98), (.95, .87), (1.4, .77), (1.95, .72)], pas=.74, til=.24, aanval='ram', intrek=.12, golf=.07,
            extra={'arm.L': ((.55, -.62, 1.25), (.4, -1.02, .98), 'lijf'), 'sprieten': ((0, -.85, 2.65), (0, -.85, 3.0), 'kop')} | keten('spriet.L', [(.36, -.85, 2.62), (.42, -.85, 3.05), (.62, -.85, 3.45)], 'sprieten') | {'ster.L': ((.66, -.85, 3.66), (.66, -.85, 4.0), 'spriet2.L')})
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'spriet', 3, .28, 11, 1)
W = (0, -14, -46, 26, 0, -26, 46, 14); DRAAIMEE = {'sprieten': W, 'ster.L': (0, -18, -34, 16, 0, -16, 34, 18), 'ster.R': (0, -18, -34, 16, 0, -16, 34, 18)}   # sprieten uiteen, sterren plat naar de camera
def bouw(m):
    for i, (b, y, z, r) in enumerate(SEG):
        m.bol(lambda p, z=z, r=r, i=i: 'buik' if p.z < z-.36*r[2] or i == 0 and p.y < -.55 and abs(p.x) < .6 else 'seg', b, (0, y, z), r, n=40, extra=lambda p, y=y, r=r, z=z: .14*(p.z > z+.3*r[2])-(.62 if i and p.y-y < -.3*r[1] or i < 4 and p.y-y > .6*r[1] else 0)+.06)
        k = .62
        for x in (1, -1):                                  # een gouden ster op elke zij
            u = V((x*s_(math.pi*k), 0, -c_(math.pi*k)+.0)); q = V((r[0]*u.x, y, z+r[2]*u.z)); g = V((u.x/r[0], 0, u.z/r[2])).normalized(); ster(m, 'goud', b, q+g*.02, .2-.012*i, n=g, dik=.07, binnen=.36)
        if 0 < i < 4: u = V((0, .45, .89)); g = V((0, u.y/r[1], u.z/r[2])).normalized(); ster(m, 'goud', b, V((0, y+r[1]*u.y, z+r[2]*u.z))+g*.02, .22, n=g, dik=.07, binnen=.36)
    ster(m, 'goud', 'rug4', (0, 2.03, .72), .28, n=(0, 1, .35), dik=.07, binnen=.34)
    # hoofd met een hartvormig gezicht
    def hoofd(p):
        x = abs(p.x)
        if p.y < -1.0 and (((x-.46)/.46)**2+((p.z-2.02)/.42)**2 < 1 or (x/.86)**2+((p.z-1.74)/.4)**2 < 1): return 'gezicht'
        return 'buik' if p.z < 1.72 else 'huid'
    m.lijf([((0, -.9, 2.05), (1.17, 1.02, .84)), ((0, -.95, 1.75), (1.08, .94, .58))], hoofd, 'kop', lambda p: .08 if hoofd(p) == 'huid' else .12, voxel=.05)
    ogen(m, .5, 2.0, .24, .26, draai=.4, uit=-.02); m.ankers['snuit'] = m.voor(0, 1.72); m.bol('mond', 'kop', m.voor(0, 1.64), (.13, .05, .08), n=10)
    for x, z in kant:
        m.buis('goud', ['kop', 'spriet1'+z, 'spriet2'+z], [zij(x, p) for p in glad([(.36, -.85, 2.6), (.38, -.85, 2.95), (.48, -.85, 3.25), (.64, -.85, 3.5)], 9)], [.12, .115, .11, .105, .1, .1, .1, .1, .09], 10, extra=-.05)
        ster(m, 'goud', 'ster'+z, zij(x, (.66, -.85, 3.66)), .47, 5, .64, .2, extra=.02, draai=.12*x)
        m.buis('buik', 'arm'+z, [zij(x, (.58, -.6, 1.2)), zij(x, (.46, -.95, 1.02))], [.17, .15], 10); m.bol('poot', 'arm'+z, zij(x, (.42, -1.02, .98)), .19, n=14, extra=.08)
        for i, g in enumerate(L.poten_, 1): m.buis('buik', [f'dij{i}{z}', f'scheen{i}{z}'], [zij(x, g[0]), zij(x, g[1])], [.2, .18], 10, extra=-.1); m.bol('poot', f'voet{i}{z}', zij(x, g[2]+V((0, -.04, .06))), (.21, .23, .2), n=14, extra=.05)
ANIM = dict(STANDAARD)
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; R = L.R; mt = lambda g: [h.maat('ster'+z, g, g, g) for x, z in kant]
    if naam == 'rust': h.paar('spriet1', y=5*s_(f), x=4*s_(2*f)); mt(1+.07*s_(2*f)); h.paar('arm', x=6*s_(2*f)); [h.maat(b, 1+.02*s_(2*f-i), 1, 1+.02*s_(2*f-i)) for i, b in enumerate(R)]
    elif naam == 'loop': [h.schuif(b, z=.07*s_(f+i*1.6), y=-.11*(1-c_(f+i*.45))/2) for i, b in enumerate(R)]; h.schuif('kop', y=.13*s_(f), z=.04*s_(f)); h.paar('spriet1', x=5*s_(2*f), y=4*s_(f)); h.bij('arm.L', x=16*s_(f)); h.bij('arm.R', x=-16*s_(f)); h.bij('kop', x=-4*s_(f))      # het achterlijf trekt in, daarna schuift de kop vooruit
    elif naam == 'aanval': g = K(t, (0, 0), (.26, -1), (.56, 1.3), (.8, .3), (1, 0)); h.paar('spriet1', x=20*g, y=-7*g); h.paar('spriet2', x=9*g); [h.bij('ster'+z, x=-24*g) for x, z in kant]; mt(K(t, (0, 1), (.3, .85), (.56, 1.4), (1, 1))); [h.schuif(b, y=-.1*g*(i+1)/3) for i, b in enumerate(R)]; h.paar('arm', x=-40*max(0, g))   # de sterren zwiepen naar voren
    elif naam == 'geraakt': g = K(t, (0, .5), (.25, 1), (.6, .7), (1, 0)); [h.schuif(b, y=-.09*g) for b in R]; h.paar('spriet1', x=-26*g, y=14*g); mt(1-.2*g); h.paar('arm', x=-50*g)
    elif naam == 'winst': r = max(0, s_(2*f)); h.paar('arm', x=-60-20*s_(4*f), y=-14); h.paar('spriet1', y=10*s_(4*f)); mt(1.1+.12*s_(4*f)); [h.bij('ster'+z, y=x*72*u) for x, z in kant]                    # de sterren draaien rond
    elif naam == 'slaap': b = (1-c_(f))/2; h.paar('spriet1', x=-8, y=24); h.paar('spriet2', x=-6, y=30-3*b); mt(.86+.05*b); [h.bij(q, z=11) for q in R]; h.paar('arm', x=-14); h.bij('kop', y=5)
