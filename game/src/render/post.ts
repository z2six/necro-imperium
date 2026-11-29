// WebGL post-processing: nearest-neighbour pixel upscale, scene lighting, two-scale bloom, animated fog, grading, vignette, grain.
const VS = `attribute vec2 p; varying vec2 uv; void main(){ uv = p*.5+.5; gl_Position = vec4(p,0.,1.); }`;
const BRIGHT = `precision mediump float; varying vec2 uv; uniform sampler2D em; uniform sampler2D sc; uniform vec2 px;
void main(){ vec3 e = texture2D(em, uv).rgb; vec3 s = texture2D(sc, uv).rgb; float l = max(max(s.r,s.g),s.b);
  gl_FragColor = vec4(e + max(s - .82, 0.) * 1.6, 1.); }`;
const BLUR = `precision mediump float; varying vec2 uv; uniform sampler2D t; uniform vec2 d;
void main(){ vec3 c = texture2D(t, uv).rgb*.227;
  c += (texture2D(t, uv+d*1.385).rgb + texture2D(t, uv-d*1.385).rgb)*.316;
  c += (texture2D(t, uv+d*3.23).rgb + texture2D(t, uv-d*3.23).rgb)*.07;
  gl_FragColor = vec4(c,1.); }`;
const FINAL = `precision mediump float; varying vec2 uv;
uniform sampler2D sc; uniform sampler2D lt; uniform sampler2D b1; uniform sampler2D b2; uniform sampler2D em;
uniform vec2 res; uniform vec2 view; uniform float time; uniform float hz; uniform float amb; uniform vec3 lift; uniform vec3 gain; uniform float sat;
uniform vec3 fogc; uniform float fogA; uniform float bloomK; uniform float grainK; uniform float flash; uniform vec3 flashC; uniform float camx;
float h(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); }
float n(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f);
  return mix(mix(h(i),h(i+vec2(1,0)),f.x), mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x), f.y); }
float fbm(vec2 p){ float a=.5, s=0.; for(int i=0;i<4;i++){ s+=n(p)*a; p*=2.03; a*=.5; } return s; }
void main(){
  vec2 vp = vec2(uv.x, 1.-uv.y) * view;           // low-res pixel coords, y down
  vec2 snap = (floor(vp)+.5)/view;                  // nearest sample
  vec2 suv = vec2(snap.x, 1.-snap.y);
  vec3 c = texture2D(sc, suv).rgb;
  vec3 L = texture2D(lt, uv).rgb;
  c = c * (amb + L * 1.25);
  vec3 e = texture2D(em, suv).rgb;
  c += e * .35;
  c += (texture2D(b1, uv).rgb * .9 + texture2D(b2, uv).rgb * .75) * bloomK;
  // fog: drifting band at the horizon + low ground mist
  float wx = (vp.x + camx) ;
  float f1 = fbm(vec2(wx*.018 + time*.035, vp.y*.05)) ;
  float band = exp(-pow((vp.y - hz + 18.)/26., 2.));
  float mist = exp(-pow((vp.y - (hz + 120.))/40., 2.)) * .55;
  float fa = clamp((band*.9 + mist) * (f1*1.5 - .25), 0., 1.) * fogA;
  c = mix(c, fogc, fa);
  // grade
  c = c * gain + lift * (1. - c);
  float lum = dot(c, vec3(.299,.587,.114)); c = mix(vec3(lum), c, sat);
  // vignette + grain
  vec2 q = uv - .5; c *= 1. - .42 * pow(clamp(length(q*vec2(1.,1.15))*1.35,0.,1.), 2.2);
  c += (h(floor(gl_FragCoord.xy/2.) + time) - .5) * grainK;
  c = mix(c, flashC, flash);
  gl_FragColor = vec4(c, 1.);
}`;

export class Post {
  gl: WebGLRenderingContext; prog: Record<string, WebGLProgram> = {}; tex: Record<string, WebGLTexture> = {};
  fbo: { f: WebGLFramebuffer; t: WebGLTexture; w: number; h: number }[] = []; vw = 0; vh = 0; buf: WebGLBuffer;
  constructor(public canvas: HTMLCanvasElement) {
    const gl = canvas.getContext('webgl', { antialias: false, alpha: false, premultipliedAlpha: false, preserveDrawingBuffer: false });
    if (!gl) throw new Error('webgl unavailable');
    this.gl = gl;
    this.buf = gl.createBuffer()!; gl.bindBuffer(gl.ARRAY_BUFFER, this.buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    this.prog.bright = this.mk(BRIGHT); this.prog.blur = this.mk(BLUR); this.prog.final = this.mk(FINAL);
    for (const k of ['sc', 'lt', 'em']) this.tex[k] = this.mkTex(k === 'sc' || k === 'em' ? gl.NEAREST : gl.LINEAR);
  }
  mk(fs: string) {
    const gl = this.gl;
    const sh = (t: number, s: string) => { const o = gl.createShader(t)!; gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o) ?? 'shader'); return o; };
    const p = gl.createProgram()!; gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error('link');
    return p;
  }
  mkTex(filter: number) {
    const gl = this.gl; const t = gl.createTexture()!; gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, filter);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t;
  }
  resize(vw: number, vh: number) {
    if (vw === this.vw && vh === this.vh) return;
    this.vw = vw; this.vh = vh; const gl = this.gl;
    this.fbo = [[vw >> 1, vh >> 1], [vw >> 1, vh >> 1], [vw >> 2, vh >> 2], [vw >> 2, vh >> 2]].map(([w, h]) => {
      const t = this.mkTex(gl.LINEAR); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, Math.max(1, w), Math.max(1, h), 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      const f = gl.createFramebuffer()!; gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
      return { f, t, w: Math.max(1, w), h: Math.max(1, h) };
    });
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  }
  upload(k: string, src: HTMLCanvasElement) {
    const gl = this.gl; gl.bindTexture(gl.TEXTURE_2D, this.tex[k]);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
  }
  draw(p: WebGLProgram, target: { f: WebGLFramebuffer; w: number; h: number } | null, tex: [string, WebGLTexture][], u: (gl: WebGLRenderingContext, p: WebGLProgram) => void) {
    const gl = this.gl;
    gl.useProgram(p);
    gl.bindFramebuffer(gl.FRAMEBUFFER, target ? target.f : null);
    gl.viewport(0, 0, target ? target.w : this.canvas.width, target ? target.h : this.canvas.height);
    const loc = gl.getAttribLocation(p, 'p'); gl.bindBuffer(gl.ARRAY_BUFFER, this.buf); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    tex.forEach(([name, t], i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(gl.getUniformLocation(p, name), i); });
    u(gl, p);
    gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  }
  render(o: { time: number; hz: number; amb: number; lift: number[]; gain: number[]; sat: number; fog: number[]; fogA: number; bloom: number; grain: number; flash: number; flashC: number[]; camx: number; quality: string }) {
    const gl = this.gl, [a, b, c, d] = this.fbo, U = (p: WebGLProgram, n: string) => gl.getUniformLocation(p, n);
    this.draw(this.prog.bright, a, [['em', this.tex.em], ['sc', this.tex.sc]], () => {});
    const blur = (src: typeof a, dst: typeof a, dx: number, dy: number) => this.draw(this.prog.blur, dst, [['t', src.t]], (g, p) => g.uniform2f(U(p, 'd'), dx / src.w, dy / src.h));
    blur(a, b, 1, 0); blur(b, a, 0, 1);
    if (o.quality !== 'low') { blur(a, c, 1.5, 0); blur(c, d, 0, 1.5); blur(d, c, 2, 0); blur(c, d, 0, 2); } else { blur(a, d, 1, 0); }
    this.draw(this.prog.final, null, [['sc', this.tex.sc], ['lt', this.tex.lt], ['b1', a.t], ['b2', d.t], ['em', this.tex.em]], (g, p) => {
      g.uniform2f(U(p, 'res'), this.canvas.width, this.canvas.height); g.uniform2f(U(p, 'view'), this.vw, this.vh);
      g.uniform1f(U(p, 'time'), o.time); g.uniform1f(U(p, 'hz'), o.hz); g.uniform1f(U(p, 'amb'), o.amb);
      g.uniform3fv(U(p, 'lift'), o.lift); g.uniform3fv(U(p, 'gain'), o.gain); g.uniform1f(U(p, 'sat'), o.sat);
      g.uniform3fv(U(p, 'fogc'), o.fog); g.uniform1f(U(p, 'fogA'), o.fogA); g.uniform1f(U(p, 'bloomK'), o.bloom); g.uniform1f(U(p, 'grainK'), o.grain);
      g.uniform1f(U(p, 'flash'), o.flash); g.uniform3fv(U(p, 'flashC'), o.flashC); g.uniform1f(U(p, 'camx'), o.camx);
    });
  }
}
