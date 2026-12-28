"""Tekenfilmbelichting (cel shading) als echte Blender-shaders. De zon schijnt in het groene kanaal en de vlammen in het rode; zo weet de shader van elk punt hoeveel van elk licht erop valt, met schaduw en al."""
import bpy, math
LICHT = (-.5, -.6, .69)
def lin(h): return tuple((lambda c: c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (0, 2, 4))+(1,)
RAMP = dict(paars='170727 2a1138 3e1f4b 50295f 674186', rood='4c0322 6e0628 980a2a c41a2c ec3a34', wit='8f5a58 c08a72 e6b886 fad7a0 fff0cf')
RAND = dict(paars='7f5ae0', rood='d23a9c', wit='fff6e0'); GLOED = dict(paars='a83a34', rood='ff5a1c', wit='ffc65e'); LAVA = 'e81f1c ff5a10 ff9a14 ffd92a'; LIJN = '1b0426'
class N:
    """Klein rekentaaltje voor shaderknopen: N-waarden kun je gewoon optellen, vermenigvuldigen en vergelijken."""
    def __init__(s, t, uit): s.t, s.o = t, uit
    def m(s, op, *a, klem=False):
        q = s.t.nodes.new('ShaderNodeMath'); q.operation = op; q.use_clamp = klem
        for i, x in enumerate((s, *a)): s.t.links.new(x.o, q.inputs[i]) if isinstance(x, N) else setattr(q.inputs[i], 'default_value', x)
        return N(s.t, q.outputs[0])
    __add__ = __radd__ = lambda s, b: s.m('ADD', b); __mul__ = __rmul__ = lambda s, b: s.m('MULTIPLY', b); __sub__ = lambda s, b: s.m('SUBTRACT', b); __rsub__ = lambda s, b: s*-1+b; __truediv__ = lambda s, b: s.m('DIVIDE', b); __gt__ = lambda s, b: s.m('GREATER_THAN', b); __lt__ = lambda s, b: s.m('LESS_THAN', b); __pow__ = lambda s, b: s.m('MAX', 0).m('POWER', b) if False else s.m('MAXIMUM', 0.).m('POWER', b)
    abs = lambda s: s.m('ABSOLUTE'); klem = lambda s: s.m('ADD', 0., klem=True); max = lambda s, b: s.m('MAXIMUM', b); min = lambda s, b: s.m('MINIMUM', b)
class Boom:
    def __init__(s, naam):
        s.mat = bpy.data.materials.new(naam); s.mat.use_nodes = True; s.t = s.mat.node_tree; s.t.nodes.clear(); s.g = s.k('ShaderNodeNewGeometry')
    def k(s, soort, **kw): q = s.t.nodes.new(soort); [setattr(q, a, b) for a, b in kw.items()]; return q
    def attr(s, naam, wat='Fac', soort='GEOMETRY'): q = s.k('ShaderNodeAttribute', attribute_name=naam, attribute_type=soort); return N(s.t, q.outputs[wat])
    def xyz(s, v): q = s.k('ShaderNodeSeparateXYZ'); s.t.links.new(v.o, q.inputs[0]); return [N(s.t, o) for o in q.outputs]
    def vec(s, x, y, z): q = s.k('ShaderNodeCombineXYZ'); [s.t.links.new(a.o, q.inputs[i]) if isinstance(a, N) else setattr(q.inputs[i], 'default_value', a) for i, a in enumerate((x, y, z))]; return N(s.t, q.outputs[0])
    def dot(s, a, b): q = s.k('ShaderNodeVectorMath', operation='DOT_PRODUCT'); s.t.links.new(a.o, q.inputs[0]); s.t.links.new(b.o, q.inputs[1]) if isinstance(b, N) else setattr(q.inputs[1], 'default_value', b); return N(s.t, q.outputs['Value'])
    def ruis(s, v, schaal=1., detail=1.): q = s.k('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = schaal; q.inputs['Detail'].default_value = detail; s.t.links.new(v.o, q.inputs['Vector']); return N(s.t, q.outputs[0])-.5
    def trap(s, v, stops, kleuren, zacht=0):
        q = s.k('ShaderNodeValToRGB'); r = q.color_ramp; r.interpolation = 'CONSTANT' if not zacht else 'LINEAR'; r.elements[0].color = lin(kleuren[0]); r.elements[1].position = stops[0]; r.elements[1].color = lin(kleuren[1])
        for p, c in zip(stops[1:], kleuren[2:]): r.elements.new(p).color = lin(c)
        s.t.links.new(v.o, q.inputs[0]); return N(s.t, q.outputs[0])
    def kleur(s, h): q = s.k('ShaderNodeRGB'); q.outputs[0].default_value = lin(h); return N(s.t, q.outputs[0])
    def meng(s, f, a, b, soort='MIX'): q = s.k('ShaderNodeMix', data_type='RGBA', blend_type=soort); s.t.links.new(f.o, q.inputs[0]) if isinstance(f, N) else setattr(q.inputs[0], 'default_value', f); s.t.links.new(a.o, q.inputs[6]); s.t.links.new(b.o, q.inputs[7]); return N(s.t, q.outputs[2])
    def af(s, kleur, id, toon, gloed, rim, kracht=1.):
        """Einde van elke shader: het mooie beeld plus twee meetlagen (AOV) waar pixels.py de pixelart uit opbouwt."""
        e = s.k('ShaderNodeEmission'); s.t.links.new(kleur.o, e.inputs[0]); e.inputs[1].default_value = kracht; o = s.k('ShaderNodeOutputMaterial'); s.t.links.new(e.outputs[0], o.inputs[0]); d = N(s.t, s.k('ShaderNodeCameraData').outputs['View Z Depth'])
        for naam, v in (('kaart', (id, toon, d)), ('licht', (gloed, rim, 0.))): a = s.k('ShaderNodeOutputAOV'); a.aov_name = naam; s.t.links.new(s.vec(*v).o, a.inputs[0])
        return s.mat
    def basis(s):
        """Gemeenschappelijk licht: zon met slagschaduw, vlamlicht, omgevingsschaduw (AO) en randlicht (Fresnel)."""
        d = s.k('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); r = s.k('ShaderNodeShaderToRGB'); s.t.links.new(d.outputs[0], r.inputs[0]); q = s.k('ShaderNodeSeparateColor'); s.t.links.new(r.outputs[0], q.inputs[0]); vuur, zon = N(s.t, q.outputs[0]), N(s.t, q.outputs[1])
        a = s.k('ShaderNodeAmbientOcclusion'); a.inputs['Distance'].default_value = .25; a.samples = 16; ao = (N(s.t, a.outputs['AO'])*1.25).min(1.); n, kijk = N(s.t, s.g.outputs['Normal']), N(s.t, s.g.outputs['Incoming']); half = s.dot(n, LICHT)*.5+.5; fr = 1-s.dot(n, kijk).abs(); return vuur, zon, ao, half, fr, s.xyz(n)
STOPS = (.27, .45, .69, .87)
def vacht():
    b = Boom('Vacht'); vuur, zon, ao, half, fr, n = b.basis(); wit, rood, lava = b.xyz(b.attr('zone', 'Vector')); lijn, tint, soort = b.attr('lijn'), b.attr('tint'), b.attr('soort'); rust = b.attr('rust', 'Vector'); x, y, z = b.xyz(rust)
    haar = b.ruis(b.vec(x*14, y*4, z*5), 1., 2.)*.13+b.ruis(rust, 1.7)*.12                                                # fijne haarstroken en grote, zachte kleurverschillen
    toon = ((half*.62+zon.min(1.)*.34+.04)*(ao*.62+.38).min(1.)+tint*.9+haar).klem(); w, r = wit > 0., rood > 0.; K = lambda n: b.trap(toon, STOPS, RAMP[n].split()); kl = b.meng(w, b.meng(r, K('paars'), K('rood')), K('wit'))
    g = (vuur*(ao*.5+.5)+haar*.5).klem(); g1, g2 = g > .2, g > .52; warm = b.meng(w, b.meng(r, b.kleur(GLOED['paars']), b.kleur(GLOED['rood'])), b.kleur(GLOED['wit'])); kl = b.meng(g1*.36+g2*.34, kl, warm)
    rim = ((fr*1.3+n[2]*.22-n[0]*.12+haar*.5) > 1.1)*(n[2] > -.05)*(ao > .42); kl = b.meng(rim*.85, kl, b.meng(w, b.meng(r, b.kleur(RAND['paars']), b.kleur(RAND['rood'])), b.kleur(RAND['wit'])))
    pols = b.attr('["gloed"]', soort='OBJECT'); lv = lava+(pols-1)*.012; L = lv > 0.; kl = b.meng(L, kl, b.trap(lv*10, (.14, .3, .5), LAVA.split())); s1 = soort > .5; bek = b.meng(soort > 1.5, b.kleur('241030'), b.meng(soort > 2.5, b.kleur('4a0a24'), b.meng(soort > 3.5, b.kleur('e8586c'), b.kleur('fff2d8')))); glim = s1*(soort < 1.5)*(half > .9); bek = b.meng(glim, bek, b.kleur('a08ab8')); kl = b.meng(s1, kl, bek); D = (lijn > 0.)*(1-s1); kl = b.meng(D, kl, b.kleur(LIJN))
    id = 1+r*2*(1-w)+w*1; id = id*(1-L)+4*L; id = id*(1-D)+5*D; id = id*(1-s1)+(soort+5)*s1; return b.af(kl, id, toon*(1-L)+L*(lv*10).klem(), g*(1-L), rim*(1-L))
def oog():
    b = Boom('Oog'); a, e, k = b.xyz(b.attr('oog', 'Vector')); vuur, zon, ao, half, fr, n = b.basis(); kx, ky = b.attr('["kijk_x"]', soort='OBJECT'), b.attr('["kijk_z"]', soort='OBJECT'); a = a+.13-kx*k; e = e-ky-.06
    d = ((a*a)*1.0+(e*e)*1.5).m('SQRT'); iris = b.trap((e*-.75+.5+b.ruis(b.vec(a*9, e*2, 0.), 1.)*.25-d*.12).klem(), (.3, .5, .68), ('c2340e', 'f58a10', 'ffc41c', 'ffe970')); kl = b.meng(d > .74, iris, b.kleur('8a1c14')); pup = ((a*a)*26+(e*e)*2.6) < .42; kl = b.meng(pup, kl, b.kleur('2a0418'))
    i = b.g.outputs['Incoming']; h = b.k('ShaderNodeVectorMath', operation='ADD'); b.t.links.new(i, h.inputs[0]); h.inputs[1].default_value = (-.42, -.3, .75); h2 = b.k('ShaderNodeVectorMath', operation='NORMALIZE'); b.t.links.new(h.outputs[0], h2.inputs[0]); sp = b.dot(N(b.t, b.g.outputs['Normal']), N(b.t, h2.outputs[0])); glans = sp > .95; kl = b.meng(glans, kl, b.kleur('fffdf0')); klein = ((a+.2)*(a+.2)*1.+(e+.28)*(e+.28)) < .012; kl = b.meng(klein*.8, kl, b.kleur('fff2a0')); kl = b.meng((ao < .35)*.35, kl, b.kleur('6a1010'))
    return b.af(kl, 10+pup+glans*(1-pup)*2, half, 0., 0.) if False else b.af(kl, (10+pup)*(1-glans)+12*glans, half, vuur*0, vuur*0)
def vlam():
    b = Boom('Vlam'); s, e, t = b.attr('s'), b.attr('e'), b.attr('["tijd"]', soort='OBJECT'); h = (s*1.0-t)*math.tau; c = b.vec(h.m('COSINE')*.5, h.m('SINE')*.5, b.attr('a')*2.6); r = b.ruis(c, 1., 1.5); venster = (s*7).min(1.)*(((s*-1+.93)*2.8).klem()); hitte = (e*1.9*venster+r*1.5*(e*6).min(1.)).klem()
    kl = b.trap(hitte, (.16, .56, .66), ('f51616', 'ff6a08', 'ff9d12', 'ffdc22')); return b.af(kl, 13+s*0, hitte, s*0, s*0, 1.)
def contour():
    """Omgekeerde schil: een iets grotere kopie die je alleen van binnen ziet, dus als lijn rond elke vorm."""
    b = Boom('Contour'); b.mat.use_backface_culling = True; b.mat.use_backface_culling_shadow = True; e = b.k('ShaderNodeEmission'); e.inputs[0].default_value = lin(LIJN); o = b.k('ShaderNodeOutputMaterial'); b.t.links.new(e.outputs[0], o.inputs[0]); return b.mat
