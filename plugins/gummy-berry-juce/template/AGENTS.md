# Agent instructions — GummyPlugin

Built with the **gummy-berry-juce** framework. These instructions apply to every AI agent working here, whichever harness runs it.

## Non-negotiables

1. **Real-time safety**: no allocation, locks, I/O or logging anywhere in the audio-thread call graph (`processBlock` and everything it reaches). Rules and approved patterns: the framework's `standards/realtime.md`. `scripts/rt-check.py` and code review enforce them.
2. **Contracts are law**: `docs/contracts/` (parameters, architecture, plan) is the source of truth; `docs/blueprints/` holds the design drawing they were written from. Parameter IDs, ranges, defaults and smoothing come from `parameters.md`; never invent or change them ad hoc. Changing a contract is an explicit, user-approved re-planning step.
3. **The gate decides done**: `scripts/gate.sh` (Release build with warnings as errors → clang-tidy → tests → pluginval strictness 10) must pass before any task is complete. Never weaken it to get a pass.
4. **Tests**: test-first for logic (parameters, state, MIDI). DSP may be prototyped freely but ships with spec and characterization tests (44.1/48/96 kHz × block sizes 1/16/333/4096; no NaN, inf or denormals).
5. **One writer at a time**: never parallel edits to this codebase.

## Project facts

- JUCE 9 (pinned 9.0.6) + CMake, no Projucer. C++20, macOS 12+. Formats: VST3, AU, Standalone; CLAP with `-DGB_ENABLE_CLAP=ON`.
- Build: `cmake -B build -G Ninja && cmake --build build`. Add `-DGB_JUCE_PATH="$HOME/JUCE"` to use a local JUCE checkout on the pinned version instead of fetching. The Standalone target is the fast loop.
- The UI is a WebView (`ui/`): HTML/CSS/JS bundled by esbuild into `ui/dist/`, talking to C++ through the `@juce-framework/webview` npm package (pinned to match JUCE; bump them together). Parameters bridge through relay + attachment pairs in `src/PluginEditor.cpp`. Dev hot reload: `GB_UI_DIR=$PWD/ui` plus `npm run watch` in `ui/`.
- Node.js/npm are build dependencies; CMake runs the UI bundle at configure time and again whenever UI sources change.
- Formatting is applied automatically; never hand-format. `build*/` and `ui/dist/` are generated; never edit them.

## Workflow

- New major feature → full lane (contracts first). Small fix → light lane: root-cause bugs before fixing them, and the gate still applies.
- If you can't find a bug's root cause in two attempts, stop and investigate systematically instead of looping on speculative fixes.
- Every fixed bug gets a regression test written before the fix.
