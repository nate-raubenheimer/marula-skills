# gummy-berry-juce

An agent framework for building JUCE audio plugins and instruments with CMake, packaged as a Claude Code plugin: real-time safety rules enforced by hooks, a contract-first build pipeline, a hard quality gate, and a JUCE 9 project template with a WebView UI.

## How it works

One writer, skills for expertise, hard gates. The main session plans and writes all production code, loading **skills** (RT-safety, DSP design, WebView UI, planning, build) for domain knowledge. Two read-only **agents** handle what benefits from a fresh context: code review and bug root-cause analysis. Quality is enforced in tiers: edit hooks (auto-format and an RT-safety scan on every edit), a blocking gate (`-Werror` build → clang-tidy → Catch2 → pluginval 10), and taste in the skills. New plugins and major features start with a **blueprint**: the design is grilled on a shared Excalidraw canvas (bundled [grill-with-blueprints](skills/grill-with-blueprints/) skill), then written up as three immutable **contracts** (parameters, architecture, plan), so every stage and reviewer works from the same spec. The reasoning is in [docs/DESIGN.md](docs/DESIGN.md).

## Layout

| Path | What |
|---|---|
| `standards/` | The rules: [realtime.md](standards/realtime.md) (thread model, banned operations, approved patterns), [testing.md](standards/testing.md), [project.md](standards/project.md) (stack, formats, parameters, release) |
| `skills/` | Loaded on demand, each with a README: [plugin-planning](skills/plugin-planning/), [grill-with-blueprints](skills/grill-with-blueprints/) (a symlink to the repo's standalone skill), [rt-safety](skills/rt-safety/), [dsp-design](skills/dsp-design/), [juce-ui](skills/juce-ui/), [build-and-validate](skills/build-and-validate/) |
| `agents/` | `code-reviewer` and `bug-investigator`; both read-only and run on the session's model |
| `commands/` | `/new-plugin` and `/feature` (full lane), `/fix` (light lane), `/gate` |
| `hooks/` | Format-on-edit and an RT-safety scan; both accept Claude Code and VS Code hook input |
| `template/` | Plugin skeleton: JUCE 9.0.6 + CMake + WebView UI (`@juce-framework/webview`) + Catch2 + gate + CI |
| `docs/` | [DESIGN.md](docs/DESIGN.md) (rationale) and [critical-patterns.md](docs/critical-patterns.md) (a living database of mistakes) |

## Install

```bash
claude plugin marketplace add nate-raubenheimer/marula-skills
claude plugin install gummy-berry-juce@marula-skills
```

`skills/grill-with-blueprints` is a symlink to the repo's standalone skill, so it stays one copy. Installing from GitHub copies the skill into the plugin. Installing from a local clone path skips the symlink, so add the root `marula-skills` plugin too if you work that way. On Windows, clone with symlinks enabled (Developer Mode, or `git config core.symlinks true`).

When scaffolding a plugin from `template/`, replace the company and bundle placeholders (`COMPANY_NAME`, `BUNDLE_ID`, `PLUGIN_MANUFACTURER_CODE`) along with the plugin name; see the header comment in `template/CMakeLists.txt`.

Tools the template and gate expect: `brew install cmake ninja node clang-format llvm && brew install --cask pluginval` (clang-tidy comes with `llvm`).

## Updating JUCE

Change `GIT_TAG` in `template/CMakeLists.txt`, set `@juce-framework/webview` in `template/ui/package.json` to the version in JUCE's `modules/juce_gui_extra/native/typescript/webview-interop/package.json`, read JUCE's `BREAKING_CHANGES.md` for the versions in between, and run the gate on a fresh scaffold.

## Harness portability

The knowledge is plain markdown, and the enforcement that matters (git pre-commit, `gate.sh`, CI) works whichever editor or agent wrote the code. Scaffolded projects keep their instructions in `AGENTS.md`, which `CLAUDE.md` imports. See [docs/DESIGN.md](docs/DESIGN.md).
