import { StreamProcessor } from './dsp.js';

class VoiceEngineProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    this.N = options.processorOptions?.N || 1024;
    this.sp = new StreamProcessor(sampleRate, this.N);
    this.params = null; this.eq = null; this.vizCount = 0;
    this.zero = new Float32Array(128);
    this.port.onmessage = ({ data: m }) => {
      if (m.type === 'params') { this.params = m.p; this.sp.engine.setParams(m.p); }
      else if (m.type === 'eq') { this.eq = m; this.sp.engine.setEq(m.df, m.data); }
      else if (m.type === 'N') {
        this.N = m.N; this.sp = new StreamProcessor(sampleRate, m.N);
        if (this.params) this.sp.engine.setParams(this.params, true);
        if (this.eq) this.sp.engine.setEq(this.eq.df, this.eq.data);
      }
    };
  }
  process(inputs, outputs) {
    const inp = inputs[0] && inputs[0][0] ? inputs[0][0] : this.zero;
    const out = outputs[0];
    this.sp.process(inp, out[0]);
    for (let c = 1; c < out.length; c++) out[c].set(out[0]);
    this.vizCount += out[0].length;
    if (this.vizCount >= sampleRate / 30) { this.vizCount = 0; this.port.postMessage(this.sp.engine.viz()); }
    return true;
  }
}
registerProcessor('voice-engine', VoiceEngineProcessor);
