import type { LogItem } from "../types";

type AgentLogProps = {
  items: LogItem[];
  fallbackBefore?: string;
  fallbackAfter?: string;
};

export default function AgentLog({ items, fallbackBefore, fallbackAfter }: AgentLogProps) {
  return (
    <div className="space-y-3">
      <h2 className="text-sm uppercase tracking-[0.2em] text-zinc-400">Agent Log</h2>
      {items.length === 0 ? (
        <div className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4 text-sm text-zinc-400">
          No iterations yet.
        </div>
      ) : (
        items.map((item) => {
          const before = item.before_image_b64 ?? fallbackBefore;
          const after = item.after_image_b64 ?? fallbackAfter;
          return (
            <details
              key={`iteration-${item.iteration}`}
              className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-4"
            >
              <summary className="flex cursor-pointer list-none items-center justify-between gap-3">
                <span className="text-sm font-medium text-zinc-100">Iteration {item.iteration}</span>
                <div className="flex items-center gap-2 text-xs">
                  <span
                    className={`rounded-full px-2 py-1 ${
                      item.eval_result.success
                        ? "bg-emerald-500/20 text-emerald-300"
                        : "bg-red-500/20 text-red-300"
                    }`}
                  >
                    {item.eval_result.success ? "Success" : "Failed"}
                  </span>
                  <span className="rounded-full bg-zinc-800 px-2 py-1 text-zinc-300">
                    Score: {item.eval_result.improvement_score}/10
                  </span>
                </div>
              </summary>
              <div className="mt-3 space-y-3">
                <p className="text-sm text-zinc-300">{item.action.instruction}</p>
                <div className="grid grid-cols-2 gap-3">
                  <div className="overflow-hidden rounded-lg border border-zinc-800 bg-black/40">
                    {before ? (
                      <img
                        src={before}
                        alt="Before edit"
                        className="h-28 w-full object-cover"
                      />
                    ) : (
                      <div className="flex h-28 items-center justify-center text-xs text-zinc-500">
                        before unavailable
                      </div>
                    )}
                  </div>
                  <div className="overflow-hidden rounded-lg border border-zinc-800 bg-black/40">
                    {after ? (
                      <img src={after} alt="After edit" className="h-28 w-full object-cover" />
                    ) : (
                      <div className="flex h-28 items-center justify-center text-xs text-zinc-500">
                        after unavailable
                      </div>
                    )}
                  </div>
                </div>
              </div>
            </details>
          );
        })
      )}
    </div>
  );
}
