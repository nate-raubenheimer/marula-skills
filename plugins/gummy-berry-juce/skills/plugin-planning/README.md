# plugin-planning

Plan a new plugin or a major feature on a shared Excalidraw blueprint, then as three written contracts, before any code is written.

## What it covers

The agent runs a [grill-with-blueprints](../grill-with-blueprints/) session on `docs/blueprints/<plugin>.excalidraw`: it draws the signal flow and a UI wireframe, pins each round of questions to the part of the drawing it's about, and keeps going until nothing is left open. You answer in chat or on the canvas. (Prefer chat only? Say so; the contracts are the same.) Then it writes three files in `docs/contracts/`:

| File | What it holds |
|---|---|
| `parameters.md` | One row per parameter: id, range, default, skew, units, smoothing time, and the UI control it maps to. The source for the parameter layout, UI bindings and presets |
| `architecture.md` | What it is and why (the old brief), signal flow, each DSP unit and where it comes from, which thread runs what, latency, oversampling, presets, and the UI layout and metering |
| `plan.md` | A staged build plan (shell, DSP, UI, validate) where each stage ends with a passing gate and a code review against the contracts |

Commit the blueprint alongside the contracts. Once building starts the contracts are frozen. If reality contradicts one, the agent stops, tells you, and re-plans, updating both the contract and the blueprint.

## When it loads

Before any code in the full lane: the `/new-plugin` and `/feature` commands.

## Relies on

- The [grill-with-blueprints](../grill-with-blueprints/) skill, bundled with this plugin
- [standards/realtime.md](../../standards/realtime.md) and [project.md](../../standards/project.md)
- The `/new-plugin`, `/feature` and `/gate` commands
- The code-reviewer agent

## Part of gummy-berry-juce

This skill ships with the [gummy-berry-juce](../../README.md) plugin and links to its shared files, so install the whole plugin rather than copying this folder on its own:

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install gummy-berry-juce@marula-skills
```

The agent's instructions are in [SKILL.md](SKILL.md).
