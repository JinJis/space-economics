// Saved-scenarios sidebar: list, load, delete; save uses the parent's onSave.

import { useState } from "react";
import { api } from "../api";
import type { SavedScenario, SimulateConfig } from "../types";

type Props = {
  scenarios: SavedScenario[];
  currentConfig: SimulateConfig;
  onLoad: (config: Partial<SimulateConfig>) => void;
  onListChange: (next: SavedScenario[]) => void;
};

export function ScenarioLibrary({
  scenarios, onLoad, onListChange, currentConfig,
}: Props) {
  const [name, setName] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function save() {
    setError(null);
    if (!name.trim()) {
      setError("Name required.");
      return;
    }
    try {
      await api.saveScenario({ name: name.trim(), config: currentConfig });
      onListChange(await api.listScenarios());
      setName("");
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  async function remove(id: number) {
    await api.deleteScenario(id);
    onListChange(await api.listScenarios());
  }

  return (
    <div className="card p-4">
      <h3 className="font-semibold text-sm text-slate-700 mb-3">Scenario library</h3>
      <div className="flex gap-2 mb-3">
        <input
          className="form-num flex-1"
          value={name}
          placeholder="save current as…"
          onChange={(e) => setName(e.target.value)}
        />
        <button
          className="px-2 py-1 rounded-md bg-accent text-white text-xs"
          onClick={save}
        >
          Save
        </button>
      </div>
      {error && <div className="text-xs text-rose-500 mb-2">{error}</div>}

      <div className="space-y-1 max-h-60 overflow-auto pr-1">
        {scenarios.map((s) => (
          <div key={s.id} className="flex items-center gap-2 text-xs">
            <button
              className="flex-1 text-left px-2 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-800"
              onClick={() => onLoad(s.config)}
            >
              {s.name}
            </button>
            <button className="text-rose-500" onClick={() => remove(s.id)}>×</button>
          </div>
        ))}
        {scenarios.length === 0 && (
          <div className="text-xs text-slate-400">no saved scenarios yet</div>
        )}
      </div>
    </div>
  );
}
