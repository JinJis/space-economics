import type { Catalog, SimulateConfig } from "../types";

type Props = {
  catalog: Catalog | null;
  config: SimulateConfig;
  onChange: (c: SimulateConfig) => void;
  onSimulate: () => void;
  busy: boolean;
};

// Keys whose values are typed as `number` on SimulateConfig.
type NumKey =
  | "target_tps" | "target_tbps" | "mission_yrs" | "redundancy"
  | "mc_trials" | "seed" | "start_year" | "n_satellites" | "synergy_scale";

// Keys whose values are typed as `boolean`.
type BoolKey = "apply_tech_curves" | "apply_deflation" | "include_refuel_port";

export function ScenarioForm({ catalog, config, onChange, onSimulate, busy }: Props) {
  if (!catalog) {
    return <div className="card p-4 text-slate-500">Loading catalog…</div>;
  }

  const setNum    = (key: NumKey,          val: number) => onChange({ ...config, [key]: val });
  const setStr    = (key: keyof SimulateConfig, val: string) =>
                    onChange({ ...config, [key]: val } as SimulateConfig);
  const setBool   = (key: BoolKey,         val: boolean) => onChange({ ...config, [key]: val });

  const numField = (key: NumKey, label: string,
                    step: number = 1, min?: number, max?: number) => (
    <label className="block text-xs font-medium text-slate-600">
      {label}
      <input
        type="number"
        className="form-num num"
        value={config[key]}
        step={step}
        min={min}
        max={max}
        onChange={(e) => setNum(key, parseFloat(e.target.value))}
      />
    </label>
  );

  const selectField = (key: keyof SimulateConfig, label: string, opts: string[]) => (
    <label className="block text-xs font-medium text-slate-600">
      {label}
      <select
        className="form-num"
        value={config[key] as string}
        onChange={(e) => setStr(key, e.target.value)}
      >
        {opts.map((o) => <option key={o} value={o}>{o}</option>)}
      </select>
    </label>
  );

  const checkField = (key: BoolKey, label: string) => (
    <label className="flex items-center gap-2 text-xs font-medium text-slate-600">
      <input
        type="checkbox"
        checked={!!config[key]}
        onChange={(e) => setBool(key, e.target.checked)}
      />
      {label}
    </label>
  );

  return (
    <div className="card p-4">
      <h3 className="font-semibold text-sm text-slate-700 mb-3">Scenario inputs</h3>
      <div className="grid grid-cols-2 gap-3">
        {selectField("model_n",      "LLM model",     catalog.models)}
        {selectField("orbit_n",      "Orbit",         catalog.orbits)}
        {selectField("launcher_n",   "Launcher",      catalog.launchers)}
        {selectField("cooling_mode", "Cooling mode",  catalog.cooling_modes)}
        {numField("target_tps",   "Target TPS",     1000, 1)}
        {numField("target_tbps",  "Target Tb/s",    1)}
        {numField("mission_yrs",  "Mission yrs",    1, 1, 30)}
        {numField("mc_trials",    "MC trials",      50, 50, 5000)}
        {numField("start_year",   "Start year",     1, 2024, 2040)}
        {numField("redundancy",   "Redundancy frac", 0.05, 0, 1)}
        {numField("seed",         "RNG seed",       1)}
        {numField("n_satellites", "Satellites",     1, 1, 10000)}
      </div>

      <div className="grid grid-cols-2 gap-3 mt-3">
        {checkField("apply_tech_curves",   "Apply tech curves")}
        {checkField("apply_deflation",     "Apply price deflation")}
        {checkField("include_refuel_port", "Include refuel port")}
      </div>

      <button
        className="mt-4 w-full py-2 rounded-md bg-accent text-white font-semibold disabled:opacity-50"
        onClick={onSimulate}
        disabled={busy}
      >
        {busy ? "Simulating…" : "Run simulation"}
      </button>
    </div>
  );
}
