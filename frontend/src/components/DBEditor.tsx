// Tree-style editor for engineering DB parameter overrides.
// Walks the catalog.db tree.  Numeric leaves become editable; user values
// land in the `overrides` object passed back to the parent.

import { useState } from "react";
import type { Catalog, DBOverrides } from "../types";
import { getDeep, setDeep } from "../util";

const SECTIONS = [
  "orbits", "launchers", "llm_models", "it_components",
  "cooling_loop", "radiator", "power_chain", "shielding",
  "structure", "adcs", "avionics", "comm", "propulsion",
  "anomalies", "economics", "synergies",
] as const;

type LeafProps = {
  path: string[];
  value: number;
  override: number | null | undefined;
  onChange: (path: string[], val: number | null) => void;
};

function NumericLeaf({ path, value, override, onChange }: LeafProps) {
  const display = override ?? value;
  return (
    <div className="flex items-center gap-2 py-0.5">
      <span className="flex-1 text-xs text-slate-600">{path[path.length - 1]}</span>
      <span className="num text-xs text-slate-400 w-24 text-right">
        base {value.toFixed(value < 1 ? 6 : 2)}
      </span>
      <input
        type="number"
        className="form-num num w-32"
        step="any"
        value={display}
        onChange={(e) => {
          const v = parseFloat(e.target.value);
          onChange(path, Number.isFinite(v) ? v : null);
        }}
      />
      {override != null && (
        <button
          className="text-xs text-rose-500"
          title="reset"
          onClick={() => onChange(path, null)}
        >
          ↺
        </button>
      )}
    </div>
  );
}

type NodeProps = {
  tree: unknown;
  overrides: DBOverrides;
  path: string[];
  onChange: (path: string[], val: number | null) => void;
};

function TreeNode({ tree, overrides, path, onChange }: NodeProps) {
  if (tree == null) return null;
  if (typeof tree === "number") {
    const ov = getDeep(overrides, path) as number | null | undefined;
    return (
      <NumericLeaf path={path} value={tree} override={ov} onChange={onChange} />
    );
  }
  if (typeof tree !== "object" || Array.isArray(tree)) return null;

  const obj = tree as Record<string, unknown>;
  return (
    <div className="ml-2 border-l border-slate-200 pl-2">
      {Object.keys(obj).map((k) => {
        const child = obj[k];
        if (typeof child === "number") {
          const subPath = [...path, k];
          const ov = getDeep(overrides, subPath) as number | null | undefined;
          return (
            <NumericLeaf
              key={k} path={subPath} value={child}
              override={ov} onChange={onChange}
            />
          );
        }
        if (typeof child !== "object" || Array.isArray(child)) return null;
        return (
          <details key={k} className="ml-1">
            <summary className="text-xs font-medium text-slate-700 py-0.5">
              {k}
            </summary>
            <TreeNode
              tree={child} overrides={overrides}
              path={[...path, k]} onChange={onChange}
            />
          </details>
        );
      })}
    </div>
  );
}

function countLeaves(obj: unknown): number {
  if (obj == null) return 0;
  if (typeof obj === "number") return 1;
  if (typeof obj !== "object" || Array.isArray(obj)) return 0;
  return Object.values(obj as Record<string, unknown>)
    .reduce<number>((a, v) => a + countLeaves(v), 0);
}

function prune(obj: unknown): unknown {
  if (obj == null || typeof obj !== "object") return obj;
  const out: Record<string, unknown> = {};
  for (const [k, raw] of Object.entries(obj as Record<string, unknown>)) {
    const v = prune(raw);
    if (v == null) continue;
    if (typeof v === "object" && Object.keys(v as object).length === 0) continue;
    out[k] = v;
  }
  return out;
}

type Props = {
  catalog: Catalog | null;
  overrides: DBOverrides;
  onChange: (next: DBOverrides) => void;
};

export function DBEditor({ catalog, overrides, onChange }: Props) {
  const [section, setSection] = useState<string>("orbits");
  if (!catalog?.db) return null;

  const setLeaf = (path: string[], val: number | null) => {
    const next = setDeep(overrides, path, val);
    onChange(prune(next) as DBOverrides);
  };

  const db = catalog.db as Record<string, unknown>;

  return (
    <div className="card p-4">
      <h3 className="font-semibold text-sm text-slate-700 mb-3">
        Engineering DB overrides
      </h3>
      <div className="flex flex-wrap gap-1 mb-3">
        {SECTIONS.map((s) => (
          <button
            key={s}
            className={"text-xs px-2 py-1 rounded "
                       + (section === s ? "pillon" : "pilloff")}
            onClick={() => setSection(s)}
          >
            {s}
          </button>
        ))}
      </div>
      <div className="text-xs text-slate-500 mb-2">
        Overridden values{" "}
        <span className="num font-semibold">
          {countLeaves((overrides as Record<string, unknown>)[section] ?? {})}
        </span>{" "}
        / total{" "}
        <span className="num">
          {countLeaves(db[section] ?? {})}
        </span>
      </div>
      <div className="max-h-72 overflow-auto pr-2 text-sm">
        <TreeNode
          tree={db[section]}
          overrides={overrides}
          path={[section]}
          onChange={setLeaf}
        />
      </div>
    </div>
  );
}
