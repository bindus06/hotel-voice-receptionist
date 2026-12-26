import { Mic, PhoneOff } from "lucide-react";
import { useVoice } from "../hooks/useVoice";

export default function Receptionist() {
  const { status, lines, error, start, end } = useVoice();
  const live = ["Connecting", "Listening", "Receptionist speaking"].includes(status);
  return (
    <main className="min-h-screen flex flex-col items-center gap-5 p-6 bg-[#0f2f3a] text-[#efe6d5]">
      <h1 className="font-serif text-4xl text-center">Grand Azure Resort & Spa</h1>
      <p role="status">{status}</p>
      <button onClick={live ? end : start} aria-label={live ? "End conversation" : "Start conversation"}
        className="rounded-full p-9 bg-[#c9a66b] text-[#0f2f3a] focus-visible:outline-4">
        {live ? <PhoneOff size={36} /> : <Mic size={36} />}
      </button>
      {error && <p role="alert" className="text-amber-200">{error}</p>}
      <ul aria-live="polite" className="w-full max-w-xl space-y-3">
        {lines.map((l, i) => (
          <li key={i} className={`w-fit max-w-[85%] rounded-2xl px-4 py-2 ${l.role === "guest" ? "ml-auto bg-[#c9a66b] text-[#0f2f3a]" : "bg-white/10"}`}>
            <span className="sr-only">{l.role === "guest" ? "You: " : "Receptionist: "}</span>{l.text}
          </li>
        ))}
      </ul>
      <p className="text-sm">Fictional demo hotel. Do not share real personal details.</p>
    </main>
  );
}
