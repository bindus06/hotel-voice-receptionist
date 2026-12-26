// Resamples the microphone to 16 kHz PCM16 and posts 100 ms chunks.
class Mic extends AudioWorkletProcessor {
  out = new Int16Array(1600); n = 0; sum = 0; count = 0; pos = 0;
  process([input]) {
    for (const s of input[0] ?? []) {
      this.sum += s; this.count++; this.pos += 16000;
      if (this.pos < sampleRate) continue;
      this.pos -= sampleRate;
      this.out[this.n++] = Math.max(-1, Math.min(1, this.sum / this.count)) * 32767;
      this.sum = this.count = 0;
      if (this.n === 1600) { this.port.postMessage(this.out.slice().buffer); this.n = 0; }
    }
    return true;
  }
}
registerProcessor("mic", Mic);
