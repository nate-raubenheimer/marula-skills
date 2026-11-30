# plugin-planning

Plan a new plugin or a major feature as a set of written contracts before any code is written.

## What it covers

The agent interviews you until it can write each contract without guessing, pushes back on scope, then writes five files in `docs/contracts/`:

| File | What it holds |
|---|---|
| `brief.md` | What it is in words a musician would understand, the sonic goal and references, who it's for, what it won't do, and when it's done |
| `parameters.md` | One row per parameter: id, range, default, skew, units, smoothing time. The source for the parameter layout, UI bindings and presets |
| `architecture.md` | Signal flow, each DSP unit and where it comes from, which thread runs what, latency, oversampling and preset strategy |
| `ui.md` | Layout, every control mapped to a parameter id, metering needs, shared controls used |
| `plan.md` | A staged build plan (shell, DSP, UI, validate) where each stage ends with a passing gate and a code review against the contracts |

Once building starts the contracts are frozen. If reality contradicts one, the agent stops, tells you, and re-plans with a changelog note.

## When it loads

Before any code in the full lane: the `/new-plugin` and `/feature` commands.

## Relies on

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
