// `plotly.js-dist-min` ships no types of its own.  Re-export the surface
// from `@types/plotly.js` so calls like Plotly.react(...) typecheck.

declare module "plotly.js-dist-min" {
  import * as Plotly from "plotly.js";
  export = Plotly;
}
