import type { Catalog } from "../types";

type Props = {
  catalog: Catalog | null;
  enabled: string[];
  scale: number;
  onChange: (next: string[]) => void;
  onScaleChange: (next: number) => void;
};

export function SynergyToggles({
  catalog, enabled, scale, onChange, onScaleChange,
}: Props) {
  if (!catalog?.synergies) return null;

  const toggle = (cls: string) => {
    const next = enabled.includes(cls)
      ? enabled.filter((s) => s !== cls)
      : [...enabled, cls];
    onChange(next);
  };

  return (
    <div className="card p-4">
      <h3 className="font-semibold text-sm text-slate-700 mb-3">
        Industry synergies
      </h3>
      <div className="space-y-2">
        {catalog.synergies.map((s) => {
          const on = enabled.includes(s.class_name);
          return (
            <button
              key={s.class_name}
              onClick={() => toggle(s.class_name)}
              className={"w-full text-left px-3 py-2 rounded-md text-sm "
                         + "transition-colors " + (on ? "pillon" : "pilloff")}
            >
              <span className="font-medium">{s.name}</span>
              <span className="ml-2 text-xs opacity-80">{s.class_name}</span>
            </button>
          );
        })}
      </div>
      <div className="mt-3">
        <label className="block text-xs font-medium text-slate-600">
          Synergy scale: <span className="num">{scale.toFixed(2)}</span>
          <input
            type="range" min={0} max={2} step={0.05}
            className="w-full"
            value={scale}
            onChange={(e) => onScaleChange(parseFloat(e.target.value))}
          />
        </label>
      </div>
    </div>
  );
}
