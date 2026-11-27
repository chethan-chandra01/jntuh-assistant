import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev server: http://localhost:5173  (the FastAPI backend runs on http://localhost:8000)
export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
