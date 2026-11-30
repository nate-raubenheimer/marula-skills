---
description: Full lane — grill the design on a blueprint, write the contracts (parameters, architecture, plan), scaffold from the gummy-berry template, then a staged build with gates
argument-hint: <plugin name> [short description]
---

Build a new JUCE plugin: **$ARGUMENTS**

Follow the full lane, strictly in order:

## 1. Plan (contracts first — no code)
Load the **plugin-planning** skill: grill the design on a blueprint (`docs/blueprints/<plugin>.excalidraw`, via **grill-with-blueprints**), then write the three contracts in `docs/contracts/` (parameters, architecture, plan). Incorporate any existing research the user points at. Get explicit user approval of the contracts before proceeding.

## 2. Scaffold
Copy the `template/` directory from the gummy-berry-juce plugin root into the target project directory, substituting the plugin name, bundle id, plugin code, and — if this isn't a Marula Music project — the company name and manufacturer code (see the header comment in the template's CMakeLists.txt). Verify the bare scaffold configures and builds (`cmake -B build -DGB_JUCE_PATH="$HOME/JUCE" && cmake --build build`; drop `GB_JUCE_PATH` to fetch the pinned JUCE release) before writing any feature code. A local checkout must be on the JUCE version the template pins.

## 3. Staged build — sequential, gated
Stages: **shell → DSP → UI → validate**. For each stage:
- Load the relevant skill (**rt-safety** always for shell/DSP; **dsp-design** for DSP; **juce-ui** for UI; **build-and-validate** throughout).
- Implement against the contracts — the actual files, never from memory.
- Check unfamiliar JUCE APIs against the pinned JUCE source, and algorithms against their reference papers, rather than working from memory.
- End of stage: run `scripts/gate.sh` (must pass), then dispatch **code-reviewer** on the stage diff with paths to the contract files. BLOCK verdicts are fixed before the next stage.

## 4. Validate & wrap
Final gate + code-reviewer pass over the whole diff. For DSP cores or concurrency-heavy code, get a second review from a different vendor's model if one is available. Confirm the parameter set in the built plugin matches `docs/contracts/parameters.md` exactly. Log any newly-discovered pitfall to the framework's `docs/critical-patterns.md`.

Rules: one writer at a time — never parallel edits. Contracts are immutable mid-build; if reality contradicts one, stop and re-plan explicitly with the user.
