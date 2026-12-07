import { defineConfig } from "vite";

// Relative base so the production build works both at the GitHub Pages project
// URL (https://lolismek.github.io/alexjerpelea.com/) and at a custom domain or
// site root, with no reconfiguration.
export default defineConfig({
  base: "./",
  build: {
    rollupOptions: {
      // one entry per top-level page; the research write-ups are static files in public/
      input: ["index.html", "research.html", "projects.html", "awards.html", "writing.html"],
    },
  },
});
