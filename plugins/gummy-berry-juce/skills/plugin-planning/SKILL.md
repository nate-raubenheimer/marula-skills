---
name: plugin-planning
description: Contract-first planning for a new plugin or major feature. Grills the design on a shared Excalidraw blueprint (grill-with-blueprints), then writes three immutable contracts (parameters, architecture, plan) in docs/contracts/ that every build stage and reviewer works from. Use before writing any code in the full lane (/new-plugin, /feature).
---

# Plugin Planning — blueprint, then contracts

Every downstream stage (DSP, UI, review) reads the contracts, never a paraphrase of them. That's what stops drift. Once the build starts the contracts are immutable; changing one is an explicit re-planning step with the user.

## 1. Grill the design on a blueprint

Load the **grill-with-blueprints** skill (bundled with this plugin) and run it on `docs/blueprints/<plugin>.excalidraw`. Draw the signal flow and a UI wireframe, and grill until every question is resolved or explicitly parked. Its audio reference lists the branches that matter for plugins: topology and order, gain staging, latency and alignment, nonlinearity and oversampling, dynamics, modulation and smoothing, controls and visual feedback, host integration.

Push back on scope. Link prior research rather than copying it. If the user doesn't want a canvas, run the same interview in chat; the contracts below don't change.

Commit the blueprint with the project. It's the visual record of the design; the contracts are the binding text. If they ever disagree, the contracts win, and re-planning updates both.

## 2. Write the contracts

Write them from the settled blueprint, in order, and get the user's approval:

1. **`docs/contracts/parameters.md`**, the contract everything hangs on. One row per parameter:

   | id | name | type | range | default | skew/steps | units | smoothing | automatable | control | notes |

   IDs follow [standards/project.md](../../standards/project.md#parameters). Every audible parameter states its smoothing time. `control` names the UI control and where it sits (e.g. "knob, Drive panel"), or `internal` if it has no control. The APVTS layout, UI bindings and preset schema all derive from this table.

2. **`docs/contracts/architecture.md`**:
   - **What and why**, at the top: what it is in a paragraph a musician would understand, the sonic goal and references, what it deliberately doesn't do, and when it's done.
   - **Signal flow** (mermaid or text; link the blueprint frames).
   - **DSP units**: each with its algorithm and source (`juce::dsp`, `chowdsp_utils`, or hand-rolled with a reason).
   - **Threads**: every audio↔UI channel named, per [standards/realtime.md](../../standards/realtime.md).
   - **Latency, oversampling, state and presets.**
   - **UI**: layout (link the wireframe frame or mockups), size and resizing, metering needs (each one a named channel above), component-library controls used.

3. **`docs/contracts/plan.md`**: staged build, **shell → DSP → UI → validate**. Each stage is a checklist small enough to finish and gate on its own, and ends with a passing `scripts/gate.sh` and a code-reviewer pass against the contracts.

## Rules

- No code before the contracts are complete and the user has approved them.
- Every parameter has a control or is marked `internal`; every control in the architecture's UI section maps to a parameter. Check both directions before asking for approval.
- If reality contradicts a contract mid-build, stop, raise it, re-plan with the user, and update the contract (with a changelog note) and the blueprint.
- For a `/feature`, update the existing contracts and blueprint rather than starting new ones.
