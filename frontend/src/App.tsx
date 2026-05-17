// Top-level app.  Owns global state: catalog, current config, results,
// custom factors, saved scenarios, DB overrides.

import { useEffect, useState } from "react";
import { api } from "./api";
import { ScenarioForm }        from "./components/ScenarioForm";
import { SynergyToggles }      from "./components/SynergyToggles";
import { DBEditor }            from "./components/DBEditor";
import { CustomFactorBuilder } from "./components/CustomFactorBuilder";
import { ResultsPane }         from "./components/ResultsPane";
import { ScenarioLibrary }     from "./components/ScenarioLibrary";
import type {
  Catalog,
  CustomFactor,
  DBOverrides,
  SavedScenario,
  SimulateConfig,
  SimulateResult,
} from "./types";

const DEFAULT_CONFIG: SimulateConfig = {
  scenario_name:       "Web scenario",
  target_tps:          100_000,
  target_tbps:         20,
  model_n:             "Llama-3-70B_FP8",
  orbit_n:             "LEO_500km",
  launcher_n:          "falcon9",
  cooling_mode:        "active",
  mission_yrs:         5,
  redundancy:          0.20,
  mc_trials:           300,
  seed:                42,
  start_year:          2026,
  apply_tech_curves:   true,
  apply_deflation:     true,
  n_satellites:        1,
  enabled_synergies:   [],
  synergy_scale:       1.0,
  include_refuel_port: false,
  db_overrides:        {},
  custom_factor_ids:   [],
};

type Tab = "inputs" | "synergies" | "db" | "custom" | "library";

export function App() {
  const [catalog,       setCatalog]       = useState<Catalog | null>(null);
  const [config,        setConfig]        = useState<SimulateConfig>(DEFAULT_CONFIG);
  const [result,        setResult]        = useState<SimulateResult | null>(null);
  const [busy,          setBusy]          = useState(false);
  const [err,           setErr]           = useState<string | null>(null);
  const [tab,           setTab]           = useState<Tab>("inputs");
  const [overrides,     setOverrides]     = useState<DBOverrides>({});
  const [customFactors, setCustomFactors] = useState<CustomFactor[]>([]);
  const [scenarios,     setScenarios]     = useState<SavedScenario[]>([]);

  // Initial data load
  useEffect(() => {
    (async () => {
      try {
        const [c, ov, custom, scen] = await Promise.all([
          api.catalog(),
          api.getOverrides(),
          api.listCustom(),
          api.listScenarios(),
        ]);
        setCatalog(c);
        setOverrides(ov.overrides ?? {});
        setCustomFactors(custom);
        setScenarios(scen);
      } catch (e) {
        setErr(e instanceof Error ? e.message : String(e));
      }
    })();
  }, []);

  // Persist DB overrides whenever they change (debounced).
  useEffect(() => {
    if (!catalog) return;
    const t = window.setTimeout(() => {
      api.putOverrides(overrides).catch((e: unknown) => console.error(e));
    }, 600);
    return () => window.clearTimeout(t);
  }, [overrides, catalog]);

  async function runSim() {
    setBusy(true);
    setErr(null);
    try {
      const payload: SimulateConfig = {
        ...config,
        db_overrides: overrides,
        // Apply ALL saved custom factors by default; users can refine later.
        custom_factor_ids: customFactors.map(f => f.id),
      };
      setResult(await api.simulate(payload));
    } catch (e) {
      setErr(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(false);
    }
  }

  const tabBtn = (key: Tab, label: string) => (
    <button
      className={"px-3 py-1.5 text-sm rounded-md "
                 + (tab === key ? "pillon" : "pilloff")}
      onClick={() => setTab(key)}
    >
      {label}
    </button>
  );

  return (
    <div className="min-h-screen">
      <header className="bg-ink text-mist px-6 py-4 shadow">
        <div className="flex items-center gap-3">
          <h1 className="text-xl font-semibold">Space DC Simulator</h1>
          <span className="text-xs opacity-60">
            engineering × economics × synergies
          </span>
          <span className="ml-auto text-xs opacity-60">
            {catalog
              ? `${catalog.models.length} models · ${catalog.orbits.length} orbits · ${catalog.synergies.length} synergies`
              : "loading…"}
          </span>
        </div>
      </header>

      <main className="max-w-[1500px] mx-auto p-4 grid grid-cols-12 gap-4">
        <aside className="col-span-12 lg:col-span-3 space-y-4">
          <div className="flex flex-wrap gap-1">
            {tabBtn("inputs",    "Inputs")}
            {tabBtn("synergies", "Synergies")}
            {tabBtn("db",        "DB overrides")}
            {tabBtn("custom",    "Custom factors")}
            {tabBtn("library",   "Library")}
          </div>

          {tab === "inputs" && (
            <ScenarioForm
              catalog={catalog}
              config={config}
              onChange={setConfig}
              onSimulate={runSim}
              busy={busy}
            />
          )}

          {tab === "synergies" && (
            <SynergyToggles
              catalog={catalog}
              enabled={config.enabled_synergies}
              scale={config.synergy_scale}
              onChange={(en) => setConfig({ ...config, enabled_synergies: en })}
              onScaleChange={(s) => setConfig({ ...config, synergy_scale: s })}
            />
          )}

          {tab === "db" && (
            <DBEditor
              catalog={catalog}
              overrides={overrides}
              onChange={setOverrides}
            />
          )}

          {tab === "custom" && (
            <CustomFactorBuilder
              contextVars={catalog?.context_vars ?? {}}
              factors={customFactors}
              onListChange={setCustomFactors}
            />
          )}

          {tab === "library" && (
            <ScenarioLibrary
              scenarios={scenarios}
              currentConfig={config}
              onLoad={(c) => setConfig({ ...DEFAULT_CONFIG, ...c })}
              onListChange={setScenarios}
            />
          )}
        </aside>

        <section className="col-span-12 lg:col-span-9">
          {err && (
            <div className="card p-3 bg-rose-50 text-rose-700 text-sm mb-3">
              {err}
            </div>
          )}
          <ResultsPane result={result} busy={busy} />
        </section>
      </main>

      <footer className="text-center text-xs text-slate-400 py-6">
        Modular space-economics engine · 2026 baseline assumptions ·
        run-time custom factors via asteval
      </footer>
    </div>
  );
}
