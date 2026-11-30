---
name: plugin-planning
description: Contract-first planning for a new plugin or major feature. Produces immutable spec files (creative brief, parameter spec, architecture, UI spec, plan) in docs/contracts/ that every build stage and reviewer works from. Use before writing any code in the full lane (/new-plugin, /feature).
---

# Plugin Planning — contract first

Every downstream stage (DSP, UI, review) reads these files, never a paraphrase of them. That's what stops drift. Once the build starts the contracts are immutable; changing one is an explicit re-planning step with the user.

Interview the user until each contract can be written without guessing, and push back on scope. Link prior research rather than copying it. Then write, in order:

1. **`docs/contracts/brief.md`**: what it is, in a paragraph a musician would understand; the sonic goal and references; who it's for; what it deliberately doesn't do; when it's done.
2. **`docs/contracts/parameters.md`**, the contract everything else hangs on. One row per parameter:

   | id | name | type | range | default | skew/steps | units | smoothing | automatable | notes |

   IDs follow [standards/project.md](../../standards/project.md#parameters). Every audible parameter states its smoothing time. The APVTS layout, UI bindings and preset schema all derive from this table.
3. **`docs/contracts/architecture.md`**: signal flow (text or mermaid); each DSP unit with its algorithm and source (`juce::dsp`, `chowdsp_utils`, or hand-rolled with a reason); a thread map naming every audio↔UI channel per [standards/realtime.md](../../standards/realtime.md); latency sources, oversampling, and the state/preset strategy.
4. **`docs/contracts/ui.md`**: layout (or a link to mockups); every control mapped to a parameter ID, with no orphans either way; metering needs, each named as a channel in the architecture; component-library controls used; size and resizing.
5. **`docs/contracts/plan.md`**: staged build, **shell → DSP → UI → validate**. Each stage is a checklist small enough to finish and gate on its own, and ends with a passing `scripts/gate.sh` and a code-reviewer pass against these contracts.

## Rules

- No code before the contracts are complete and the user has approved them.
- If reality contradicts a contract mid-build, stop, raise it, re-plan with the user, and update the contract with a changelog note.
