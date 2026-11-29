// Procedural WebAudio: a dark ambient bed (drone + choir-ish pad + wind) and small synthesized SFX. No audio files needed.
export class Audio {
  ctx: AudioContext | null = null; master!: GainNode; sfx!: GainNode; amb!: GainNode; on = true; last: Record<string, number> = {};
  start() {
    if (this.ctx) { if (this.ctx.state === 'suspended') this.ctx.resume(); return; }
    try { this.ctx = new (window.AudioContext || (window as any).webkitAudioContext)(); } catch { return; }
    const c = this.ctx;
    this.master = c.createGain(); this.master.gain.value = this.on ? .8 : 0; this.master.connect(c.destination);
    this.sfx = c.createGain(); this.sfx.gain.value = .5; this.sfx.connect(this.master);
    this.amb = c.createGain(); this.amb.gain.value = .0; this.amb.connect(this.master);
    this.amb.gain.linearRampToValueAtTime(.22, c.currentTime + 4);
    // drone: two detuned low saws through a slow lowpass
    const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 260; lp.Q.value = 4; lp.connect(this.amb);
    const lfo = c.createOscillator(); lfo.frequency.value = .05; const lg = c.createGain(); lg.gain.value = 120; lfo.connect(lg); lg.connect(lp.frequency); lfo.start();
    for (const f of [55, 55.4, 82.4]) { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; const g = c.createGain(); g.gain.value = .18; o.connect(g); g.connect(lp); o.start(); }
    // choir pad: sines on a minor chord with slow tremolo
    for (const f of [220, 261.6, 329.6, 392]) {
      const o = c.createOscillator(); o.type = 'sine'; o.frequency.value = f / 2;
      const g = c.createGain(); g.gain.value = .025; const t = c.createOscillator(); t.frequency.value = .1 + Math.random() * .1; const tg = c.createGain(); tg.gain.value = .02;
      t.connect(tg); tg.connect(g.gain); t.start(); o.connect(g); g.connect(this.amb); o.start();
    }
    // wind: filtered noise
    const n = this.noise(4, true); const bp = c.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 500; bp.Q.value = .6;
    const wl = c.createOscillator(); wl.frequency.value = .08; const wg = c.createGain(); wg.gain.value = 300; wl.connect(wg); wg.connect(bp.frequency); wl.start();
    const ng = c.createGain(); ng.gain.value = .12; n.connect(bp); bp.connect(ng); ng.connect(this.amb); n.start();
  }
  setOn(v: boolean) { this.on = v; if (this.ctx) this.master.gain.setTargetAtTime(v ? .8 : 0, this.ctx.currentTime, .1); }
  noise(sec: number, loop = false) {
    const c = this.ctx!; const b = c.createBuffer(1, c.sampleRate * sec, c.sampleRate); const d = b.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    const s = c.createBufferSource(); s.buffer = b; s.loop = loop; return s;
  }
  gate(k: string, ms: number) { const t = performance.now(); if ((this.last[k] ?? 0) + ms > t) return false; this.last[k] = t; return true; }

  // ---------------------------------------------------------------- SFX engine
  // A small bus with a compressor and a short dark reverb so effects sit in the same space as the ambience.
  bus: AudioNode | null = null; wet: GainNode | null = null; nbuf: AudioBuffer | null = null;
  out() {
    const c = this.ctx!;
    if (this.bus) return this.bus;
    const comp = c.createDynamicsCompressor(); comp.threshold.value = -18; comp.knee.value = 12; comp.ratio.value = 4; comp.attack.value = .003; comp.release.value = .15;
    comp.connect(this.sfx);
    const conv = c.createConvolver(); const len = Math.floor(c.sampleRate * 1.6); const ir = c.createBuffer(2, len, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3.2); }
    conv.buffer = ir; const lp = c.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2400;
    this.wet = c.createGain(); this.wet.gain.value = .22; this.wet.connect(conv); conv.connect(lp); lp.connect(comp);
    const dry = c.createGain(); dry.gain.value = 1; dry.connect(comp); dry.connect(this.wet);
    const b = c.createBuffer(1, c.sampleRate * 2, c.sampleRate); const d = b.getChannelData(0);
    for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    this.nbuf = b; this.bus = dry; return dry;
  }
  r(a: number, b: number) { return a + Math.random() * (b - a); }
  /** pitched voice: frequency glide f0 -> f1, fast attack, exponential decay */
  osc(type: OscillatorType, f0: number, f1: number, dur: number, vol: number, delay = 0, atk = .004) {
    const c = this.ctx; if (!c || !this.on) return; const t = c.currentTime + delay;
    const o = c.createOscillator(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, f1), t + dur);
    const g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + atk); g.gain.exponentialRampToValueAtTime(.0008, t + dur);
    o.connect(g); g.connect(this.out()); o.start(t); o.stop(t + dur + .05);
  }
  /** filtered noise burst with a filter sweep */
  nz(dur: number, type: BiquadFilterType, f0: number, f1: number, q: number, vol: number, delay = 0, atk = .002) {
    const c = this.ctx; if (!c || !this.on) return; this.out(); const t = c.currentTime + delay;
    const s = c.createBufferSource(); s.buffer = this.nbuf!; const off = Math.random() * 1.5;
    const f = c.createBiquadFilter(); f.type = type; f.Q.value = q; f.frequency.setValueAtTime(f0, t); f.frequency.exponentialRampToValueAtTime(Math.max(30, f1), t + dur);
    const g = c.createGain(); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(vol, t + atk); g.gain.exponentialRampToValueAtTime(.0008, t + dur);
    s.connect(f); f.connect(g); g.connect(this.bus!); s.start(t, off, dur + .05);
  }
  // kept for UI chimes
  tone(f: number, dur: number, type: OscillatorType = 'sine', vol = .3, slide = 0, delay = 0) { this.osc(type, f, f + slide || f, dur, vol, delay, .01); }
  hiss(dur: number, freq: number, vol = .2, q = 1) { this.nz(dur, 'bandpass', freq, freq, q, vol); }

  /** dry wooden-bone clack: two resonant knocks */
  clack(vol: number, delay = 0) {
    const f = this.r(900, 1500);
    this.nz(.035, 'bandpass', f, f * .9, 9, vol, delay, .001);
    this.osc('triangle', f * .5, f * .42, .03, vol * .35, delay, .001);
  }
  play(k: string) {
    if (!this.ctx || !this.on) return;
    const r = (a: number, b: number) => this.r(a, b);
    switch (k) {
      case 'click': if (this.gate(k, 40)) { this.osc('sine', 1400, 900, .045, .08, 0, .001); this.nz(.02, 'highpass', 4000, 4000, .7, .03); } break;
      // weapon on body: soft transient + muffled thud body, randomised so rapid hits don't machine-gun
      case 'hit': if (this.gate(k, 65)) {
        const v = r(.7, 1);
        this.nz(.018, 'highpass', 2500, 2500, .7, .05 * v, 0, .001);
        this.nz(.09, 'lowpass', r(1400, 2000), 180, 1.2, .2 * v);
        this.osc('sine', r(150, 190), 55, .11, .22 * v, 0, .002);
      } break;
      case 'bone': if (this.gate(k, 80)) { this.clack(r(.12, .18)); if (Math.random() < .5) this.clack(r(.06, .1), r(.03, .06)); } break;
      // soul released from a kill: soft glassy blip, lightly reverberant
      case 'soul': if (this.gate(k, 120)) { const f = r(1100, 1500); this.osc('sine', f, f * 1.5, .22, .035, 0, .01); this.osc('sine', f * 2.01, f * 3, .12, .012, .01, .01); } break;
      case 'level': [523, 659, 784].forEach((f, i) => this.osc('triangle', f, f, .16, .07, i * .045, .004)); break;
      case 'summon': this.osc('sawtooth', 90, 180, .5, .05, 0, .05); this.nz(.5, 'bandpass', 300, 1400, 2, .08, 0, .08); this.clack(.1, .25); this.clack(.08, .32); break;
      // soul burst: airy suck-in, then a deep boom with a bright crack and a long dark tail
      case 'burst':
        this.nz(.18, 'bandpass', 400, 2400, 1.5, .08, 0, .15);
        this.nz(.03, 'highpass', 3000, 3000, .7, .25, .17, .001);
        this.osc('sine', 120, 38, .7, .55, .17, .003);
        this.osc('triangle', 240, 60, .35, .15, .17, .003);
        this.nz(.9, 'lowpass', 5000, 180, .8, .4, .17, .003);
        this.osc('sine', 880, 1760, .6, .03, .2, .05);
        break;
      // raise dead: earth rumble, cracking ground, rising ghost tone
      case 'raise':
        this.nz(1.1, 'lowpass', 220, 90, 1, .35, 0, .2);
        for (let i = 0; i < 5; i++) this.clack(r(.06, .12), .15 + i * r(.07, .12));
        this.osc('sine', 220, 440, 1.0, .05, .2, .3); this.osc('sine', 277, 554, 1.0, .03, .25, .3);
        break;
      // bone wall: rapid rising rattle of bones and a heavy settle
      case 'wall':
        for (let i = 0; i < 8; i++) this.clack(r(.08, .14), i * r(.025, .045));
        this.nz(.3, 'lowpass', 600, 120, 1, .3, .28, .003); this.osc('sine', 90, 45, .3, .3, .28, .003);
        break;
      // plague: wet bubbling and a hissing cloud
      case 'plague':
        this.nz(1.1, 'bandpass', 900, 500, .8, .14, 0, .25);
        for (let i = 0; i < 9; i++) { const f = r(180, 420); this.osc('sine', f, f * r(1.6, 2.4), r(.05, .09), .08, i * r(.05, .11), .003); }
        break;
      // sapper charge / bile ghoul: a short fiery blast
      case 'explode': if (this.gate(k, 120)) {
        this.nz(.025, 'highpass', 2500, 2500, .7, .3, 0, .001);
        this.osc('sine', 100, 35, .5, .5, 0, .002);
        this.nz(.6, 'lowpass', 3500, 120, .9, .45, 0, .002);
        this.nz(.4, 'bandpass', 1200, 300, 1.5, .1, .05, .01);
      } break;
      case 'boss': this.osc('sawtooth', 73, 66, 1.6, .12, 0, .2); this.osc('sawtooth', 110, 100, 1.6, .08, .1, .2); this.nz(1.4, 'lowpass', 300, 80, 1, .2, 0, .4); break;
      case 'victory': [392, 494, 587, 784].forEach((f, i) => this.osc('triangle', f, f, .5, .09, i * .12, .01)); break;
      case 'retreat': this.osc('sawtooth', 196, 90, .8, .08, 0, .02); this.nz(.6, 'lowpass', 800, 150, 1, .15); break;
      case 'relic': [659, 880, 1046, 1318].forEach((f, i) => this.osc('sine', f, f, .45, .07, i * .08, .005)); break;
      // something battering the crypt: stone thump
      case 'crypt': if (this.gate(k, 260)) { this.nz(.22, 'lowpass', 500, 90, 1.5, .3, 0, .002); this.osc('sine', 70, 40, .25, .3, 0, .002); this.nz(.05, 'bandpass', 1800, 1200, 2, .05, .01); } break;
    }
  }
}
export const audio = new Audio();
