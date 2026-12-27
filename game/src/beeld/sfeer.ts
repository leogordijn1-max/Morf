/** Levendigheid: vuurvliegjes, lichtstralen, mist, vallende blaadjes en losse lichtjes. Alles beweegt in de shader. */
import { AdditiveBlending, BufferAttribute, BufferGeometry, Color, Group, InstancedBufferAttribute, InstancedBufferGeometry, Mesh, PlaneGeometry, Points, ShaderMaterial, Vector3, type Texture } from 'three';
import { GLSL, U, gedeeld } from './gedeeld.ts';
import type { Wereld } from './wereld.ts';

const vliegVs = /* glsl */ `
attribute vec4 zaad; uniform float schaal, soort; uniform vec3 mid; varying float vA; varying vec3 vK;
${GLSL}
void main(){
  vec3 p; float t = tijd*(.25+zaad.w*.3)+zaad.w*40.;
  if(soort<.5){ p = vec3(zaad.x*24.+sin(t*1.3+zaad.y*6.)*1.4, .35+zaad.y*1.9+sin(t*2.1)*.35, zaad.z*30.+cos(t+zaad.x*6.)*1.4); vA = pow(max(0., sin(t*2.6+zaad.x*20.)), 2.)*(.35+.65*nacht+.25*step(.6,zaad.w)); vK = mix(vec3(1.,.83,.35), vec3(.75,.7,1.), step(.75,zaad.y)*nacht); }
  else { float v = fract(zaad.y-tijd*(.035+zaad.w*.03)); p = vec3(zaad.x*24.+sin(t*3.)*.8+(1.-v)*2.5, v*7.5, zaad.z*30.+cos(t*2.)*.6); vA = smoothstep(0.,.06,v)*smoothstep(1.,.85,v)*.85; vK = mix(vec3(.62,.74,.24), vec3(.93,.74,.25), step(.5,zaad.w))*mix(1.,.45,nacht); }
  p.x = mod(p.x-mid.x+12., 24.)-12.+mid.x; p.z = mod(p.z-mid.z+18., 30.)-18.+mid.z;
  vec4 mv = viewMatrix*vec4(p, 1.); gl_Position = projectionMatrix*mv; gl_PointSize = clamp((soort<.5?.34:.085)*schaal/-mv.z, 2., 60.);
}`;
const vliegFs = /* glsl */ `uniform float soort; varying float vA; varying vec3 vK; void main(){ if(vA<.02) discard; vec2 q = floor(gl_PointCoord*9.)/9.+.055-.5; float d = length(q)*2.; if(soort>.5){ gl_FragColor = vec4(vK, vA); } else { float a = (1.-smoothstep(.0,1.,d))*.45+step(d,.26); gl_FragColor = vec4(vK*a*vA, 1.); }
  #include <colorspace_fragment>
}`;
const straalVs = /* glsl */ `attribute vec4 plaats; varying vec2 vUv; varying float vF;
${GLSL}
void main(){ vUv = uv; vec3 p = vec3((position.x)*plaats.w+(uv.y-.0)*4.6, uv.y*8.5, -uv.y*1.5)+plaats.xyz; p.x -= .6; vec4 mv = viewMatrix*vec4(p,1.); float d = length(plaats.xz-kijkpunt.xz); vF = (.55+.45*sin(tijd*.45+plaats.x*1.7+plaats.z))*wolk(plaats.xz)*(1.-smoothstep(9.,15.,d))*(1.-nacht)*(1.-gevecht*.5)*(.25+.75*smoothstep(.8,3.2,abs(plaats.x+2.-speler.x)+max(0.,abs(plaats.z-speler.z)-2.))); gl_Position = projectionMatrix*mv; }`;
const straalFs = /* glsl */ `varying vec2 vUv; varying float vF; uniform float tijd; void main(){ float x = abs(vUv.x-.5)*2.; float s = (1.-smoothstep(.25,1.,x))*(.7+.3*sin(vUv.x*22.+tijd*.4)); float a = s*smoothstep(0.,.12,vUv.y)*(1.-smoothstep(.45,1.,vUv.y))*vF*.23; gl_FragColor = vec4(vec3(1.,.86,.50)*a, 1.);
  #include <colorspace_fragment>
}`;
const mistVs = /* glsl */ `attribute vec4 plaats; varying vec2 vUv; varying float vS, vA;
${GLSL}
void main(){ vUv = uv; vS = plaats.w; vec3 p = vec3(position.x*plaats.w*2.1+sin(tijd*.11+plaats.x)*1.4, position.y*1.7+.55, 0.)+plaats.xyz; vec4 mv = viewMatrix*vec4(p,1.); vA = 1.-smoothstep(10.,17.,length(plaats.xz-kijkpunt.xz)); gl_Position = projectionMatrix*mv; }`;
const mistFs = /* glsl */ `varying vec2 vUv; varying float vS, vA;
${GLSL}
void main(){ vec2 q = (vUv-.5)*2.; float n = .5+.5*sin(vUv.x*7.+tijd*.3+vS*9.)*sin(vUv.y*5.-tijd*.2+vS*3.); float a = (1.-smoothstep(.1,1.,length(q)))*(.10+.13*n)*vA*(1.+nacht*1.2); gl_FragColor = vec4(mix(vec3(.70,.88,.84), vec3(.42,.34,.75), nacht), a);
  #include <colorspace_fragment>
}`;
const achterVs = /* glsl */ `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }`;
const achterFs = /* glsl */ `uniform sampler2D kaart; varying vec2 vUv;
${GLSL}
void main(){ vec2 u = vec2(vUv.x*.8+.12, mix(.31, .985, vUv.y)); vec3 k = texture2D(kaart, u).rgb; k = mix(k, mist, .30+.35*(1.-smoothstep(0.,.35,vUv.y))); k = mix(k, k*vec3(.35,.28,.75), nacht); gl_FragColor = vec4(k, 1.); if(dith(gl_FragCoord.xy)>gevecht*1.05) discard;
  #include <colorspace_fragment>
}`;

function verspreid(vorm: BufferGeometry, plekken: number[][]) { const g = new InstancedBufferGeometry(); g.index = vorm.index; for (const a of ['position', 'uv']) g.setAttribute(a, vorm.getAttribute(a)); g.setAttribute('plaats', new InstancedBufferAttribute(new Float32Array(plekken.flat()), 4)); g.instanceCount = plekken.length; return g; }
export class Sfeer {
  readonly groep = new Group(); private readonly schaal = { value: 900 }; private readonly mid = { value: new Vector3() }; private readonly mist: Mesh; private readonly blad: Points; private readonly achter: Mesh;
  constructor(w: Wereld, bg: Texture) {
    const wolkje = (n: number, soort: number) => { const g = new BufferGeometry(), z = new Float32Array(n * 4).map(() => Math.random()); g.setAttribute('position', new BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('zaad', new BufferAttribute(z, 4)); const p = new Points(g, new ShaderMaterial({ vertexShader: vliegVs, fragmentShader: vliegFs, uniforms: { ...gedeeld(), schaal: this.schaal, mid: this.mid, soort: { value: soort } }, transparent: true, depthWrite: false, ...(soort ? {} : { blending: AdditiveBlending }) })); p.frustumCulled = false; p.renderOrder = 8; this.groep.add(p); return p; };
    wolkje(70, 0); this.blad = wolkje(26, 1);
    const P = w.info.plekken, stralen: number[][] = [], h = (x: number, z: number) => w.veld.terrein(x, z);
    for (const [n, [x, z, r]] of Object.entries(P)) for (let i = 0; i < (r > 4 ? 4 : 2); i++) { const a = i * 2.4 + n.length, X = x + Math.cos(a) * r * 0.62, Z = z + Math.sin(a) * r * 0.62; stralen.push([X, h(X, Z) - 0.1, Z, 1 + (i % 3) * 0.6]); }
    const add = (g: InstancedBufferGeometry, v: string, f: string, extra: object) => { const m = new Mesh(g, new ShaderMaterial({ vertexShader: v, fragmentShader: f, uniforms: gedeeld(), transparent: true, depthWrite: false, ...extra })); m.frustumCulled = false; m.renderOrder = 7; this.groep.add(m); return m; };
    add(verspreid(new PlaneGeometry(1, 1), stralen), straalVs, straalFs, { blending: AdditiveBlending, side: 2 });
    const mist: number[][] = []; for (const [x, z, s] of [[-12, -26, 3], [-7, -28, 3.4], [-1.5, -27, 2.6], [4.5, -27.5, 3], [9.5, -29, 2.8], [12.5, -35, 3.2], [14, -38.6, 3], [11, -39.4, 2.4], [-14, -21.5, 3], [6, -14, 2.6], [-5, -44, 3], [5, -44.5, 3], [-4, -53, 3], [4, -53, 3], [15, -27.4, 2.4], [-3.4, -10, 2.4]] as const) mist.push([x, h(x, z), z, s]);
    this.mist = add(verspreid(new PlaneGeometry(1, 1), mist), mistVs, mistFs, {});
    this.achter = new Mesh(new PlaneGeometry(46, 21), new ShaderMaterial({ vertexShader: achterVs, fragmentShader: achterFs, uniforms: { ...gedeeld(), kaart: { value: bg } } })); this.achter.visible = false; this.groep.add(this.achter);
  }
  werkBij(kijk: Vector3, pixels: number, fov: number) { this.schaal.value = pixels / (2 * Math.tan((fov * Math.PI) / 360)); this.mid.value.copy(kijk); this.achter.visible = U.gevecht.value > 0.01; if (this.achter.visible) this.achter.position.set(kijk.x, kijk.y + 7.2, kijk.z - 27); }
  licht(aan: boolean) { this.mist.visible = this.blad.visible = !aan; }
}

/** Een zwevend lichtje (opdracht). */
export class Lichtje {
  readonly mesh: Points; readonly plek = new Vector3(); private readonly a = { value: 1 }; private readonly schaal = { value: 900 };
  constructor(kleur = '#8ff5d2') {
    const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(3), 3));
    this.mesh = new Points(g, new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending, uniforms: { tijd: U.tijd, a: this.a, schaal: this.schaal, k: { value: new Color(kleur) } },
      vertexShader: `uniform float schaal; void main(){ vec4 mv = modelViewMatrix*vec4(0.,0.,0.,1.); gl_Position = projectionMatrix*mv; gl_PointSize = min(200., 1.9*schaal/-mv.z); }`,
      fragmentShader: `uniform float a, tijd; uniform vec3 k; void main(){ vec2 q = (floor(gl_PointCoord*40.)+.5)/40.-.5; float d = length(q)*2.; float h = atan(q.y,q.x); float s = pow(max(0.,1.-d),2.4)*(.8+.2*sin(tijd*3.)); s += (1.-smoothstep(.10,.15,d))*1.4; s += pow(max(0.,1.-d*1.3),2.)*pow(abs(cos(h*2.+tijd*.5)),22.)*.8; gl_FragColor = vec4(k*s*a + vec3(1.)*(1.-smoothstep(.04,.13,d))*a, 1.);
      #include <colorspace_fragment>
      }` }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 9;
  }
  werkBij(schaal: number) { this.schaal.value = schaal; this.mesh.position.set(this.plek.x, this.plek.y + Math.sin(U.tijd.value * 2.2 + this.plek.x) * 0.12, this.plek.z); }
  set sterkte(v: number) { this.a.value = v; this.mesh.visible = v > 0.01; }
}
