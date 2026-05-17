// Tiny fetch wrapper.  Same-origin in production (FastAPI serves dist/);
// in dev, Vite proxies /api/* to FastAPI on :8000 (see vite.config.ts).

import type {
  Catalog,
  CustomFactor,
  CustomKind,
  CustomSpec,
  DBOverrides,
  DBOverridesEnvelope,
  FormulaValidation,
  SavedScenario,
  SimulateConfig,
  SimulateResult,
} from "./types";

async function call<T>(path: string, opts: RequestInit = {}): Promise<T> {
  const headers = { "Content-Type": "application/json", ...(opts.headers ?? {}) };
  const res = await fetch(path, { ...opts, headers });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`${res.status} ${res.statusText}: ${text}`);
  }
  return res.json() as Promise<T>;
}

const post = <T,>(path: string, body: unknown) =>
  call<T>(path, { method: "POST", body: JSON.stringify(body) });

const put = <T,>(path: string, body: unknown) =>
  call<T>(path, { method: "PUT", body: JSON.stringify(body) });

const del = <T,>(path: string) =>
  call<T>(path, { method: "DELETE" });

export const api = {
  catalog:        () => call<Catalog>("/api/catalog"),
  simulate:       (cfg: SimulateConfig) =>
                       post<SimulateResult>("/api/simulate", cfg),

  listScenarios:  () => call<SavedScenario[]>("/api/scenarios"),
  saveScenario:   (s: { name: string; config: SimulateConfig }) =>
                       post<SavedScenario>("/api/scenarios", s),
  deleteScenario: (id: number) =>
                       del<{ deleted: number }>(`/api/scenarios/${id}`),

  listCustom:     () => call<CustomFactor[]>("/api/custom_factors"),
  createCustom:   (s: { name: string; kind: CustomKind; spec: CustomSpec }) =>
                       post<CustomFactor>("/api/custom_factors", s),
  deleteCustom:   (id: number) =>
                       del<{ deleted: number }>(`/api/custom_factors/${id}`),
  validateFormula:(formula: string, context_keys: string[]) =>
                       post<FormulaValidation>(
                         "/api/custom_factors/validate",
                         { formula, context_keys },
                       ),

  getOverrides:   () => call<DBOverridesEnvelope>("/api/db_overrides"),
  putOverrides:   (overrides: DBOverrides) =>
                       put<DBOverridesEnvelope>(
                         "/api/db_overrides",
                         { overrides },
                       ),
};
