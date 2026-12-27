"""Titanridder, naar blender/creatures/titanridder/titanridder_ontwerp.png: rechtopstaande keverridder met een gewei van staal, zeisarmen en dekschilden als mantel. Zwaar en beheerst; hij slaat om en om met zijn zeisen."""
from anatomie import *
from klinklarf import schaal, schild, nagel, hoorn, oogvorm
ID, NAAM = 'titanridder', 'Titanridder'
FRAME = (168, 156); PXU = 18.8; VOET = 24; GROND = 1; HOEK = 17; HOOGTE, BREEDTE = 5.7, 5.4
KLEUR = dict(huid='060107 110728 211223 362138 514063', staal='0c0413 5e4c71 857796 a59ab3 d1cad4', staald='0c0413 362138 4a3a5c 69597e 9586a3', koper='350b0c 661a10 b43e18 e06926 f1a55a', kaak='0c0413 69597e 9586a3 bab1c4 ebe7ea', doek='0c0413 1b103e 291b53 2c2577 40389a', gloed='350b0c b43e18 f08a1a ffb43a ffe08a', diep='060107 0c0413 110728 1b103e 291b53') | oogkleuren('350b0c', 'ff9a1e')
TOON = (.42, .72, .97); HUID = 'huid'; LIJN = DRAADKLEUR = '0c0413'; PLOOI = .28; ZACHT = (); DRAAD = (); DRADEN = []; NAAD = [('kaak', ('huid', 'staal', 'staald', 'doek', 'koper')), ('staal', ('huid', 'doek', 'staald'))]; GEWICHT = dict(koper=1.25, gloed=1.4)
globals().update(oogset('streng', '350b0c', 'ffffff', '661a10', 'f08a1a', 'ffc84a'))
globals().update(oogvorm(4, 3, open=['BN..', 'CCBN', '.BCC'], half=['....', 'BBN.', '.BCC'], dicht=['....', 'NNNN', '....'], blij=['.BB.', 'B..B', '....'], knijp=['BB..', '..BB', 'BB..']))
L = Tweevoeter(bekken=(.12, 2.15), borst=(.02, 2.7), nek=(-.05, 3.3), kop=(-.12, 3.42), kruin=(-.3, 4.0), been=[(.48, .15, 2.1), (.72, -.2, 1.4), (.86, .15, .42), (.95, -.55, .14)], arm=[(.92, .02, 3.05), (1.2, .1, 2.5), (1.36, -.12, 2.02), (1.62, -.6, .9)], vleugel=[(.4, .5, 3.15), (1.1, 1.0, 2.7), (1.55, 1.3, 1.7)], zwaar=.6, aanval='sla', winst='brul', slaapvleugel=(-8, .12), extra={'hoorn.L': ((.26, -.12, 3.75), (1.05, -.12, 4.7), 'kop')} | keten('slip', [(0, -.15, 2.1), (0, -.15, 1.6), (0, -.12, 1.1)], 'lijf'))
BOT, VOETEN = L.BOT, L.VOETEN; NAVEER = veren(BOT, 'slip', 2.4, .35, 20, 1)
DRAAIMEE = {'hoorn.L': (0, -30, 76, 42, 0, -42, 66, 30), 'hoorn.R': (0, -30, -66, 42, 0, -42, -76, 30)}
def bouw(m):
    def romp(p):
        ax = abs(p.x)
        if p.y < -.05 and ax < .5-.42*max(0, 2.78-p.z):
            v = p.z-.62*ax; q = (v-1.86)/1.16               # punten van de pijlen wijzen omlaag
            if 0 < q < 1: k = q*6; return ('staal' if k < 2 else 'gloed' if k < 4 else 'staal') if k % 1 > .36 else 'koper'
        if p.y > .3 and ax < .3: v = (p.z-.5*ax)*2.4; return 'koper' if v % 1 < .28 else 'staal'
        return 'huid'
    m.lijf([((0, .05, 2.9), (.72, .5, .46)), ((0, .08, 2.5), (.4, .36, .42)), ((0, .1, 2.1), (.48, .4, .3)), ((0, -.02, 3.3), (.3, .3, .24))], romp, ['lijf', 'borst'], lambda p: .06, voxel=.05, glad=8)
    m.buis('staald', ['borst', 'nek'], [(0, .05, 3.2), (0, .02, 3.36), (0, -.02, 3.5)], [(.46, .42), (.42, .38), (.3, .3)], 16)
    schild(m, 'doek', 'doek', ['slip1', 'slip2'], 1, [(0, -.32, 2.1), (0, -.36, 1.7), (0, -.3, 1.18)], [.34, .3, .02], (0, -1, 0)); schild(m, 'doek', 'doek', ['slip1', 'slip2'], 1, [(0, .42, 2.1), (0, .5, 1.7), (0, .45, 1.2)], [.34, .3, .02], (0, 1, 0)); schild(m, 'staal', 'koper', 'lijf', 1, [(0, -.42, 2.2), (0, -.48, 1.95), (0, -.44, 1.62)], [.3, .24, .03], (0, -1, 0), .5)
    # helm met snavel, vizier en gewei
    def helm(p): return 'huid' if p.z < 3.68+.35*abs(p.x) and p.y < -.2 and p.z > 3.6 and abs(p.x) > .05 else 'koper' if p.y < -.1 and abs(p.z-3.8-.45*abs(p.x)) < .05 else 'staal'
    m.lijf([((0, -.16, 3.72), (.34, .4, .3)), ((0, -.45, 3.62), (.2, .28, .2)), ((0, -.62, 3.5), (.1, .16, .14))], helm, 'kop', lambda p: .05, voxel=.04, glad=6); ogen(m, .17, 3.7, .13, .09, draai=.6, uit=.03, scheef=14)
    for x, z in kant:
        hoorn(m, 'staal', 'kop', x, [(.12, -.3, 3.92), (.27, -.24, 4.1), (.24, -.2, 4.36)], [.1, .09, .01], (), .7, 8, .05)
        pad = [(.24, -.12, 3.74), (.82, -.12, 3.86), (1.4, -.12, 4.28), (1.46, -.12, 4.9), (.82, -.12, 5.42)]
        hoorn(m, 'kaak', 'hoorn'+z, x, pad, [.1, .16, .22, .18, .015], ((.2, .46), (.42, .66), (.62, .6), (.8, .36)), .3, 20, .03, binnen='staald', tand=.6)
        hoorn(m, 'koper', 'hoorn'+z, x, [(.24, -.12, 3.68), (.84, -.12, 3.76), (1.5, -.12, 4.16), (1.64, -.12, 4.56)], [.1, .15, .2, .03], (), .3, 14, .02, .02); hoorn(m, 'koper', 'hoorn'+z, x, [(1.4, -.1, 4.1), (1.54, -.1, 3.94), (1.5, -.1, 3.76)], [.11, .08, .01], (), .5, 6); hoorn(m, 'koper', 'hoorn'+z, x, [(.72, -.1, 3.8), (.82, -.1, 3.66), (.76, -.1, 3.52)], [.1, .07, .01], (), .5, 6)
        for p in ((1.42, -.24, 4.34), (.96, -.2, 3.95)): nagel(m, 'hoorn'+z, zij(x, p), .06)
        # schouder: twee gestapelde platen
        for c, r, t in (((1.1, .04, 2.88), (.62, .56), 3.32), ((.98, .03, 3.06), (.56, .52), 3.52)):
            def bol(t_, a, c=c, r=r, t=t): u = t_*math.pi/2; return (x*c[0]+r[0]*c_(a)*s_(u)**.8, c[1]+r[1]*s_(a)*s_(u)**.8, c[2]-.12*x*c_(a)+(t-c[2])*c_(u)**.8)
            schaal(m, 'staal', 'koper', ['borst', 'boven'+z], bol, 28, 9, .87, extra=.04)
        nagel(m, 'boven'+z, (x*1.28, -.34, 3.12), .07)
        # arm en zeis
        m.buis('huid', ['boven'+z, 'onder'+z], [zij(x, p) for p in ((.95, .02, 3.0), (1.08, .06, 2.75), (1.2, .1, 2.5), (1.28, 0, 2.25), (1.36, -.12, 2.02))], [.2, .18, .16, .17, .14], 12)
        for p, r, b in (((1.2, -.02, 2.52), .19, 'onder'), ((1.38, -.2, 2.04), .19, 'hand')): m.bol('gloed', b+z, zij(x, p), r, n=14); m.buis('koper', b+z, [zij(x, V(p)+V((0, .14, .08))), zij(x, V(p)+V((0, .14, -.08)))], [r*1.15, r*1.15], 14)
        m.lijf([(zij(x, (1.26, -.42, 1.72)), (.1, .13, .22))], 'staald', 'hand'+z, voxel=.05); m.buis('staald', 'hand'+z, [zij(x, p) for p in ((1.28, -.35, 1.85), (1.24, -.5, 1.6), (1.18, -.55, 1.38))], [.12, .1, .02], 8)
        def zeis(op, P, B, **k): Q = glad(P, 16); b = [max(.012, q.x) for q in glad([(q, 0, 0) for q in B], 16)]; m.buis('kaak', 'hand'+z, [zij(x, p) for p in Q], [(q, max(.012, q*.32)) for q in b], 10, op=zij(x, op), **k)
        zeis((.55, 1, .15), [(1.34, .0, 2.3), (1.72, -.12, 1.75), (1.96, -.45, 1.1), (1.62, -.95, .2)], [.1, .26, .22, .01], extra=.06); m.buis('koper', 'hand'+z, [zij(x, p) for p in ((1.3, .08, 2.28), (1.5, .04, 2.05), (1.62, -.05, 1.78))], [.05, .1, .03], 8)
        for a, b in (((1.62, -.25, 1.4), (1.38, -.45, 1.12)), ((1.66, -.48, 1.0), (1.42, -.68, .76))): m.buis('kaak', 'hand'+z, [zij(x, a), zij(x, b)], [(.12, .05), .012], 8, op=zij(x, (.55, 1, .15)), extra=.05)
        # been
        G = L.been; D, S, F = 'dij'+z, 'scheen'+z, 'voet'+z
        m.buis('staald', [D, S, F], [zij(x, p) for p in glad([G[0], G[1], G[2]], 9)], [.3, .29, .25, .2, .17, .2, .23, .19, .17], 14, op=(0, 1, 0))
        schild(m, 'staal', 'koper', D, x, [(.62, -.02, 2.25), (.78, -.3, 1.85), (.76, -.42, 1.5)], [.24, .27, .1], (.35, -1, .15), .7); schild(m, 'staal', 'koper', [D, S], x, [(.72, -.36, 1.62), (.74, -.46, 1.4), (.76, -.38, 1.14)], [.1, .2, .04], (.15, -1, 0), .7, n=9)
        m.bol('gloed', S, zij(x, (.96, -.12, 1.38)), .14, n=12); schild(m, 'staal', 'staal', S, x, [(.76, -.2, 1.18), (.82, -.14, .85), (.88, -.06, .5)], [.15, .25, .2], (.2, -1, .1), .8); m.buis('koper', F, [zij(x, p) for p in ((.86, .08, .56), (.87, .06, .4))], [.29, .32], 16); m.bol('gloed', F, zij(x, (1.14, .1, .42)), .11, n=10)
        m.bol('staald', F, zij(x, (.9, -.02, .24)), (.32, .42, .24), n=16)
        for q, l in ((-.26, .62), (.0, .78), (.27, .62)): m.buis('kaak', F, [zij(x, (.92+q*.7, -.15, .28)), zij(x, (.93+q, -.42*l/.7, .26)), zij(x, (.94+q*1.25, -.05-l, .02))], [.15, .15, .015], 8, extra=.05)
        m.buis('kaak', F, [zij(x, (.9, .25, .25)), zij(x, (.9, .45, .18)), zij(x, (.92, .62, .02))], [.15, .11, .015], 8)
        # dekschild en ondervleugel
        W = ['vleugel1'+z, 'vleugel2'+z]
        schild(m, 'doek', 'koper', W, x, [(.35, .5, 3.0), (.72, .98, 2.4), (.95, 1.25, 1.75), (1.1, 1.35, 1.05)], [.2, .44, .44, .03], (.5, 1, .3), .3, .035, 17, extra=.05); schild(m, 'doek', 'koper', W, x, [(.5, .6, 3.0), (1.05, 1.2, 2.4), (1.35, 1.6, 1.75), (1.48, 1.78, 1.2)], [.2, .5, .46, .03], (.7, .9, .3), .3, .035, 17, extra=.12)
        schild(m, 'staal', 'koper', W, x, [(.42, .5, 3.42), (1.0, 1.05, 3.05), (1.45, 1.55, 2.4), (1.62, 1.8, 1.55)], [.22, .7, .7, .04], (.72, .9, .42), .5, .05, 19, extra=.0, nagels=((5, 2), (8, 4), (11, 1), (13, 5), (4, 5)))
ANIM = dict(STANDAARD, loop=dict(n=10, fps=9, richtingen=8), aanval=dict(n=12, fps=14, eenmalig=True), winst=dict(n=12, fps=9))
def houding(h, naam, k, n):
    L.beweeg(h, naam, k, n); f = k/n*math.tau; t = k/max(1, n-1); u = k/n; a = (1-c_(2*f))/2
    if naam == 'rust': h.bij('slip1', x=3*s_(2*f)); h.paar('hand', x=-4*a, y=2*a)
    elif naam == 'loop': h.bij('slip1', x=9*s_(2*f), z=0); [h.bij('boven'+z, x=11*x*s_(f)) for x, z in kant]; [h.bij('hand'+z, x=9*x*s_(f-.7)) for x, z in kant]; h.bij('kop', y=1.5*s_(f))   # zeisen om en om, tegen het been in
    elif naam == 'aanval':
        for x, z, p, q, r in ((1, '.L', .2, .42, .62), (-1, '.R', .5, .7, .9)): h.draai('hand'+z, x=K(t, (0, 0), (p, -38), (q, 26), (r, 10), (1, 0)))   # de zeis zwiept na
        h.bij('kop', x=K(t, (0, 0), (.4, 8), (.8, 6), (1, 0)))
    elif naam == 'geraakt': g = K(t, (0, .5), (.25, 1), (.6, .5), (1, 0)); h.paar('boven', x=26*g, y=-24*g); h.paar('onder', x=26*g); h.paar('hand', x=-6*g); h.bij('slip1', x=-20*g); h.bij('kop', x=K(t, (0, 14), (.2, 24), (.48, -6), (1, 0)))
    elif naam == 'winst': g = K(u, (.1, 0), (.36, 1), (.7, 1), (.9, 0)); h.paar('boven', x=22*g, y=-62*g); h.paar('onder', x=8*g, y=-24*g); h.paar('hand', x=-8*g+5*s_(4*f)*g); h.bij('slip1', x=8*s_(2*f)); h.bij('kop', x=34*g)   # zeisen wijd omhoog
    elif naam == 'slaap': b = (1-c_(f))/2; h.schuif('lijf', z=-.4*L.L, y=.05); L.benen(h, (.05, -.35, 0), (.05, .3, 0)); h.paar('boven', x=-6, y=-16); h.paar('onder', x=-16); h.paar('hand', x=-22); h.bij('slip1', x=-14); h.bij('kop', x=-30+1.5*b, y=-5)   # op een knie, steunend op zijn zeisen
