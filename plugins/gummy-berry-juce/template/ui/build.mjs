#!/usr/bin/env node
// ui/build.mjs: bundles js/main.js (including the @juce-framework/webview
// package) into dist/main.js and css/main.css into dist/main.css. CMake runs
// this at configure time and again at build time when UI sources change.
// `npm run watch` keeps dist/ live for disk-served dev iteration (GB_UI_DIR).

import { build, context } from 'esbuild';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const here = path.dirname(fileURLToPath(import.meta.url));
const distDir = path.join(here, 'dist');
const watch = process.argv.includes('--watch');

fs.mkdirSync(distDir, { recursive: true });

const jsOpts = {
  entryPoints: [path.join(here, 'js/main.js')],
  outfile: path.join(distDir, 'main.js'),
  bundle: true,
  platform: 'browser',
  format: 'iife',
  target: ['es2020'],
  sourcemap: true,
  logLevel: 'info',
};

const cssOpts = {
  entryPoints: [path.join(here, 'css/main.css')],
  outfile: path.join(distDir, 'main.css'),
  bundle: true,
  target: ['es2020'],
  sourcemap: true,
  logLevel: 'info',
};

if (watch) {
  const jsCtx = await context(jsOpts);
  const cssCtx = await context(cssOpts);
  await jsCtx.watch();
  await cssCtx.watch();
  console.log('GummyPlugin UI: watching for changes (Ctrl+C to stop)');
} else {
  await build(jsOpts);
  await build(cssOpts);
  console.log('GummyPlugin UI: build complete ->', distDir);
}
