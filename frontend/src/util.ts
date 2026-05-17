// Path-based deep get/set for the {section: {key: value}} override tree.

export type DeepObj = Record<string, unknown>;

export function setDeep(obj: DeepObj, path: string[], value: unknown): DeepObj {
  const out: DeepObj = { ...obj };
  let cur: DeepObj = out;
  for (let i = 0; i < path.length - 1; i++) {
    const key = path[i];
    cur[key] = { ...((cur[key] as DeepObj | undefined) ?? {}) };
    cur = cur[key] as DeepObj;
  }
  cur[path[path.length - 1]] = value;
  return out;
}

export function getDeep(obj: unknown, path: string[]): unknown {
  return path.reduce<unknown>(
    (acc, k) => (acc == null ? acc : (acc as DeepObj)[k]),
    obj,
  );
}

export function fmt$M(v: number | null | undefined): string {
  if (v == null || !Number.isFinite(v)) return "n/a";
  return "$" + v.toFixed(0) + "M";
}

export function fmtPct(v: number | null | undefined, digits = 0): string {
  if (v == null || !Number.isFinite(v)) return "n/a";
  return (v * 100).toFixed(digits) + "%";
}
