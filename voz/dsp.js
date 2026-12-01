// Motor de transformação de voz: análise (tom, envelope, formantes) e
// processamento por STFT usado tanto ao vivo (AudioWorklet) quanto em arquivos.

export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
export const median = a => { if (!a.length) return 0; const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]; };
export const at = (arr, x) => { x = clamp(x, 0, arr.length - 1); const i = Math.floor(x), f = x - i; return i + 1 < arr.length ? arr[i] * (1 - f) + arr[i + 1] * f : arr[i]; };
const LN10_20 = Math.LN10 / 20;
export const HARMONICS = 24;

// ---------- FFT radix-2 ----------
const fftCache = new Map();
export function getFFT(n) {
  if (fftCache.has(n)) return fftCache.get(n);
  const bits = Math.log2(n), rev = new Uint32Array(n), half = n / 2;
  for (let i = 0; i < n; i++) { let r = 0; for (let b = 0; b < bits; b++) r |= ((i >> b) & 1) << (bits - 1 - b); rev[i] = r; }
  const cs = new Float64Array(half), sn = new Float64Array(half);
  for (let i = 0; i < half; i++) { cs[i] = Math.cos(2 * Math.PI * i / n); sn[i] = Math.sin(2 * Math.PI * i / n); }
  const fft = (re, im, inv) => {
    for (let i = 0; i < n; i++) { const j = rev[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
    const sg = inv ? 1 : -1;
    for (let size = 2; size <= n; size <<= 1) {
      const h = size >> 1, step = n / size;
      for (let i = 0; i < n; i += size) {
        for (let j = i, k = 0; j < i + h; j++, k += step) {
          const c = cs[k], s = sg * sn[k], xr = re[j + h], xi = im[j + h];
          const tr = xr * c - xi * s, ti = xr * s + xi * c;
          re[j + h] = re[j] - tr; im[j + h] = im[j] - ti; re[j] += tr; im[j] += ti;
        }
      }
    }
    if (inv) for (let i = 0; i < n; i++) { re[i] /= n; im[i] /= n; }
  };
  fftCache.set(n, fft);
  return fft;
}
export function sqrtHann(n) {
  const w = new Float64Array(n);
  for (let i = 0; i < n; i++) w[i] = Math.sqrt(0.5 - 0.5 * Math.cos(2 * Math.PI * i / n));
  return w;
}
// Suavização cepstral do log-espectro → envelope espectral (log natural)
export function cepSmooth(fft, n, logmag, L, out, cre, cim) {
  const half = n / 2;
  for (let k = 0; k <= half; k++) cre[k] = logmag[k];
  for (let k = 1; k < half; k++) cre[n - k] = logmag[k];
  cim.fill(0); fft(cre, cim, true);
  for (let i = L; i <= n - L; i++) cre[i] = 0;
  cim.fill(0); fft(cre, cim, false);
  for (let k = 0; k <= half; k++) out[k] = cre[k];
  return out;
}
export const lifterFor = (fs, f0, max) => clamp(Math.round(0.45 * fs / (f0 || 150)), 12, max);

// Formantes F1–F4 como picos do envelope em faixas de frequência
const FRANGES = [[200, 1000], [700, 2700], [1800, 3600], [3000, 5000]];
export function findFormants(env, df, prev) {
  const out = prev ? prev.slice() : [500, 1500, 2500, 3500], found = [false, false, false, false];
  let floor = 0; const w = Math.max(2, Math.round(1500 / df));
  for (let i = 0; i < 4; i++) {
    const lo = Math.max(FRANGES[i][0], floor + 150), hi = FRANGES[i][1];
    let best = -1, bv = -Infinity;
    for (let k = Math.max(1, Math.ceil(lo / df)); k <= Math.min(env.length - 2, Math.floor(hi / df)); k++) {
      if (!(env[k] > env[k - 1] && env[k] >= env[k + 1])) continue;
      // proeminência topográfica: de cada lado, o vale mais fundo antes de um ponto mais alto (até ±1500 Hz)
      let mL = env[k], mR = env[k];
      for (let j = k - 1; j >= Math.max(0, k - w) && env[j] <= env[k]; j--) mL = Math.min(mL, env[j]);
      for (let j = k + 1; j <= Math.min(env.length - 1, k + w) && env[j] <= env[k]; j++) mR = Math.min(mR, env[j]);
      const prom = env[k] - Math.max(mL, mR);
      if (prom >= 0.092) { best = k; break; } // primeiro pico com ≥ 0,8 dB de proeminência
      if (prom > bv) { bv = prom; best = k; }
    }
    if (best > 0) {
      const a = env[best - 1], b = env[best], c = env[best + 1], den = a - 2 * b + c;
      out[i] = (den !== 0 ? best + 0.5 * (a - c) / den : best) * df;
      found[i] = true;
    }
    out[i] = Math.max(out[i], floor + 150);
    floor = out[i];
  }
  out.found = found;
  return out;
}

// ---------- Parâmetros ----------
export function defaultParams() {
  return {
    semi: 0, range: 1, vibDepth: 0, vibRate: 5.5,
    harm: new Array(HARMONICS).fill(0), evenOdd: 0, tilt: 0,
    alpha: 1, resonance: 1, fShift: [1, 1, 1, 1], fGain: [0, 0, 0, 0], fWidth: [1, 1, 1, 1],
    eqAmt: 0, breath: 0, rough: 0, whisper: 0,
    mix: 1, gate: -62, gain: 0, bypass: false, f0ref: 0,
  };
}
export function cloneParams(p) { return JSON.parse(JSON.stringify(p)); }
const BASEBW = [90, 120, 160, 200];

// ---------- Motor por quadro ----------
export class VoiceEngine {
  constructor(fs, N) {
    this.fs = fs; this.N = N; this.HALF = N / 2; this.HOP = N / 4; this.DF = fs / N;
    this.fft = getFFT(N); this.win = sqrtHann(N);
    const H1 = this.HALF + 1;
    for (const k of ['re', 'im', 'zr', 'zi', 'cre', 'cim', 'out']) this[k] = new Float64Array(N);
    for (const k of ['mag', 'ph', 'lm', 'env', 'des', 'eqLn', 'outMag']) this[k] = new Float64Array(H1);
    this.peaks = new Int32Array(H1);
    this.D = Math.max(1, Math.round(fs / 12000)); this.fsd = fs / this.D;
    this.tauMax = Math.floor(this.fsd / 60); this.tauMin = Math.floor(this.fsd / 600);
    this.P = Math.ceil(0.045 * this.fsd) + this.tauMax; this.W = this.P - this.tauMax - 2;
    this.pbuf = new Float32Array(this.P); this.ycmnd = new Float64Array(this.tauMax + 2);
    this.f0 = 0; this.lastF0 = 150; this.hist = [0, 0, 0]; this.logMean = Math.log(150); this.nVoiced = 0; this.voiced = false;
    this.F = [500, 1500, 2500, 3500]; this.Fd = this.F.slice(); this.f0out = 0;
    this.t = 0; this.rmsDb = -120; this.seed = 0x9e3779b9;
    this.tgt = defaultParams(); this.cur = defaultParams();
  }
  setParams(p, immediate) {
    Object.assign(this.tgt, p);
    if (immediate) this.cur = cloneParams(this.tgt);
  }
  setEq(df, data) {
    for (let k = 0; k <= this.HALF; k++) { const x = k * this.DF / df; this.eqLn[k] = data && x < data.length - 1 ? at(data, x) : 0; }
  }
  rand() { let x = this.seed; x ^= x << 13; x ^= x >>> 17; x ^= x << 5; this.seed = x >>> 0; return this.seed / 4294967296; }
  gauss() { return Math.sqrt(-2 * Math.log(this.rand() + 1e-12)) * Math.cos(2 * Math.PI * this.rand()); }
  smooth() {
    const a = 0.3, c = this.cur, t = this.tgt;
    for (const k in t) {
      const v = t[k];
      if (Array.isArray(v)) { for (let i = 0; i < v.length; i++) c[k][i] += (v[i] - c[k][i]) * a; }
      else if (typeof v === 'number' && k !== 'f0ref') c[k] += (v - c[k]) * a;
      else c[k] = v;
    }
  }
  pitch(fifo) {
    const { D, P, pbuf, N, HOP, W, tauMin, tauMax } = this, d = this.ycmnd, m = Math.floor(HOP / D);
    pbuf.copyWithin(0, m);
    for (let i = 0; i < m; i++) { let s = 0; const b = N - m * D + i * D; for (let j = 0; j < D; j++) s += fifo[b + j]; pbuf[P - m + i] = s / D; }
    let run = 0, best = -1; d[0] = 1;
    for (let tau = 1; tau <= tauMax + 1; tau++) {
      let s = 0; for (let i = 0; i < W; i++) { const v = pbuf[i] - pbuf[i + tau]; s += v * v; }
      run += s; d[tau] = run > 0 ? s * tau / run : 1;
    }
    for (let tau = tauMin; tau <= tauMax; tau++) if (d[tau] < 0.15) { while (tau + 1 <= tauMax && d[tau + 1] < d[tau]) tau++; best = tau; break; }
    let f = 0;
    if (best > 0 && this.rmsDb > Math.max(-65, this.cur.gate)) {
      const a = d[best - 1], b = d[best], c = d[best + 1], den = a - 2 * b + c;
      f = this.fsd / (den !== 0 ? best + 0.5 * (a - c) / den : best);
    }
    this.hist.shift(); this.hist.push(f);
    const voicedCount = this.hist.filter(v => v > 0).length;
    this.voiced = f > 0 && voicedCount >= 2;
    if (this.voiced) {
      this.f0 = median(this.hist.filter(v => v > 0));
      this.lastF0 = this.f0;
      this.nVoiced++;
      this.logMean += Math.max(1 / this.nVoiced, 0.004) * (Math.log(this.f0) - this.logMean);
    } else this.f0 = 0;
  }
  processFrame(fifo) {
    const { N, HALF, HOP, DF, fs, win, re, im, zr, zi, mag, ph, lm, env, des, fft } = this;
    this.smooth();
    const p = this.cur;
    let e = 0; for (let i = 0; i < N; i++) e += fifo[i] * fifo[i];
    this.rmsDb = 10 * Math.log10(e / N + 1e-12);
    this.pitch(fifo);
    for (let i = 0; i < N; i++) { re[i] = fifo[i] * win[i]; im[i] = 0; }
    fft(re, im, false);
    let mx = 0;
    for (let k = 0; k <= HALF; k++) { mag[k] = Math.hypot(re[k], im[k]); ph[k] = Math.atan2(im[k], re[k]); lm[k] = Math.log(mag[k] + 1e-9); if (mag[k] > mx) mx = mag[k]; }
    const f0use = this.voiced ? this.f0 : this.lastF0;
    cepSmooth(fft, N, lm, lifterFor(fs, f0use, HALF - 2), env, this.cre, this.cim);
    if (this.voiced) { const nf = findFormants(env, DF, this.F); for (let i = 0; i < 4; i++) this.F[i] += (nf[i] - this.F[i]) * 0.25; }

    // razão de tom
    let semis = p.semi + p.vibDepth * Math.sin(2 * Math.PI * p.vibRate * this.t * HOP / fs);
    if (p.rough > 0.001) semis += p.rough * 0.6 * this.gauss();
    let r = 2 ** (semis / 12);
    if (this.voiced) { const ref = p.f0ref > 0 ? Math.log(p.f0ref) : this.logMean; r *= Math.exp((Math.log(this.f0) - ref) * (p.range - 1)); }
    r = clamp(r, 0.25, 4);
    this.f0out = this.voiced ? this.f0 * r : 0;

    // deformação do envelope: âncoras F1–F4 → novas posições
    const nyq = fs / 2, a = [0, ...this.F, nyq], b = [0, 0, 0, 0, 0, nyq];
    for (let i = 0; i < 4; i++) b[i + 1] = clamp(p.alpha * p.fShift[i] * this.F[i], b[i] + 40, nyq - 400 + i * 80);
    this.Fd = b.slice(1, 5);
    let em = 0, ec = 0; for (let k = Math.ceil(100 / DF); k <= Math.floor(5000 / DF); k++) { em += env[k]; ec++; } em /= ec;
    let seg = 0;
    for (let k = 0; k <= HALF; k++) {
      const f = k * DF;
      while (seg < 4 && f > b[seg + 1]) seg++;
      const fsrc = a[seg] + (f - b[seg]) * (a[seg + 1] - a[seg]) / (b[seg + 1] - b[seg]);
      let v = at(env, fsrc / DF);
      v = em + p.resonance * (v - em);
      for (let i = 0; i < 4; i++) {
        if (Math.abs(p.fGain[i]) < 0.05) continue;
        const x = (f - b[i + 1]) / (BASEBW[i] * p.fWidth[i]);
        if (x > -4 && x < 4) v += p.fGain[i] * LN10_20 * Math.exp(-0.5 * x * x);
      }
      if (f > 50) v += p.tilt * LN10_20 * Math.log2(f / 500);
      des[k] = v + p.eqAmt * this.eqLn[k];
    }
    zr.fill(0); zi.fill(0);
    const harmAmt = 1 - clamp(p.whisper, 0, 1);
    let exc2 = 0; for (let k = 1; k < HALF; k++) { const x = Math.exp(lm[k] - env[k]); exc2 += x * x; } exc2 = Math.sqrt(exc2 / (HALF - 1));
    if (harmAmt > 0.001 && mx > 0) {
      const peaks = this.peaks, floor = mx * 1e-4; let np = 0;
      if (f0use / DF < 4) { // harmônicos muito próximos (janela curta): vizinhança de ±1 bin
        for (let k = 1; k <= HALF - 1; k++) if (mag[k] > floor && mag[k] > mag[k - 1] && mag[k] >= mag[k + 1]) peaks[np++] = k;
      } else {
        for (let k = 2; k <= HALF - 2; k++) if (mag[k] > floor && mag[k] > mag[k - 1] && mag[k] >= mag[k + 1] && mag[k] > mag[k - 2] && mag[k] >= mag[k + 2]) peaks[np++] = k;
      }
      if (!np) peaks[np++] = 0;
      const tm = this.t % 4;
      for (let i = 0; i < np; i++) {
        const lo = i === 0 ? 0 : Math.floor((peaks[i - 1] + peaks[i]) / 2) + 1;
        const hi = i === np - 1 ? HALF : Math.floor((peaks[i] + peaks[i + 1]) / 2);
        const s = Math.round(peaks[i] * (r - 1));
        const theta = ((((s % 4) + 4) % 4) * tm % 4) * Math.PI / 2; // 2π·s·HOP·t/N, HOP = N/4
        let hg = 0;
        if (this.voiced && this.f0out > 0) {
          const h = Math.round((peaks[i] + s) * DF / this.f0out);
          if (h >= 1 && h <= HARMONICS) hg = (p.harm[h - 1] + (h % 2 === 0 ? p.evenOdd / 2 : h > 1 ? -p.evenOdd / 2 : 0)) * LN10_20;
          if (p.rough > 0.001) hg += p.rough * 0.35 * this.gauss();
        }
        for (let j = lo; j <= hi; j++) {
          const k = j + s; if (k < 0 || k > HALF) continue;
          const A = mag[j] * Math.exp(des[k] - env[j] + hg) * harmAmt, P = ph[j] + theta;
          zr[k] += A * Math.cos(P); zi[k] += A * Math.sin(P);
        }
      }
    }
    const nAmt = p.breath * 0.5 + clamp(p.whisper, 0, 1);
    if (nAmt > 0.001 && mx > 0) {
      const base = exc2 * nAmt * 3.9; // calibrado para o sussurro ter o mesmo volume da voz
      for (let k = 1; k < HALF; k++) { const A = base * Math.exp(des[k]), P = 2 * Math.PI * this.rand(); zr[k] += A * Math.cos(P); zi[k] += A * Math.sin(P); }
    }
    zi[0] = 0; zi[HALF] = 0;
    for (let k = 0; k <= HALF; k++) this.outMag[k] = Math.hypot(zr[k], zi[k]);
    for (let k = 1; k < HALF; k++) { zr[N - k] = zr[k]; zi[N - k] = -zi[k]; }
    fft(zr, zi, true);
    const out = this.out;
    for (let i = 0; i < N; i++) out[i] = zr[i] * win[i] * 0.5;
    this.t++;
    return out;
  }
  // Dados resumidos para a visualização (frequências log-espaçadas)
  viz(points = 240, fMin = 60, fMax = 8000) {
    const fm = Math.min(fMax, this.fs / 2), inDb = new Float32Array(points), outDb = new Float32Array(points), envDb = new Float32Array(points);
    const k20 = 20 / Math.LN10;
    for (let i = 0; i < points; i++) {
      const f = fMin * (fm / fMin) ** (i / (points - 1)), x = f / this.DF;
      inDb[i] = 20 * Math.log10(at(this.mag, x) + 1e-9);
      outDb[i] = 20 * Math.log10(at(this.outMag, x) + 1e-9);
      envDb[i] = at(this.des, x) * k20;
    }
    return { type: 'viz', inDb, outDb, envDb, fMin, fMax: fm, f0: this.f0, f0out: this.f0out, voiced: this.voiced, F: this.F.slice(), Fd: this.Fd.slice(), rmsDb: this.rmsDb, logMean: this.logMean };
  }
}

// ---------- Processamento contínuo (amostra a amostra, latência N − HOP) ----------
export class StreamProcessor {
  constructor(fs, N) {
    this.fs = fs; this.N = N; this.HOP = N / 4; this.lat = N - this.HOP;
    this.engine = new VoiceEngine(fs, N);
    this.inF = new Float32Array(N); this.outF = new Float32Array(N); this.acc = new Float64Array(2 * N);
    this.rover = this.lat; this.gateG = 0; this.gateT = 0; this.hold = 0;
  }
  process(inp, out) {
    const e = this.engine, { N, HOP, lat, inF, outF, acc } = this;
    for (let n = 0; n < out.length; n++) {
      const p = e.cur, x = inp ? inp[n] || 0 : 0;
      inF[this.rover] = x;
      const wet = outF[this.rover - lat], dry = inF[this.rover - lat];
      this.gateG += (this.gateT - this.gateG) * (this.gateT > this.gateG ? 0.01 : 0.0008);
      let y = p.bypass ? dry : (p.mix * wet + (1 - p.mix) * dry) * this.gateG * 10 ** (p.gain / 20);
      const ay = Math.abs(y);
      if (ay > 0.8) y = Math.sign(y) * (0.8 + 0.2 * Math.tanh((ay - 0.8) / 0.2));
      out[n] = y;
      if (++this.rover >= N) {
        this.rover = lat;
        const fr = e.processFrame(inF);
        for (let i = 0; i < N; i++) acc[i] += fr[i];
        for (let i = 0; i < HOP; i++) outF[i] = acc[i];
        acc.copyWithin(0, HOP); acc.fill(0, 2 * N - HOP);
        inF.copyWithin(0, HOP);
        if (e.rmsDb > e.cur.gate) { this.gateT = 1; this.hold = Math.ceil(0.25 * this.fs / HOP); }
        else if (this.hold > 0) this.hold--; else this.gateT = 0;
      }
    }
  }
}

export function renderOffline(x, fs, N, params, eq) {
  const sp = new StreamProcessor(fs, N);
  sp.engine.setParams(cloneParams(params), true);
  if (eq) sp.engine.setEq(eq.df, eq.data);
  sp.gateG = 1;
  const inp = new Float32Array(x.length + sp.lat); inp.set(x);
  const out = new Float32Array(inp.length);
  for (let i = 0; i < inp.length; i += 128) sp.process(inp.subarray(i, i + 128), out.subarray(i, i + 128));
  return out.slice(sp.lat);
}

// ---------- Análise de gravações (a 32 kHz) ----------
export const AFS = 32000, AN = 2048;
const AHALF = AN / 2, AHOP = AN / 4, ADF = AFS / AN;
const awin = sqrtHann(AN), afft = getFFT(AN);

export function pitchList(x) {
  const n2 = x.length >> 1, y = new Float32Array(n2);
  for (let i = 0; i < n2; i++) y[i] = 0.5 * (x[2 * i] + x[2 * i + 1]);
  const W = 512, hop = 256, tMin = Math.floor(16000 / 500), tMax = Math.ceil(16000 / 60);
  const d = new Float64Array(tMax + 2), rms = [], f0 = [];
  for (let off = 0; off + W + tMax + 2 < n2; off += hop) {
    let e = 0; for (let i = 0; i < W; i++) e += y[off + i] * y[off + i];
    rms.push(Math.sqrt(e / W));
    let run = 0, best = -1; d[0] = 1;
    for (let tau = 1; tau <= tMax + 1; tau++) {
      let s = 0; for (let i = 0; i < W; i++) { const v = y[off + i] - y[off + i + tau]; s += v * v; }
      run += s; d[tau] = run > 0 ? s * tau / run : 1;
    }
    for (let tau = tMin; tau <= tMax; tau++) if (d[tau] < 0.15) { while (tau + 1 <= tMax && d[tau + 1] < d[tau]) tau++; best = tau; break; }
    if (best > 0) { const a = d[best - 1], b = d[best], c = d[best + 1], den = a - 2 * b + c; f0.push(16000 / (den !== 0 ? best + 0.5 * (a - c) / den : best)); }
    else f0.push(0);
  }
  const s = [...rms].sort((a, b) => a - b), p95 = s[Math.floor(s.length * 0.95)] || 0;
  return f0.filter((f, i) => f > 0 && rms[i] > 0.12 * p95);
}
export const pitchTrack = x => median(pitchList(x));
function stdSemis(list) {
  if (list.length < 3) return 0;
  const l = list.map(f => 12 * Math.log2(f)), m = l.reduce((a, b) => a + b, 0) / l.length;
  return Math.sqrt(l.reduce((a, b) => a + (b - m) ** 2, 0) / l.length);
}
// Envelope médio + "harmonicidade" (desvio dos picos harmônicos em relação ao envelope)
export function avgEnvelope(x, L) {
  const rms = [];
  for (let t = 0; t * AHOP + AN <= x.length; t++) { let e = 0; for (let i = 0; i < AN; i++) { const v = x[t * AHOP + i]; e += v * v; } rms.push(Math.sqrt(e / AN)); }
  const s = [...rms].sort((a, b) => a - b), thr = 0.2 * (s[Math.floor(s.length * 0.95)] || 0);
  const acc = new Float64Array(AHALF + 1), lm = new Float64Array(AHALF + 1), env = new Float64Array(AHALF + 1);
  const re = new Float64Array(AN), im = new Float64Array(AN), cre = new Float64Array(AN), cim = new Float64Array(AN);
  let cnt = 0, hv = 0;
  const k0 = Math.ceil(1000 / ADF), k1 = Math.floor(4000 / ADF);
  for (let t = 0; t < rms.length; t++) {
    if (rms[t] <= thr) continue;
    for (let i = 0; i < AN; i++) { re[i] = x[t * AHOP + i] * awin[i]; im[i] = 0; }
    afft(re, im, false);
    for (let k = 0; k <= AHALF; k++) lm[k] = Math.log(Math.hypot(re[k], im[k]) + 1e-7);
    cepSmooth(afft, AN, lm, L, env, cre, cim);
    for (let k = 0; k <= AHALF; k++) acc[k] += env[k];
    let v = 0; for (let k = k0; k <= k1; k++) v += (lm[k] - env[k]) ** 2; hv += Math.sqrt(v / (k1 - k0 + 1));
    cnt++;
  }
  if (cnt) { for (let k = 0; k <= AHALF; k++) acc[k] /= cnt; hv /= cnt; }
  acc.harm = hv;
  return acc;
}
export function estimateAlpha(Es, Et) {
  const k0 = Math.ceil(150 / ADF), k1 = Math.floor(4500 / ADF);
  let best = 1, bestErr = Infinity;
  for (let a = 0.6; a <= 1.6001; a += 0.005) {
    let m = 0; const d = [];
    for (let k = k0; k <= k1; k++) { const v = Et[k] - at(Es, k / a); d.push(v); m += v; }
    m /= d.length; let err = 0; for (const v of d) err += (v - m) * (v - m);
    if (err < bestErr) { bestErr = err; best = a; }
  }
  return best;
}
export function eqCurve(Es, Et, alpha) {
  const g = new Float64Array(AHALF + 1), k0 = Math.ceil(100 / ADF), k1 = Math.floor(7000 / ADF);
  for (let k = 0; k <= AHALF; k++) g[k] = Et[k] - at(Es, k / alpha);
  let m = 0; for (let k = k0; k <= k1; k++) m += g[k]; m /= (k1 - k0 + 1);
  const lim = Math.log(10 ** (15 / 20));
  for (let k = 0; k <= AHALF; k++) g[k] = clamp(g[k] - m, -lim, lim);
  const sm = new Float32Array(AHALF + 1), R = 6;
  for (let k = 0; k <= AHALF; k++) { let s = 0, c = 0; for (let j = k - R; j <= k + R; j++) if (j >= 0 && j <= AHALF) { s += g[j]; c++; } sm[k] = s / c; }
  return sm;
}
// Compara a sua voz com a voz alvo e devolve os parâmetros que levam uma à outra
export function compare(src, tgt) {
  const ls = pitchList(src), lt = pitchList(tgt), f0s = median(ls), f0t = median(lt);
  const L = Math.round(0.8 * Math.min(lifterFor(AFS, f0s, 160), lifterFor(AFS, f0t, 160)));
  const Es = avgEnvelope(src, L), Et = avgEnvelope(tgt, L);
  const alpha = estimateAlpha(Es, Et);
  const Fs = findFormants(Es, ADF), Ft = findFormants(Et, ADF);
  // ajuste por formante além da escala geral; valores extremos indicam detecção duvidosa e são ignorados
  const fShift = Fs.map((f, i) => { const v = Ft[i] / (f * alpha); return Fs.found[i] && Ft.found[i] && v > 0.8 && v < 1.25 ? v : 1; });
  const ss = stdSemis(ls), st = stdSemis(lt);
  const range = ss > 0.3 && st > 0 ? clamp(st / ss, 0, 2) : 1;
  const breath = Es.harm > 0 ? clamp((Es.harm - Et.harm) / Es.harm * 2, 0, 1) : 0;
  return {
    f0s, f0t, semi: f0s && f0t ? 12 * Math.log2(f0t / f0s) : 0, alpha, Fs, Ft, fShift, range, breath,
    eq: { df: ADF, data: eqCurve(Es, Et, alpha) }, Es, Et, df: ADF,
  };
}

// ---------- Utilidades de áudio (thread principal) ----------
export async function decodeAudio(arrayBuf) {
  const ctx = new (globalThis.AudioContext || globalThis.webkitAudioContext)();
  try { return await ctx.decodeAudioData(arrayBuf); } finally { ctx.close(); }
}
export async function resampleMono(buf, rate) {
  const off = new OfflineAudioContext(1, Math.max(1, Math.ceil(buf.duration * rate)), rate);
  const s = off.createBufferSource(); s.buffer = buf; s.connect(off.destination); s.start();
  return (await off.startRendering()).getChannelData(0).slice();
}
export function wavBlob(x, fs) {
  const b = new ArrayBuffer(44 + x.length * 2), v = new DataView(b);
  const w = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
  w(0, 'RIFF'); v.setUint32(4, 36 + x.length * 2, true); w(8, 'WAVE'); w(12, 'fmt ');
  v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, fs, true);
  v.setUint32(28, fs * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, x.length * 2, true);
  for (let i = 0; i < x.length; i++) v.setInt16(44 + i * 2, clamp(x[i], -1, 1) * 32767, true);
  return new Blob([b], { type: 'audio/wav' });
}
