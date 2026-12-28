import react from "@vitejs/plugin-react";
import { defineConfig } from "vitest/config";

// In development the browser only ever talks to port 5173. Vite passes API calls on to the right service,
// exactly as CloudFront or an Ingress will do later. So there is no CORS trouble and no address in the code.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": { target: "http://127.0.0.1:8000", ws: true },
      "/copilot": "http://127.0.0.1:8100", // arrives in Module 5
      "/agent": "http://127.0.0.1:8200", // arrives in Module 6
    },
  },
  test: { environment: "jsdom", include: ["src/**/*.test.{ts,tsx}"] },
});
