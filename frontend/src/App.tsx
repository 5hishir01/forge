import { type ChangeEvent, useEffect, useMemo, useState } from "react";

import AgentLog from "./components/AgentLog";
import ForgeStatus from "./components/ForgeStatus";
import ResultPanel from "./components/ResultPanel";
import type { ForgeMode, ForgeResponse, LogItem, RepairResponse } from "./types";

const STATUS_STEPS = [
  "Refining prompt...",
  "Generating base image...",
  "Analyzing...",
  "Planning repairs...",
  "Applying edit 1/3...",
  "Evaluating...",
  "Done",
];

function withDataPrefix(base64: string): string {
  return `data:image/png;base64,${base64}`;
}

export default function App() {
  const [mode, setMode] = useState<ForgeMode>("generate");
  const [loading, setLoading] = useState(false);
  const [statusIndex, setStatusIndex] = useState(0);
  const [text, setText] = useState("");
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [refinedPrompt, setRefinedPrompt] = useState("");
  const [iterations, setIterations] = useState(0);
  const [log, setLog] = useState<LogItem[]>([]);
  const [originalImage, setOriginalImage] = useState<string>();
  const [finalImage, setFinalImage] = useState<string>();

  useEffect(() => {
    if (!loading) {
      return;
    }
    const interval = window.setInterval(() => {
      setStatusIndex((current) => Math.min(current + 1, STATUS_STEPS.length - 2));
    }, 900);
    return () => window.clearInterval(interval);
  }, [loading]);

  const statusText = useMemo(() => STATUS_STEPS[statusIndex], [statusIndex]);

  async function onGenerateSubmit() {
    if (!text.trim()) {
      setError("Enter a scientific concept description.");
      return;
    }
    try {
      setLoading(true);
      setStatusIndex(0);
      setError(null);
      const response = await fetch("/forge", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text: text.trim() }),
      });
      if (!response.ok) {
        throw new Error(`Forge request failed (${response.status})`);
      }
      const payload = (await response.json()) as ForgeResponse;
      setIterations(payload.iterations ?? 0);
      setRefinedPrompt(payload.refined_prompt ?? "");
      setLog(payload.log ?? []);
      setOriginalImage(withDataPrefix(payload.base_image_b64));
      setFinalImage(withDataPrefix(payload.final_image_b64));
      setStatusIndex(STATUS_STEPS.length - 1);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  async function onRepairSubmit() {
    if (!uploadFile) {
      setError("Select an image to repair.");
      return;
    }
    try {
      setLoading(true);
      setStatusIndex(2);
      setError(null);
      const form = new FormData();
      form.append("image", uploadFile);
      const response = await fetch("/repair", {
        method: "POST",
        body: form,
      });
      if (!response.ok) {
        throw new Error(`Repair request failed (${response.status})`);
      }
      const payload = (await response.json()) as RepairResponse;
      setIterations(payload.iterations ?? 0);
      setRefinedPrompt("");
      setLog(payload.log ?? []);
      setOriginalImage(withDataPrefix(payload.original_image_b64));
      setFinalImage(withDataPrefix(payload.final_image_b64));
      setStatusIndex(STATUS_STEPS.length - 1);
    } catch (requestError) {
      setError(requestError instanceof Error ? requestError.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  function onUploadChange(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0] ?? null;
    setUploadFile(file);
  }

  return (
    <main className="min-h-screen bg-zinc-950 text-zinc-100">
      <div className="mx-auto flex w-full max-w-7xl flex-col gap-6 px-6 py-8">
        <header className="space-y-2">
          <h1 className="text-3xl font-semibold tracking-tight">Forge</h1>
          <p className="text-sm text-zinc-400">Scientific illustration generation and repair.</p>
        </header>

        <div className="grid gap-6 lg:grid-cols-[360px_1fr]">
          <section className="space-y-4 rounded-2xl border border-zinc-800 bg-zinc-900/50 p-4">
            <div className="grid grid-cols-2 rounded-lg bg-zinc-900 p-1">
              <button
                className={`rounded-md px-3 py-2 text-sm ${
                  mode === "generate" ? "bg-[#E85D24] text-white" : "text-zinc-300"
                }`}
                onClick={() => setMode("generate")}
                type="button"
              >
                Generate
              </button>
              <button
                className={`rounded-md px-3 py-2 text-sm ${
                  mode === "repair" ? "bg-[#E85D24] text-white" : "text-zinc-300"
                }`}
                onClick={() => setMode("repair")}
                type="button"
              >
                Repair
              </button>
            </div>

            <ForgeStatus loading={loading} currentStep={statusText} />

            {mode === "generate" ? (
              <div className="space-y-3">
                <label className="block text-sm text-zinc-300" htmlFor="concept">
                  Scientific concept
                </label>
                <textarea
                  id="concept"
                  className="min-h-36 w-full rounded-xl border border-zinc-700 bg-zinc-950 p-3 text-sm outline-none ring-[#E85D24] transition focus:ring-2"
                  value={text}
                  onChange={(event) => setText(event.target.value)}
                  placeholder="Example: Cross section of a neuron synapse with labels for vesicles, neurotransmitters, and receptors."
                />
                <button
                  type="button"
                  className="w-full rounded-xl bg-[#E85D24] px-4 py-2 text-sm font-medium text-white hover:brightness-110 disabled:opacity-50"
                  onClick={onGenerateSubmit}
                  disabled={loading}
                >
                  Run Forge
                </button>
              </div>
            ) : (
              <div className="space-y-3">
                <label className="block text-sm text-zinc-300" htmlFor="upload">
                  Upload degraded illustration
                </label>
                <input
                  id="upload"
                  type="file"
                  accept="image/*"
                  onChange={onUploadChange}
                  className="w-full rounded-xl border border-zinc-700 bg-zinc-950 p-3 text-sm file:mr-3 file:rounded-md file:border-0 file:bg-[#E85D24] file:px-3 file:py-1.5 file:text-white"
                />
                <button
                  type="button"
                  className="w-full rounded-xl bg-[#E85D24] px-4 py-2 text-sm font-medium text-white hover:brightness-110 disabled:opacity-50"
                  onClick={onRepairSubmit}
                  disabled={loading}
                >
                  Repair Image
                </button>
              </div>
            )}

            {refinedPrompt && (
              <div className="rounded-xl border border-zinc-800 bg-zinc-950/60 p-3">
                <p className="mb-1 text-xs uppercase tracking-[0.2em] text-zinc-500">Refined Prompt</p>
                <p className="text-sm text-zinc-300">{refinedPrompt}</p>
              </div>
            )}
            <p className="text-xs text-zinc-500">Iterations: {iterations}</p>
            {error && <p className="text-sm text-red-300">{error}</p>}
          </section>

          <section className="space-y-6">
            <ResultPanel original={originalImage} final={finalImage} />
            <AgentLog items={log} fallbackBefore={originalImage} fallbackAfter={finalImage} />
          </section>
        </div>
      </div>
    </main>
  );
}
