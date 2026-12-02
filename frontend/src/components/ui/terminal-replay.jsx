import { useEffect, useState } from 'react';
import { RotateCcw } from 'lucide-react';

export default function TerminalReplay({ lines = [] }) {
  const [visibleCount, setVisibleCount] = useState(0);

  useEffect(() => {
    setVisibleCount(0);
    if (!lines.length) return undefined;
    const timer = setInterval(() => {
      setVisibleCount(prev => {
        if (prev >= lines.length) {
          clearInterval(timer);
          return prev;
        }
        return prev + 1;
      });
    }, 450);
    return () => clearInterval(timer);
  }, [lines]);

  const replay = () => {
    setVisibleCount(0);
    let idx = 0;
    const timer = setInterval(() => {
      idx += 1;
      setVisibleCount(idx);
      if (idx >= lines.length) clearInterval(timer);
    }, 450);
  };

  return (
    <div className="rounded-2xl border border-white/10 bg-zinc-950/90 backdrop-blur-xl overflow-hidden shadow-2xl">
      <div className="flex items-center justify-between px-4 py-3 border-b border-white/10 bg-white/[0.03]">
        <div className="flex items-center gap-2">
          <span className="w-3 h-3 rounded-full bg-rose-500/80" />
          <span className="w-3 h-3 rounded-full bg-amber-500/80" />
          <span className="w-3 h-3 rounded-full bg-emerald-500/80" />
          <span className="ml-2 text-xs font-mono text-zinc-400">
            (venv) PS D:\Pothole Detection\Pothole-Detection
          </span>
        </div>
        <button
          type="button"
          onClick={replay}
          className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs text-zinc-300 hover:text-white bg-white/5 hover:bg-white/10 transition cursor-pointer"
        >
          <RotateCcw className="w-3.5 h-3.5" />
          Replay
        </button>
      </div>

      <div className="p-5 font-mono text-xs sm:text-sm space-y-2 min-h-[260px]">
        {lines.slice(0, visibleCount).map((line, i) => (
          <div key={i} className="leading-relaxed">
            {line.type === 'command' ? (
              <div className="text-purple-400 font-semibold">
                <span className="text-emerald-400 mr-2">$</span>
                {line.text}
              </div>
            ) : (
              <div className="text-zinc-300 pl-4">{line.text}</div>
            )}
          </div>
        ))}
        {visibleCount < lines.length && (
          <span className="inline-block w-2 h-4 bg-purple-400 animate-pulse ml-4" />
        )}
      </div>
    </div>
  );
}