# gummy-berry-juce — design and rationale

This records why the framework is shaped the way it is, so future changes argue with the reasons rather than re-deriving them. First decided 2026-07-13; revised 2026-11-30 for JUCE 9, and trimmed now that current models need far less hand-holding.

## One writer, skills for expertise, hard gates

The main session plans and writes all production code, loading **skills** for domain knowledge (RT-safety, DSP, WebView UI, planning, build). Two reasons:

1. **Parallel writers produce incompatible halves.** A plugin's processor, editor and parameter layout are one tightly coupled system. Agents writing them concurrently each make decisions the others never see. Parallelise reading, never writing.
2. **A subagent adds context isolation, not expertise.** A "DSP agent" is the same model; what makes it expert is the knowledge it loads, which is a skill the single writer can load while keeping full context.

Subagents exist only where isolation pays: **code-reviewer** (fresh eyes that didn't watch the author rationalise) and **bug-investigator** (deep dives that would otherwise flood the writer's context). Both are read-only and run on the session's own model.

Removed in the 2026-11 revision: a cheap-model "mechanic" for typing out fully specified edits, a research agent, and a cross-model "consult" skill. Current harnesses have capable built-in research and search, and the main model does mechanical edits fast enough that a handoff costs more than it saves.

## Contracts stop drift

Summaries lose decisions. The full lane grills the design on a shared Excalidraw blueprint (the bundled grill-with-blueprints skill), then writes three immutable contracts to `docs/contracts/` (parameters, architecture, plan), and every stage and reviewer reads the actual files. The parameter spec carries the most weight: the APVTS layout, UI bindings and preset schema all derive from it, and its `control` column ties each parameter to the UI. Until 2026-11 there were five contracts; the brief folded into architecture and the UI spec into parameters plus an architecture section, because five was too much ceremony for small plugins and the blueprint now carries the visual design. There are two lanes because ceremony kills adoption: `/new-plugin` and `/feature` use contracts; `/fix` skips them but keeps root-cause discipline and the gate.

## Enforcement tiers

Hooks hold almost every time; instructions in a markdown file hold most of the time. So anything that must always be true lives in tooling:

1. **Instant**: edit hooks auto-format and scan realtime function bodies for banned operations.
2. **Gate**: `scripts/gate.sh` (Release build with `-Werror` → clang-tidy → Catch2 → pluginval 10), the pre-commit hook (format + RT scan) and CI (macOS, Windows, ASan/UBSan).
3. **Advisory**: style and taste in skills and standards, weighed by the reviewer.

`AGENTS.md` carries only what tooling can't check.

## Harness portability

The knowledge is plain markdown and the binding enforcement (pre-commit, `gate.sh`, CI) doesn't care which editor or agent wrote the code. Scaffolded projects keep instructions in `AGENTS.md`, with `CLAUDE.md` importing it, because not every harness reads both. The hook scripts accept Claude Code's and VS Code's hook input formats and filter tool names themselves, since VS Code ignores matchers.

## Template notes

- Layout and mechanics follow Pamplejuce (VERSION file, Catch2 + CTest, pluginval in CI, warnings as errors); the WebView editor comes from shipped in-house plugins.
- The test target compiles the plugin sources itself as a JUCE console app. JUCE's plugin defines make a shared library more trouble than the compile time saves at this size; the cost is that `JucePlugin_*` macros differ between the two targets (see `critical-patterns.md`).
- The WebView frontend library is the `@juce-framework/webview` npm package, pinned to the version the JUCE backend expects.

## Deferred

- AAX, Linux and Windows signing, until a plugin needs them.
- RTSan and TSan jobs in CI (local runs for now; see `standards/realtime.md`).
