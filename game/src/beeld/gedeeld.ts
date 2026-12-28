/** Uniforms, GLSL en materialen die de hele wereld deelt: tijd, zon, schaduw, mist, wind en het vrijhouden van de speler. */
import { Color, DepthTexture, ShaderMaterial, Texture, Vector2, Vector3, Vector4, type IUniform, type ShaderMaterialParameters } from 'three';
/** 0 = laag, 1 = midden, 2 = hoog. Staat als KWAL in elke shader. */
export type Niveau = 0 | 1 | 2;
export const LOPERS = 6, GLOED = 6;
const rij = (n: number) => Array.from({ length: n }, () => new Vector4());
export const U = {
  tijd: { value: 0 }, licht: { value: null as Texture | null }, veld: { value: new Vector4() }, schaduw: { value: null as DepthTexture | null }, waaikaart: { value: null as Texture | null },
  speler: { value: new Vector3() }, tegen: { value: new Vector3() }, oog: { value: new Vector3() }, kijkpunt: { value: new Vector3() }, nacht: { value: 0 }, gevecht: { value: 0 }, vlak: { value: 8 }, wind: { value: 1 },
  mist: { value: new Color() }, mistbereik: { value: new Vector2(16, 40) }, helling: { value: 1.5 }, laagmist: { value: 0.4 }, zonkleur: { value: new Color(1.5, 1.22, 0.8) }, schaduwkleur: { value: new Color(0.3, 0.46, 0.55) },
  /** wie gras opzij duwt: x, z, straal, kracht */ lopers: { value: rij(LOPERS) }, /** lichtjes op de grond: x, y, z, straal */ gloed: { value: rij(GLOED) }, gloedkleur: { value: Array.from({ length: GLOED }, () => new Color(0, 0, 0)) },
};
export const MIST_NACHT = new Color('#231a45');
/** De zon valt van linksvoor naar rechtsachter: een punt op hoogte h werpt zijn schaduw .62h naar rechts en .5h naar achteren. */
export const ZON = new Vector3(-0.62, 1, 0.5).normalize();
export const GLSL = /* glsl */ `
#define ZON vec3(-.4850, .7822, .3911)
uniform float tijd, nacht, gevecht, vlak, wind, laagmist; uniform sampler2D licht; uniform vec4 veld; uniform vec3 speler, tegen, oog, kijkpunt, mist, zonkleur, schaduwkleur; uniform vec2 mistbereik; uniform vec4 gloed[${GLOED}]; uniform vec3 gloedkleur[${GLOED}];
#if KWAL > 0
uniform highp sampler2DShadow schaduw;
#endif
vec2 veldUv(vec2 p){ return vec2((p.x-veld.x)/veld.z, (-p.y-veld.y)/veld.w); }
float hak(vec2 p){ vec3 q = fract(vec3(p.xyx)*.1031); q += dot(q, q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float ruis(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.-2.*f); return mix(mix(hak(i),hak(i+vec2(1,0)),f.x), mix(hak(i+vec2(0,1)),hak(i+vec2(1,1)),f.x), f.y); }
/* wolken schuiven rustig over; een windvlaag is een brede golf die af en toe langskomt */
float golf(vec2 p){ return sin(p.x*.31+tijd*.13)*sin(p.y*.27-tijd*.09)+.5*sin(p.x*.63-p.y*.41+tijd*.17); }
float wolk(vec2 p){ return .74+.26*smoothstep(-.6,.1,golf(p)); }
float vlaag(vec2 p){ float g = sin(p.x*.17+p.y*.12-tijd*.75)+.6*sin(p.x*.09-p.y*.21-tijd*.41); return smoothstep(.2,1.5,g)*(.55+.45*sin(tijd*.21+1.)); }
/* 1 = volle zon, 0 = schaduw, voor elk punt in de wereld */
float zonOp(vec3 p, vec2 schuif){
#if KWAL > 0
  vec2 u = veldUv(p.xz+vec2(.62,-.5)*p.y+schuif); return texture(schaduw, vec3(u, 1.-(p.y+2.)/16.));
#else
  float l = texture2D(licht, veldUv(p.xz)).r; return mix(smoothstep(.30,.72,l), 1., smoothstep(1.4,4.4,p.y)*.8);
#endif
}
float zonOp(vec3 p){ return zonOp(p, vec2(0.)); }
/* zachte schaduwrand: vier monsters op hoog, twee op midden */
float zonZacht(vec3 p, vec2 s, float r){
#if KWAL > 1
  return .25*(zonOp(p,s+vec2(r,r*.4))+zonOp(p,s+vec2(-r*.4,r))+zonOp(p,s+vec2(-r,-r*.4))+zonOp(p,s+vec2(r*.4,-r)));
#elif KWAL > 0
  return .5*(zonOp(p,s+vec2(r*.6))+zonOp(p,s-vec2(r*.6)));
#else
  return zonOp(p);
#endif
}
/* hemellicht onder het bladerdak, gebakken in Blender */
float hemel(vec3 p){ return mix(texture2D(licht, veldUv(p.xz)).b, 1., clamp(p.y*.14,0.,.75)); }
/* drie lichttrappen met zachte rand: vormen blijven duidelijk, zonder plastic verloop */
float trap(float x){ return .30+.34*smoothstep(.16,.24,x)+.36*smoothstep(.50,.60,x); }
vec3 belicht(float zon, float ao, float nl){
  vec3 dag = schaduwkleur*(.26+.80*ao)+zonkleur*zon*nl; vec3 n = vec3(.13,.12,.32)*(.5+.8*ao)+vec3(.30,.28,.52)*zon*nl; return mix(dag, n, nacht);
}
vec3 gloedOp(vec3 p){ vec3 s = vec3(0.); for(int i=0;i<${GLOED};i++){ vec3 d = p-gloed[i].xyz; float a = clamp(1.-dot(d,d)/(gloed[i].w*gloed[i].w+.0001),0.,1.); s += gloedkleur[i]*a*a; } return s; }
/* mist in de verte, plus lage slierten die tussen de struiken hangen */
float mistDeel(float d, vec3 p){
  float f = smoothstep(mistbereik.x, mistbereik.y, d)*(1.-.25*smoothstep(3.,9.,p.y))*.92;
#if KWAL > 0
  float laag = (1.-smoothstep(-.3,1.5,p.y))*smoothstep(7.,17.,d)*laagmist*(1.-gevecht); laag *= smoothstep(.30,.78, .65*ruis(p.xz*.34+vec2(tijd*.10,tijd*.03))+.35*ruis(p.xz*.9-vec2(tijd*.13,0.))); f = 1.-(1.-f)*(1.-laag*.44);
#endif
  return clamp(f,0.,1.);
}
vec3 metMist(vec3 k, float d, vec3 p){ return mix(k, mist, mistDeel(d, p)); }
float dith(vec2 f){ vec2 p = mod(floor(f/DITH), 4.); float a = mod(p.x+p.y*2., 4.), b = mod(p.x*3.+p.y, 4.); return (a*4.+b+.5)/16.; }
`;
export const gedeeld = () => ({ ...U });
/* ---------- materialen: allemaal bekend, zodat een ander kwaliteitsprofiel ze in een keer omzet ---------- */
const alle = new Set<ShaderMaterial>(); let nu: Niveau = 1;
export const niveau = () => nu;
export function maakMat(o: ShaderMaterialParameters & { uniforms?: Record<string, IUniform> }) {
  const m = new ShaderMaterial({ ...o, uniforms: { ...U, ...o.uniforms }, defines: { ...o.defines, KWAL: nu, DITH: nu ? '1.' : '2.' } }); alle.add(m); m.addEventListener('dispose', () => alle.delete(m)); return m;
}
export function zetNiveau(n: Niveau) { if (n === nu) return; nu = n; for (const m of alle) { m.defines!.KWAL = n; m.defines!.DITH = n ? '1.' : '2.'; m.needsUpdate = true; } }
