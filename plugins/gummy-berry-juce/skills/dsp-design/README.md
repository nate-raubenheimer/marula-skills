# dsp-design

Guidance for designing and writing the audio processing in a JUCE plugin.

## What it covers

- **Use a library first:** `juce::dsp`, then `chowdsp_utils` (check its mixed BSD/GPL3 licences), and only then hand-written DSP, with the reason written into the architecture contract.
- **Habits that aren't optional:** `ScopedNoDenormals`, smoothing every audible parameter (zipper noise is a bug), oversampling nonlinear stages and reporting the added latency, recalculating coefficients only when a parameter changes, resetting all state in `prepareToPlay` and `reset()`, and processing in `float` unless `double` is justified.
- **Workflow:** design the signal flow on paper, prototype and voice it by ear in the Standalone build, then lock it in with spec tests (silence, NaN, level, frequency response, reset, and a characterisation render) before merging.
- **Research, don't guess:** algorithm questions (filter topologies, BLEP, physical modelling, dynamics detectors) go to the researcher agent to find the real literature or reference code.

## When it loads

When the agent designs or implements any audio processing. It loads alongside [rt-safety](../rt-safety/).

## Relies on

- [standards/30-testing.md](../../standards/30-testing.md)
- The [rt-safety](../rt-safety/) skill
- The researcher agent
- `docs/contracts/architecture.md` from [plugin-planning](../plugin-planning/)

## Part of gummy-berry-juce

This skill ships with the [gummy-berry-juce](../../README.md) plugin and links to its shared files, so install the whole plugin rather than copying this folder on its own:

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install gummy-berry-juce@marula-skills
```

The agent's instructions are in [SKILL.md](SKILL.md).
