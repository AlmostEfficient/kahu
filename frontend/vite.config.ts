import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// Vite dev server proxies /parcels and /health to the FastAPI backend.
// Default: backend runs on localhost:8000 via `uvicorn app.main:app`.
// Override with VITE_API_TARGET env var.
const apiTarget = process.env.VITE_API_TARGET ?? "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/parcels": { target: apiTarget, changeOrigin: true },
      "/health": { target: apiTarget, changeOrigin: true },
    },
  },
  build: {
    sourcemap: true,
  },
});
