# Project decisions

The template is the reference for how things are wired; this file records the decisions behind it and the rules the template can't show.

## Stack

- **JUCE 9** (the template pins 9.0.6), CMake only (no Projucer), **C++20**. Opt into C++23 per project once its minimum macOS version supports the library features you need.
- macOS 12 minimum. JUCE comes from a local checkout (`-DGB_JUCE_PATH=~/JUCE`) or a pinned `FetchContent` tag, never a system-wide install.
- WebView UIs use the `@juce-framework/webview` npm package. Its version must match what the JUCE backend expects (1.0.0 for JUCE 9.0.x), so bump the two together.
- Warnings are errors on project code; JUCE compiles as a system dependency so its warnings don't gate you.
- `.clang-format` and `.clang-tidy` (shipped in the template) are law. Formatting is applied automatically; a clean clang-tidy run is part of the gate.

## Formats and platforms

| Target | When |
|---|---|
| VST3 + AU + Standalone on macOS (universal binary for release) | Every build; Standalone is the fast loop |
| VST3 on Windows | CI only; must stay green |
| CLAP | `-DGB_ENABLE_CLAP=ON`, through clap-juce-extensions (JUCE has no native CLAP format) |
| AAX, Linux | Not until a real need. Linux on JUCE 9 also needs `libxi-dev`. |

CLAP notes: `AudioProcessor::wrapperType` is `Undefined` in CLAP builds, so don't branch on it. Set `CLAP_FEATURES` per plugin (`instrument …` for synths); `IS_SYNTH` doesn't reach the CLAP wrapper.

## Code rules

- RAII everywhere; `std::unique_ptr` is the default owner and raw pointers never own. Nothing is destroyed on the audio thread.
- `JUCE_DECLARE_NON_COPYABLE_WITH_LEAK_DETECTOR` on every Component and processor class.
- Follow JUCE naming (`camelCase` members and functions, `PascalCase` types, no `m_`). Use `juce::String` at JUCE API boundaries; prefer `std` types elsewhere.
- Any class touched by two threads documents which thread owns which member.
- Comments state constraints the code can't express (thread ownership, units, ranges), not narration.

## Parameters

- IDs are `snake_case`, stable forever once shipped, and versioned (`ParameterID { "filter_cutoff", 1 }`). Adding parameters after a release means a new version hint.
- Ranges in real-world units with the right skew (logarithmic for frequency, dB for gain).
- `docs/contracts/parameters.md` is the single source of truth: the APVTS layout, UI bindings and presets all derive from it.

## Versioning and release

- The `VERSION` file is the single source of truth; CMake reads it.
- Release builds come from CI, never a laptop. CI must be green, the gate must pass locally, and the version bump and changelog entry land first.
- macOS: sign bundles with a Developer ID Application certificate (`codesign --options=runtime --timestamp`), ship a `.pkg` signed with a Developer ID Installer certificate, and notarize and staple the outermost container only.
- Windows signing (Azure Trusted Signing or an EV certificate) waits until Windows builds are distributed.
