---
name: dsp-design
description: DSP design and implementation guidance for JUCE plugins — algorithm selection, juce::dsp and chowdsp_utils usage, smoothing, oversampling, denormals, and the prototype-then-spec-test workflow. Load when designing or implementing any audio processing.
---

# DSP Design

All audio-thread code also follows [rt-safety](../rt-safety/SKILL.md); load it alongside this skill.

## Library first

Don't hand-roll what a maintained library does well:

1. **`juce::dsp`**: IIR/FIR, `StateVariableTPTFilter`, `LadderFilter`, `Convolution` (loads in the background), `FFT`, `Oversampling`, `Compressor`/`Limiter`, `SIMDRegister`.
2. **`chowdsp_utils`** when `juce::dsp` falls short: more filter families, linear-phase EQ, anti-aliased waveshapers, resamplers. Check each module's licence (mixed BSD/GPL3).
3. **Hand-rolled** only with a reason recorded in `docs/contracts/architecture.md` (novel algorithm, character, performance). Hand-rolled units get the strictest tests.

For algorithms (filter topologies, BLEP/BLAMP, physical models, detector design), work from the actual paper or reference implementation, not from memory, and cite it in the architecture contract.

## Habits that aren't optional

- `juce::ScopedNoDenormals` in `processBlock`; feedback paths (filters, reverbs) that FTZ can't reach get explicit flushing or a tiny DC offset.
- Smooth every audible parameter (`juce::SmoothedValue`, ramp time from the parameter spec). Zipper noise is a defect.
- Oversample nonlinear stages (`juce::dsp::Oversampling`) and report the added latency with `setLatencySamples()`.
- Recompute coefficients when parameters change, not per sample.
- Reset all state (filters, delay lines, smoothers, envelopes) in `prepareToPlay` and `reset()`.
- Process in `float`; use `double` only where the numerics demand it (low-frequency coefficients, accumulators).

## Workflow: prototype → voice → lock

1. Sketch the signal flow and algorithm choices in the architecture contract.
2. Prototype in the Standalone build and voice it by ear.
3. When it sounds right, lock it with the spec tests in [standards/testing.md](../../standards/testing.md), then merge.
