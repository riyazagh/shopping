import { defineConfig } from "vite";
import preact from "@preact/preset-vite";
import tailwindcss from "@tailwindcss/vite";
import { resolve } from "path";

// https://vite.dev/config/
export default defineConfig({
  plugins: [preact(), tailwindcss()],
  resolve: {
    alias: {
      "@": resolve(__dirname, "./src"),
    },
  },
  build: {
    lib: {
      entry: resolve(__dirname, "src/main.tsx"),
      name: "SyntraChat",
      fileName: "syntra-chat",
      formats: ["iife"],
    },
    rollupOptions: {
      output: {
        // Bundle everything into single file
        inlineDynamicImports: true,
        // Keep asset names simple
        assetFileNames: "syntra-chat[extname]",
      },
    },
    // Single CSS file
    cssCodeSplit: false,
    // Minify for production
    minify: "terser",
    terserOptions: {
      compress: {
        drop_console: true,
      },
    },
  },
});
