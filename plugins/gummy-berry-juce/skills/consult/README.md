# consult

Second opinions from a different AI model, and cheap delegation for mechanical batch work.

## What it covers

- **Why:** expensive models make decisions, cheap models do the typing, and a model from a *different* vendor reviews. A model reviewing its own kind of output shares its blind spots.
- **Second opinions through the Codex CLI** (GPT): review mode for high-stakes diffs, challenge mode to try to break lock-free or concurrency code, consult mode when stuck. When Claude and Codex flag the same line on their own, it's almost certainly a real problem.
- **Other CLIs** if installed: Gemini CLI, or a local model through Ollama for free batch work. It checks what's installed first and falls back to Claude agents.
- **Cheap batches:** renames, boilerplate from a spec and test scaffolds go to the mechanic agent or a local model, one at a time. Anything that needs a decision stays with the main session.
- **Cost rules:** only consult on audio-thread concurrency, state-format changes, releases, or when stuck. One round, then decide.

## When it loads

When a review deserves a second model, when the agent is stuck on a hard problem, or when it's handing off a large mechanical batch.

## Requirements

Optional: the `codex`, `gemini` or `ollama` CLIs. Without them the skill uses Claude agents only.

## Relies on

- The mechanic, code-reviewer and bug-investigator agents

## Part of gummy-berry-juce

This skill ships with the [gummy-berry-juce](../../README.md) plugin and links to its shared files, so install the whole plugin rather than copying this folder on its own:

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install gummy-berry-juce@marula-skills
```

The agent's instructions are in [SKILL.md](SKILL.md).
