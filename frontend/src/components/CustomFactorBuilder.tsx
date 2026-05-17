// Build / list / delete user-defined factor / risk / synergy specs.
// Each spec is a JSON dict of formula strings; the backend evaluates them
// at simulate time via asteval.

import { useState } from "react";
import { api } from "../api";
import type {
  CustomFactor, CustomKind, CustomSpec, FormulaValidation,
} from "../types";

type FieldDef = readonly [label: string, key: string, placeholder: string];

const FIELDS: Record<CustomKind, readonly FieldDef[]> = {
  factor: [
    ["Mass (kg)",     "mass_kg_formula",  "0.05 * compute_mass_kg"],
    ["Cost (USD)",    "cost_usd_formula", "1200 * 0.05 * compute_mass_kg"],
    ["Power (W)",     "power_w_formula",  "0"],
  ],
  risk: [
    ["Events / yr",          "events_per_yr_formula",            "0.10"],
    ["Downtime hr / event",  "downtime_hours_per_event_formula", "24"],
    ["Asset-loss / event",   "asset_loss_per_event_formula",     "0.0"],
    ["Extra cost / event",   "extra_cost_per_event_formula",     "0"],
    ["Revenue mult / event", "revenue_mult_per_event_formula",   "1.0"],
  ],
  synergy: [
    ["Capex delta (USD)",  "capex_delta_formula",   "5_000_000"],
    ["Opex / yr (USD)",    "opex_delta_yr_formula", "200_000"],
    ["Mass delta (kg)",    "mass_kg_formula",       "20"],
    ["Power delta (W)",    "power_w_formula",       "500"],
    ["Revenue / yr (USD)", "revenue_yr_formula",
                           "8_000_000 * (1 + 0.1 * (year - start_year))"],
  ],
};

type Props = {
  contextVars: Record<string, string>;
  factors: CustomFactor[];
  onListChange: (next: CustomFactor[]) => void;
};

export function CustomFactorBuilder({ contextVars, factors, onListChange }: Props) {
  const [name, setName] = useState("MyExtraFactor");
  const [kind, setKind] = useState<CustomKind>("factor");
  const [formulas, setFormulas] = useState<Record<string, string>>({});
  const [validations, setValidations] =
    useState<Record<string, FormulaValidation | null>>({});
  const [error, setError] = useState<string | null>(null);

  const ctxKeys = Object.keys(contextVars);

  async function validate(formula: string, key: string) {
    if (!formula) {
      setValidations((v) => ({ ...v, [key]: null }));
      return;
    }
    try {
      const r = await api.validateFormula(formula, ctxKeys);
      setValidations((v) => ({ ...v, [key]: r }));
    } catch (e) {
      const msg = e instanceof Error ? e.message : String(e);
      setValidations((v) => ({ ...v, [key]: { ok: false, error: msg } }));
    }
  }

  async function save() {
    setError(null);
    const spec: CustomSpec = Object.fromEntries(
      Object.entries(formulas).filter(([, v]) => v && v.trim()),
    );
    if (!name || Object.keys(spec).length === 0) {
      setError("Need a name and at least one formula.");
      return;
    }
    try {
      await api.createCustom({ name, kind, spec });
      onListChange(await api.listCustom());
      setFormulas({});
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  async function remove(id: number) {
    await api.deleteCustom(id);
    onListChange(await api.listCustom());
  }

  return (
    <div className="card p-4">
      <h3 className="font-semibold text-sm text-slate-700 mb-3">
        Custom factor / risk / synergy
      </h3>

      <div className="flex flex-wrap gap-2 mb-3 items-center">
        <input
          className="form-num flex-1"
          style={{ minWidth: "12em" }}
          value={name}
          placeholder="name (must be unique)"
          onChange={(e) => setName(e.target.value)}
        />
        <select
          className="form-num"
          value={kind}
          onChange={(e) => {
            setKind(e.target.value as CustomKind);
            setFormulas({});
          }}
        >
          <option value="factor">factor (engineering subsystem)</option>
          <option value="risk">risk (Monte Carlo event)</option>
          <option value="synergy">synergy (industry partner)</option>
        </select>
      </div>

      <div className="space-y-2">
        {FIELDS[kind].map(([label, key, placeholder]) => {
          const v = validations[key];
          return (
            <div key={key}>
              <label className="block text-xs text-slate-600 mb-0.5">{label}</label>
              <textarea
                rows={1}
                className="form-num formula"
                placeholder={placeholder}
                value={formulas[key] ?? ""}
                onChange={(e) =>
                  setFormulas((f) => ({ ...f, [key]: e.target.value }))
                }
                onBlur={(e) => validate(e.target.value, key)}
              />
              {v && !v.ok && (
                <div className="text-xs text-rose-500">{v.error}</div>
              )}
              {v?.ok && (
                <div className="text-xs text-emerald-600">
                  value at ones = {v.value_at_ones.toFixed(3)}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {error && <div className="text-xs text-rose-500 mt-2">{error}</div>}

      <div className="mt-3 flex gap-2">
        <button
          className="px-3 py-1.5 rounded-md bg-accent text-white text-sm font-semibold"
          onClick={save}
        >
          Save
        </button>
      </div>

      <details className="mt-3 text-xs text-slate-500">
        <summary>Available variables in formulas</summary>
        <div className="mt-1 grid grid-cols-2 gap-x-3 gap-y-0.5">
          {ctxKeys.map((k) => (
            <div key={k}>
              <span className="formula text-slate-700">{k}</span>
              <span className="ml-1">{contextVars[k]}</span>
            </div>
          ))}
        </div>
      </details>

      <hr className="my-3 border-slate-200" />

      <h4 className="text-xs font-semibold text-slate-600 mb-2">
        Saved ({factors.length})
      </h4>
      <div className="space-y-1">
        {factors.map((f) => (
          <div key={f.id} className="flex items-center gap-2 text-xs">
            <span
              className={"px-2 py-0.5 rounded " + (
                f.kind === "factor" ? "bg-sky-100 text-sky-700"
                : f.kind === "risk" ? "bg-rose-100 text-rose-700"
                                    : "bg-emerald-100 text-emerald-700")}
            >
              {f.kind}
            </span>
            <span className="font-medium text-slate-700 flex-1">{f.name}</span>
            <button className="text-rose-500" onClick={() => remove(f.id)}>
              delete
            </button>
          </div>
        ))}
        {factors.length === 0 && (
          <div className="text-xs text-slate-400">none yet</div>
        )}
      </div>
    </div>
  );
}
