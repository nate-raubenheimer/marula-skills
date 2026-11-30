# build-and-validate

How to build, test and validate a gummy-berry JUCE project, and what to do when it fails.

## What it covers

- **The daily loop:** configure with CMake, build, and run the Standalone app for the fastest iteration.
- **The gate** (`scripts/gate.sh`), which must pass before any task counts as done. In order: a Release build with warnings as errors, clang-tidy, the Catch2 tests through CTest, and pluginval at strictness 10 on the VST3.
- **Reading failures:** a table of common symptoms and their usual causes. For example, pluginval hanging usually means a lock or blocking wait in `processBlock`, and an AU missing in Logic usually means a bundle ID clash or a stale AU cache.
- **Rules:** never edit generated files, never commit with a red gate, and hand a build failure to the bug-investigator agent after two failed attempts.

## When it loads

When the agent builds, runs the gate or debugs a build or validation failure.

## Requirements

`brew install cmake clang-format llvm && brew install --cask pluginval`. The gate fails loudly if a tool is missing rather than skipping it.

## Relies on

- [standards/20-cmake-structure.md](../../standards/20-cmake-structure.md), [30-testing.md](../../standards/30-testing.md) and [50-ci-release.md](../../standards/50-ci-release.md)
- The `/gate` command and `scripts/gate.sh` from the [project template](../../template/)
- The bug-investigator agent

## Part of gummy-berry-juce

This skill ships with the [gummy-berry-juce](../../README.md) plugin and links to its shared files, so install the whole plugin rather than copying this folder on its own:

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install gummy-berry-juce@marula-skills
```

The agent's instructions are in [SKILL.md](SKILL.md).
