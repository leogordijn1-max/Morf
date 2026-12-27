/** Uniforms en GLSL die de hele wereld deelt: tijd, licht, mist, wolken en het vrijhouden van de speler. */
import { Color, Texture, Vector2, Vector3, Vector4 } from 'three';
export const U = {
  tijd: { value: 0 }, licht: { value: null as Texture | null }, veld: { value: new Vector4() },
  speler: { value: new Vector3() }, kijkpunt: { value: new Vector3() }, nacht: { value: 0 }, gevecht: { value: 0 }, vlak: { value: 8 }, wind: { value: 1 },
  mist: { value: new Color() }, mistbereik: { value: new Vector2(16, 40) }, helling: { value: 1.5 },
};
export const MIST_DAG = new Color('#4f8f8a'), MIST_NACHT = new Color('#231a45');
export const GLSL = /* glsl */ `
uniform float tijd, nacht, gevecht, vlak, wind; uniform sampler2D licht; uniform vec4 veld; uniform vec3 speler, kijkpunt, mist; uniform vec2 mistbereik;
vec2 veldUv(vec2 p){ return vec2((p.x-veld.x)/veld.z, (-p.y-veld.y)/veld.w); }
float golf(vec2 p){ return sin(p.x*.31+tijd*.13)*sin(p.y*.27-tijd*.09)+.5*sin(p.x*.63-p.y*.41+tijd*.17); }
float wolk(vec2 p){ return .78+.22*smoothstep(-.55,.25,golf(p)); }
vec3 zon(float l){ vec3 dag = mix(vec3(.30,.44,.50), vec3(1.42,1.30,1.02), l); vec3 n = mix(vec3(.10,.09,.24), vec3(.34,.28,.62), l); return mix(dag, n, nacht); }
vec3 metMist(vec3 k, float d, float h){ float f = smoothstep(mistbereik.x, mistbereik.y, d); f = clamp(f*(1.-.25*smoothstep(3.,9.,h)), 0., 1.); return mix(k, mist, f*.92); }
float dith(vec2 f){ vec2 p = floor(mod(f/2., 4.)); float a = mod(p.x+p.y*2., 4.), b = mod(p.x*3.+p.y, 4.); return (a*4.+b+.5)/16.; }
`;
export const gedeeld = () => ({ ...U });
