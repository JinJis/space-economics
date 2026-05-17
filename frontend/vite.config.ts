import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

// Dev: Vite serves the SPA on :5173 and proxies /api/* to FastAPI.
// Prod: `npm run build` outputs to dist/ which FastAPI serves at /.
//
// VITE_API_PROXY_TARGET overrides the proxy upstream so the local-profile
// container can target `http://backend-local:8000` over the docker network.
const apiTarget = process.env.VITE_API_PROXY_TARGET ?? "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    // Bind to 0.0.0.0 so the dev server is reachable from outside the
    // container / VM (not just localhost on the host).
    host: "0.0.0.0",
    port: 5173,
    // Accept any Host header — needed when hitting the VM by its external
    // IP or hostname rather than localhost.
    allowedHosts: true,
    proxy: {
      "/api": {
        target: apiTarget,
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: "dist",
    sourcemap: true,
  },
});
