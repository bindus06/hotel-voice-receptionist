import { useEffect, useRef, useState } from "react";

export type Line = { role: "guest" | "ai"; text: string; done?: boolean };
export type Status = "Ready" | "Connecting" | "Listening" | "Receptionist speaking" | "Disconnected" | "Error";

export function useVoice() {
  const [status, setStatus] = useState<Status>("Ready");
  const [lines, setLines] = useState<Line[]>([]);
  const [error, setError] = useState("");
  const stopRef = useRef<() => void>(undefined);

  async function start() {
    stopRef.current?.();
    setLines([]); setError(""); setStatus("Connecting");
    const ctx = new AudioContext();
    const playing = new Set<AudioBufferSourceNode>();
    let stream: MediaStream | undefined, ws: WebSocket | undefined;
    let next = 0, over = false;
    const stop = (end: Status = "Disconnected") => {
      if (over) return;
      over = true;
      ws?.close();
      stream?.getTracks().forEach((t) => t.stop());
      void ctx.close();
      setStatus(end);
    };
    stopRef.current = stop;
    try {
      await ctx.resume();
      stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true } });
      if (over) return stream.getTracks().forEach((t) => t.stop());
      await ctx.audioWorklet.addModule("/mic-worklet.js");
      if (over) return;
      const mic = new AudioWorkletNode(ctx, "mic");
      ctx.createMediaStreamSource(stream).connect(mic);
      mic.connect(ctx.destination);
      ws = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws/voice`);
      ws.binaryType = "arraybuffer";
      let ready = false;
      mic.port.onmessage = (e) => { if (ready && ws?.readyState === WebSocket.OPEN) ws.send(e.data); };
      ws.onclose = () => stop();
      ws.onmessage = ({ data }) => {
        if (over) return;
        if (typeof data !== "string") {
          const pcm = new Int16Array(data);
          const buf = ctx.createBuffer(1, pcm.length, 24000);
          buf.getChannelData(0).set(Float32Array.from(pcm, (v) => v / 32768));
          const src = ctx.createBufferSource();
          src.buffer = buf; src.connect(ctx.destination);
          next = Math.max(next, ctx.currentTime + 0.05);
          src.start(next); next += buf.duration;
          playing.add(src); setStatus("Receptionist speaking");
          src.onended = () => { playing.delete(src); if (!over && !playing.size) setStatus("Listening"); };
          return;
        }
        const m = JSON.parse(data);
        if (m.type === "ready") { ready = true; setStatus("Listening"); }
        if (m.type === "interrupted") { playing.forEach((s) => s.stop()); next = 0; }
        if (m.type === "turn_complete") setLines((l) => l.map((x) => ({ ...x, done: true })));
        if (m.type === "transcript") setLines((l) => {
          const i = l.findLastIndex((x) => x.role === m.role && !x.done);
          return i < 0 ? [...l, { role: m.role, text: m.text }]
            : l.map((x, j) => (j === i ? { ...x, text: x.text + m.text } : x));
        });
        if (m.type === "error") { setError(m.message); stop("Error"); }
      };
    } catch (e) {
      if (over) return;
      setError((e as Error).name === "NotAllowedError"
        ? "Microphone access is blocked. Allow it in the address bar, then try again."
        : `Could not start audio: ${(e as Error).message}`);
      stop("Error");
    }
  }

  useEffect(() => () => stopRef.current?.(), []);
  return { status, lines, error, start, end: () => stopRef.current?.() };
}
