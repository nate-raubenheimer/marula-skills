# Marula Skills

Agent skills and plugins from [Marula Music](https://github.com/nate-raubenheimer), built while designing audio plugins with AI coding agents. Each skill is a standard [Agent Skills](https://agentskills.io) folder (`SKILL.md` plus scripts), so it works in Claude Code, OpenAI Codex, Cursor, Gemini CLI, Antigravity, VS Code (Copilot) and other agents that support skills, with whichever model they run.

| Skill | What it does |
|---|---|
| [grill-with-blueprints](skills/grill-with-blueprints/) | A relentless design interview held on a shared Excalidraw canvas. The agent draws the blueprint, pins each round of questions to the part it's about, and reads your answers, comments and sketches back from the drawing. [Docs →](skills/grill-with-blueprints/README.md) |
| [content-quality-scorer](skills/content-quality-scorer/) | Scores a URL or pasted copy against Google's current people-first content guidance and spam policies across 10 weighted metrics, then rewrites it to fix what dragged the score down. [Docs →](skills/content-quality-scorer/README.md) |

More skills will follow.

### Plugins

| Plugin | What it does |
|---|---|
| [gummy-berry-juce](plugins/gummy-berry-juce/) | Agent framework for building JUCE 9 audio plugins with CMake: planning on a grill-with-blueprints canvas, a contract-first pipeline, RT-safety hooks and gate, review and debugging agents, and a WebView project template. Claude Code plugin. [Docs →](plugins/gummy-berry-juce/README.md) |

![grill-with-blueprints demo](skills/grill-with-blueprints/examples/saturator-demo.png)

## Install

**Any agent** (the [`skills` CLI](https://github.com/vercel-labs/skills) installs into every agent it finds):

```
npx skills add nate-raubenheimer/marula-skills
```

**Claude Code plugin:**

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install marula-skills@marula-skills
/plugin install gummy-berry-juce@marula-skills   # JUCE plugin framework
```

**Manual:** copy a folder from `skills/` into your agent's skills directory. The [skill docs](skills/grill-with-blueprints/README.md#install) list the path for each agent.

## Requirements

- An agent that can run shell commands and edit files in your project
- Python 3.9+ (the helper scripts use only the standard library)
- For grill-with-blueprints, a live Excalidraw editor. Use Orca, the VS Code/Cursor/Antigravity extension, or the skill's built-in browser editor, which works anywhere.

## Repository layout

```
skills/<skill>/
  SKILL.md          instructions the agent follows
  README.md         documentation for people
  scripts/          helper scripts the agent runs
  references/       detail the agent reads on demand
  agents/           per-agent metadata (e.g. Codex display name)
  examples/
plugins/<plugin>/   full Claude Code plugins (agents, commands, hooks, skills)
.claude-plugin/     Claude Code plugin + marketplace manifests
```

## Credits

grill-with-blueprints builds on the grilling loop from Matt Pocock's [skills](https://github.com/mattpocock/skills) (MIT).

## License

[MIT](LICENSE)
