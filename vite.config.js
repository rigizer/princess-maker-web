import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { characters } from "./scripts/characters.mjs";
export default defineConfig({ plugins: [react(), characters()], base: "./" });
