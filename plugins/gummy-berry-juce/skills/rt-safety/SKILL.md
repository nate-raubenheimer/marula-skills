---
name: rt-safety
description: Real-time audio-thread safety rules and approved lock-free patterns for JUCE plugins. Load before writing or reviewing ANY code that runs on the audio thread (processBlock, prepareToPlay, DSP classes, parameter reads, metering).
---

# RT-Safety

Read [standards/realtime.md](../../standards/realtime.md) now; it holds the rules and the approved patterns. Then work like this:

1. **Classify the code.** Anything reachable from `processBlock` is audio-thread code, all the way down its call graph.
2. **Pick a pattern from the approved list** (atomics, single-producer FIFO, release-pool handover, cached parameter pointers). Don't invent a new concurrency mechanism. If none fits, use farbot or crill and say why.
3. **Write down thread ownership** in the class comment: which members belong to which thread, and how shared ones are shared.
4. **Allocate everything in `prepareToPlay`**, sized for the worst case.
5. **Audit your own diff** against the "never" list before finishing. The edit hook scans too, but it only sees what a regex can.

## Review checklist (the code-reviewer uses this too)

- [ ] No allocation, locks or I/O anywhere in the audio call graph, including hidden ones (`String`, `std::function`, container growth, the last `shared_ptr` release)
- [ ] `ScopedNoDenormals` and unused-output clearing at the top of `processBlock`
- [ ] No block-size or channel-count assumptions; zero-length blocks handled
- [ ] Parameters read through cached raw-value atomics; audible ones smoothed; smoothers reset in `prepareToPlay`
- [ ] All cross-thread traffic uses an approved pattern, with memory ordering justified
- [ ] `static_assert (is_always_lock_free)` on every atomic type used
- [ ] Latency reported if introduced; state save/load on the message thread only
- [ ] Nothing destroyed on the audio thread
