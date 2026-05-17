// Types mirroring backend/schemas.py and the simulator return shape.
// Treat backend-emitted JSON values that may be NaN/inf as nullable.

import type { Data, Layout } from "plotly.js-dist-min";

// ---- Catalog (GET /api/catalog) ----------------------------------------

export interface SynergyDescriptor {
  class_name: string;
  name: string;
  params: Record<string, unknown>;
}

export interface Catalog {
  models: string[];
  orbits: string[];
  launchers: string[];
  cooling_modes: string[];
  synergies: SynergyDescriptor[];
  db: Record<string, unknown>;
  context_vars: Record<string, string>;
}

// ---- Simulate request (POST /api/simulate) -----------------------------

export type CoolingMode = "active" | "passive";

export interface SimulateConfig {
  scenario_name: string;
  target_tps: number;
  target_tbps: number;
  model_n: string;
  orbit_n: string;
  launcher_n: string;
  cooling_mode: CoolingMode | string;
  mission_yrs: number;
  redundancy: number;
  mc_trials: number;
  seed: number;
  start_year: number;
  apply_tech_curves: boolean;
  apply_deflation: boolean;
  n_satellites: number;
  enabled_synergies: string[];
  synergy_scale: number;
  include_refuel_port: boolean;
  db_overrides: Record<string, unknown>;
  custom_factor_ids: number[];
}

// ---- Simulate response -------------------------------------------------

export type Tone = "good" | "warn" | "bad" | "neutral";

export interface HeadlineCard {
  label: string;
  value: string;
  tone?: Tone;
}

export interface PlotlyFigure {
  data: Data[];
  layout: Partial<Layout>;
}

export interface SynergyBreakdown {
  name: string;
  enabled: boolean;
  rev_$M_total: number;
  [k: string]: unknown;
}

export interface SimulateResult {
  summary: Record<string, number | string | null>;
  headline: HeadlineCard[];
  charts: Record<string, PlotlyFigure>;
  synergy_breakdown: SynergyBreakdown[];
}

// ---- Saved scenarios ---------------------------------------------------

export interface SavedScenario {
  id: number;
  name: string;
  config: SimulateConfig;
  created_at?: number;
  updated_at?: number;
}

// ---- Custom factors ----------------------------------------------------

export type CustomKind = "factor" | "risk" | "synergy";

export type CustomSpec = Record<string, string>;

export interface CustomFactor {
  id: number;
  name: string;
  kind: CustomKind;
  spec: CustomSpec;
  created_at?: number;
}

// ---- Formula validation -----------------------------------------------

export type FormulaValidation =
  | { ok: true; value_at_ones: number }
  | { ok: false; error: string };

// ---- DB overrides ------------------------------------------------------

export type DBOverrides = Record<string, unknown>;

export interface DBOverridesEnvelope {
  overrides: DBOverrides;
}
