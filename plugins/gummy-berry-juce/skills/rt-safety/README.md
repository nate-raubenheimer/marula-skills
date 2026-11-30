# rt-safety

Rules for code that runs on the audio thread, and the approved ways to pass data between threads.

## What it covers

- **A five-step method:** decide which thread the code runs on (anything reachable from `processBlock` is audio-thread code), pick a communication pattern from the approved list (atomics, a single-producer FIFO, release-pool handover, cached parameter pointers), write down which thread owns each member, allocate everything in `prepareToPlay`, and check the diff against the banned-symbol list before finishing.
- **A review checklist** the code-reviewer agent uses: no allocation, locks or I/O anywhere in the audio path (including hidden ones like `String`, `std::function`, vector growth and `shared_ptr` destruction), denormal handling, no assumptions about block size or channel count, smoothed parameters, lock-free atomics checked with `static_assert`, latency reported, and nothing destroyed on the audio thread.

## When it loads

Before the agent writes or reviews any code that runs on the audio thread: `processBlock`, `prepareToPlay`, DSP classes, parameter reads and metering.

## Relies on

- [standards/10-realtime-rules.md](../../standards/10-realtime-rules.md), which holds the full rules, and [00-overview.md](../../standards/00-overview.md) for the three-thread model and banned symbols
- The rt-safety-check hook, which scans every edit
- The code-reviewer agent

## Part of gummy-berry-juce

This skill ships with the [gummy-berry-juce](../../README.md) plugin and links to its shared files, so install the whole plugin rather than copying this folder on its own:

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install gummy-berry-juce@marula-skills
```

The agent's instructions are in [SKILL.md](SKILL.md).
