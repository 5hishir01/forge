import { useMemo, useState } from "react";

type ResultPanelProps = {
  original?: string;
  final?: string;
};

export default function ResultPanel({ original, final }: ResultPanelProps) {
  const [divider, setDivider] = useState(50);
  const disabled = useMemo(() => !original || !final, [original, final]);

  return (
    <section className="space-y-3">
      <div className="flex items-center justify-between">
        <h2 className="text-sm uppercase tracking-[0.2em] text-zinc-400">Result</h2>
        {!disabled && <span className="text-xs text-zinc-500">Drag to compare</span>}
      </div>
      <div className="relative overflow-hidden rounded-2xl border border-zinc-800 bg-zinc-950">
        {disabled ? (
          <div className="flex h-[440px] items-center justify-center text-sm text-zinc-500">
            Generate or upload an image to begin.
          </div>
        ) : (
          <>
            <img src={original} alt="Original" className="h-[440px] w-full object-contain" />
            <div className="pointer-events-none absolute inset-0">
              <div className="h-full overflow-hidden" style={{ width: `${divider}%` }}>
                <img src={final} alt="Final" className="h-[440px] w-full object-contain" />
              </div>
            </div>
            <div className="pointer-events-none absolute inset-y-0" style={{ left: `${divider}%` }}>
              <div className="h-full w-px bg-[#E85D24]" />
            </div>
          </>
        )}
      </div>
      {!disabled && (
        <input
          type="range"
          min={0}
          max={100}
          value={divider}
          onChange={(event) => setDivider(Number(event.target.value))}
          className="w-full accent-[#E85D24]"
        />
      )}
    </section>
  );
}
