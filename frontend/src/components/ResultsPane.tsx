// Results pane: headline metric tiles + Plotly chart grid.

import { useEffect, useRef } from "react";
import Plotly from "plotly.js-dist-min";
import type { HeadlineCard, PlotlyFigure, SimulateResult } from "../types";

function PlotlyChart({ figure }: { figure: PlotlyFigure }) {
  const ref = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!ref.current || !figure) return;
    Plotly.react(ref.current, figure.data, figure.layout, {
      displaylogo: false,
      responsive: true,
    });
  }, [figure]);

  return <div ref={ref} className="w-full" />;
}

function HeadlineTile({ card }: { card: HeadlineCard }) {
  const tone =
    card.tone === "good" ? "text-emerald-600"
    : card.tone === "warn" ? "text-amber-600"
    : card.tone === "bad"  ? "text-rose-600"
                           : "text-slate-700";
  return (
    <div className="card p-3">
      <div className="text-[11px] uppercase tracking-wide text-slate-500">
        {card.label}
      </div>
      <div className={"text-lg font-semibold num " + tone}>{card.value}</div>
    </div>
  );
}

const CHART_LAYOUT: ReadonlyArray<readonly [string, string]> = [
  ["mass_cascade",     "lg:col-span-2"],
  ["npv_distribution", ""],
  ["cashflow",         "lg:col-span-2"],
  ["unit_economics",   ""],
  ["synergy_mix",      ""],
  ["anomaly_downtime", ""],
  ["power_chain",      ""],
];

type Props = {
  result: SimulateResult | null;
  busy: boolean;
};

export function ResultsPane({ result, busy }: Props) {
  if (!result && !busy) {
    return (
      <div className="card p-8 text-center text-slate-400">
        Run a simulation to see results.
      </div>
    );
  }
  if (busy && !result) {
    return (
      <div className="card p-8 text-center text-slate-400">
        Simulating…
      </div>
    );
  }
  if (!result) return null;

  return (
    <div>
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-2 mb-4">
        {result.headline.map((c, i) => <HeadlineTile key={i} card={c} />)}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-3">
        {CHART_LAYOUT.map(([key, span]) => {
          const fig = result.charts[key];
          if (!fig) return null;
          return (
            <div key={key} className={"card p-2 " + span}>
              <PlotlyChart figure={fig} />
            </div>
          );
        })}
      </div>

      <details className="mt-4">
        <summary className="text-xs text-slate-500">Raw summary JSON</summary>
        <pre className="text-xs bg-slate-900 text-slate-100 rounded p-3 mt-2 overflow-auto max-h-72">
          {JSON.stringify(result.summary, null, 2)}
        </pre>
      </details>
    </div>
  );
}
