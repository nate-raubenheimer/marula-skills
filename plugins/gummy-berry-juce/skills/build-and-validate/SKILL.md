---
name: build-and-validate
description: Build, test, and validation workflow for gummy-berry JUCE projects — CMake configure/build, running the gate (build, clang-tidy, Catch2, pluginval), interpreting failures, and CI. Load when building, running the gate, or debugging build/validation failures.
---

# Build & Validate

## Daily loop

```bash
cmake -B build -G Ninja -DCMAKE_BUILD_TYPE=Debug -DGB_JUCE_PATH="$HOME/JUCE"
cmake --build build --target MyPlugin_Standalone   # fastest iteration
```

Node.js and npm are build dependencies (the WebView UI bundle).

## The gate: `scripts/gate.sh`

Run it before calling any task done. It's blocking and sequential:

1. Release build with warnings as errors
2. clang-tidy over `src/`
3. CTest (the Catch2 suite)
4. pluginval at strictness 10 on the VST3

A red gate means the task isn't done. Never weaken the gate to get a pass. If a tool is missing, install it (`brew install cmake ninja node clang-format llvm && brew install --cask pluginval`; clang-tidy lives in `$(brew --prefix llvm)/bin`). The gate fails loudly rather than skipping a stage.

## Common failures

| Symptom | Usual cause |
|---|---|
| pluginval hangs or times out | Blocking wait or lock in `processBlock`/`prepareToPlay` |
| pluginval state-restore failure | `get`/`setStateInformation` asymmetry, or a parameter added without a new `ParameterID` version |
| Works in Debug, fails in Release | Undefined behaviour; run the ASan/UBSan build before guessing |
| AU missing in Logic | Bundle ID or manufacturer-code collision, or a stale cache: `killall -9 AudioComponentRegistrar` |
| CI-only failures | Assumed block size, channel count or sample rate; see the matrix in [standards/testing.md](../../standards/testing.md) |
| Code that compiles nowhere but a test target | A `JucePlugin_*` macro the console-app target doesn't define; see `docs/critical-patterns.md` |

## Rules

- Never edit generated files (`build*/`, `*_artefacts`, `ui/dist/`); fix the source.
- Never commit on a red gate. The pre-commit hook enforces formatting and the RT scan; CI enforces the rest.
- If you can't find a build failure's root cause in two attempts, stop and dispatch **bug-investigator** instead of looping.
