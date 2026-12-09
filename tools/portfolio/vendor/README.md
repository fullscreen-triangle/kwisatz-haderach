# Vendored runtimes for the story pages

| File | From | Licence |
|---|---|---|
| spectacular.js | spectacular (fullscreen-triangle), branch rebuild @ fe7ff38, `npx vite build -c vite.notebook.config.ts` in packages/viz: the single-file runtime, worker and WASM inlined | the project's own |
| temml.min.js, temml.css (= dist/Temml-Local.css), Temml.woff2 | temml 0.14.0 from npm | MIT, LICENSE-temml |

To refresh spectacular.js, build it with `--outDir` pointed elsewhere and copy it here; the build
writes into the spectacular repository otherwise.
