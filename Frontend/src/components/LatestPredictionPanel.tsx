import { AlertTriangle, Clock3, TrendingUp } from "lucide-react";
import type { PageKey, PredictionSnapshot } from "../types";
import { Panel, RiskBadge } from "./ui";

export function LatestPredictionPanel({
  prediction,
  onNavigate,
}: {
  prediction: PredictionSnapshot | null;
  onNavigate: (page: PageKey) => void;
}) {
  const formattedTime = prediction
    ? new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(prediction.createdAt))
    : null;

  return (
    <Panel className="p-5 sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-[10px] font-bold uppercase tracking-[0.18em] text-[#e2515a]">Prediction result</p>
          <h2 className="mt-1.5 text-lg font-bold text-[#12223b]">Latest prediction</h2>
          <p className="mt-1 text-xs text-[#8290a1]">
            {formattedTime ? `Calculated ${formattedTime}` : "Your most recent demand or shortage result appears here."}
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <button onClick={() => onNavigate("demand")} className="inline-flex items-center gap-2 rounded-lg border border-[#dfe6ef] bg-white px-3 py-2 text-xs font-semibold text-[#52657e] hover:border-[#e2515a] hover:text-[#c83b43]">
            <TrendingUp size={14} /> Demand
          </button>
          <button onClick={() => onNavigate("shortage")} className="inline-flex items-center gap-2 rounded-lg border border-[#dfe6ef] bg-white px-3 py-2 text-xs font-semibold text-[#52657e] hover:border-[#e2515a] hover:text-[#c83b43]">
            <AlertTriangle size={14} /> Shortage risk
          </button>
        </div>
      </div>

      {prediction ? prediction.kind === "demand" ? (
        <div className="mt-5 grid gap-4 border-t border-[#edf1f5] pt-4 sm:grid-cols-3">
          <div><p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#95a1b0]">Type / group</p><p className="mt-1 text-sm font-bold text-[#344862]">Demand · {prediction.result.group}</p></div>
          <div><p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#95a1b0]">Forecast period</p><p className="mt-1 text-sm font-semibold text-[#344862]">{prediction.result.period}</p></div>
          <div><p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#95a1b0]">Predicted demand</p><p className="mt-1 text-lg font-bold text-[#12223b]">{prediction.result.demand} <span className="text-xs font-medium text-[#8290a1]">units</span></p></div>
        </div>
      ) : (
        <div className="mt-5 grid gap-4 border-t border-[#edf1f5] pt-4 sm:grid-cols-4">
          <div><p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#95a1b0]">Type / group</p><p className="mt-1 text-sm font-bold text-[#344862]">Shortage · {prediction.result.group}</p></div>
          <div><p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#95a1b0]">Risk</p><div className="mt-1"><RiskBadge risk={prediction.result.risk} compact /></div></div>
          <div><p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#95a1b0]">Predicted demand</p><p className="mt-1 text-sm font-semibold text-[#344862]">{prediction.result.demand} units</p></div>
          <div><p className="text-[10px] font-bold uppercase tracking-[0.12em] text-[#95a1b0]">Expected gap</p><p className="mt-1 text-sm font-semibold text-[#344862]">{prediction.result.gap} units</p></div>
        </div>
      ) : <div className="mt-4 flex items-center gap-2 border-t border-[#edf1f5] pt-4 text-xs text-[#8290a1]">
        <Clock3 size={14} /> No prediction has been run in this session.
      </div>}
    </Panel>
  );
}