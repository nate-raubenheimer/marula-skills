# Testing

| Code | Approach |
|---|---|
| **Logic**: parameters, state save/load, MIDI, routing, presets | Test first. The behaviour is knowable up front. |
| **DSP** you voice by ear | Prototype freely, then lock it with spec tests before merging. Test-first on unvoiced DSP produces fake tests. |

Nothing merges untested. A DSP unit without its spec tests fails review.

## Spec tests for every DSP unit

Run across sample rates **44.1, 48 and 96 kHz** and block sizes **1, 16, 333 and 4096**, plus zero-length blocks:

1. Silence in → silence out (or a documented exception, such as a reverb tail decaying below −90 dBFS in a stated time).
2. No NaN, inf or denormals for white noise, impulse, DC and full-scale sine.
3. Output within the unit's documented headroom for full-scale input.
4. Frequency response against the expected curve where it's meaningful (±0.5 dB unless stated).
5. Reset: prepare → process → reset → process gives identical output.
6. A characterization render compared against a golden file with tolerance. Regenerating goldens is an explicit, reviewed decision.

## Structure

- Catch2 v3 through CMake, registered with CTest. The test target compiles the plugin sources directly (see the template), so tests exercise your code without a plugin bundle.
- Processor-level tests run the `AudioProcessor` headlessly: `prepareToPlay` → known signals → assertions. `melatonin_test_helpers` adds audio matchers if you want them.
- Every fixed bug gets a test that reproduces it, written before the fix, plus a `docs/critical-patterns.md` entry if the bug class generalises.

## Host-level validation

- **pluginval at strictness 10** is a merge gate, run by `scripts/gate.sh` and by CI on macOS. It covers parameter fuzzing, state restore and threading.
- pluginval is necessary, not sufficient: smoke-test in at least one real host before a release.

## Sanitizers

| Sanitizer | Where |
|---|---|
| ASan + UBSan | Every CI run (test target) |
| TSan, RTSan | Local runs when touching concurrency; see [realtime.md](realtime.md) |
