type ForgeStatusProps = {
  loading: boolean;
  currentStep: string;
};

export default function ForgeStatus({ loading, currentStep }: ForgeStatusProps) {
  return (
    <div className="rounded-xl border border-zinc-800 bg-zinc-900/70 p-3">
      <div className="mb-2 flex items-center justify-between text-xs uppercase tracking-[0.2em] text-zinc-400">
        <span>Forge Agent</span>
        <span className={loading ? "text-[#E85D24]" : "text-emerald-400"}>
          {loading ? "Running" : "Idle"}
        </span>
      </div>
      <div className="mb-2 flex items-center gap-3">
        <div className="h-2 flex-1 overflow-hidden rounded-full bg-zinc-800">
          <div className={`forge-progress h-full ${loading ? "animate-pulse" : ""}`} />
        </div>
      </div>
      <p className="text-sm text-zinc-200">{currentStep}</p>
    </div>
  );
}
