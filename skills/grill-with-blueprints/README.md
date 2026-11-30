# grill-with-blueprints

A design interview held on a shared Excalidraw canvas. Your coding agent draws the design as a **blueprint**: signal flow, architecture, a UI wireframe. It pins each round of questions to the part of the drawing it's about and keeps grilling until every decision is made. You answer in chat or by drawing and writing on the canvas, and the agent reads your edits back from the file.

![A blueprint mid-session: signal flow on the left, question cards on the right](examples/saturator-demo.png)

It's built for designs that are easier to argue about as a picture: audio signal flow and DSP, plugin UIs, routing, system architecture, state machines. The grilling loop comes from Matt Pocock's [`grill-with-docs`](https://github.com/mattpocock/skills).

- [How a session works](#how-a-session-works)
- [Install](#install)
- [Choosing an editor](#choosing-an-editor)
- [Running a session](#running-a-session)
- [Answering on the canvas](#answering-on-the-canvas)
- [What you end up with](#what-you-end-up-with)
- [The helper script](#the-helper-script)
- [Troubleshooting](#troubleshooting)
- [Privacy and network](#privacy-and-network)

## How a session works

1. You describe what you're designing. The agent creates (or opens) an `.excalidraw` file and gets it open in a live editor next to you.
2. It draws a first sketch of the design as it understands it. A wrong first draft is useful: it gives you something to correct.
3. Each round, it asks every question it can ask right now. Each question goes on the canvas as a numbered card with a recommended answer, and a red `Q3` marker sits on the block it's about. The same round appears in chat, worded so that "yes" accepts the recommendation.
4. You answer in chat, on the canvas, or both.
5. Next turn, the agent reads what you changed in the file and treats it as your answers. It redraws the design to match, turns settled cards green (or grey when parked), removes the comments it has folded in, and asks the next round.
6. When no questions are left, it does a final tidy, summarises the design, and asks you to confirm before anything gets built.

## Install

The skill is a standard `SKILL.md` folder ([agentskills.io](https://agentskills.io)), so it works in any agent that supports Agent Skills and can run shell commands. **Python 3.9+** must be installed.

**Any agent, one command** (the [`skills` CLI](https://github.com/vercel-labs/skills) detects your agents and installs into each):

```
npx skills add nate-raubenheimer/marula-skills
```

**Claude Code plugin:**

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install marula-skills@marula-skills
```

**Manual**: copy `skills/grill-with-blueprints/` into your agent's skills folder:

| Agent | Personal (all projects) | Project only |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| Cursor | `~/.cursor/skills/` | `.cursor/skills/` |
| Gemini CLI | `~/.gemini/skills/` | `.gemini/skills/` |
| Antigravity | `~/.gemini/config/skills/` | `.agents/skills/` |
| VS Code (Copilot) | `~/.copilot/skills/` | `.github/skills/` |

These paths move from time to time. If your agent doesn't see the skill, check its docs ([Claude Code](https://code.claude.com/docs/en/skills), [Codex](https://developers.openai.com/codex/skills), [Cursor](https://cursor.com/docs/skills), [Gemini CLI](https://geminicli.com/docs/cli/using-agent-skills/), [Antigravity](https://antigravity.google/docs/skills), [VS Code](https://code.visualstudio.com/docs/copilot/customization/agent-skills)).

It works with any model that drives a coding agent well: Claude, GPT, Gemini, or whatever your agent runs. Plain chat apps without file and shell access can't use it, because the agent has to read and write the drawing on your disk.

## Choosing an editor

You need a live view of the drawing that saves your edits to the file. The agent picks one for you by running `blueprint.py editors`, which detects where it is running:

| Where you are | Editor | Notes |
|---|---|---|
| **Orca** | Orca's built-in Excalidraw editor | Best experience: the agent's writes merge into your open canvas live. Turn on *Settings → Editor → Auto Save Files*. |
| **VS Code, Cursor, Windsurf, Antigravity** | The [Excalidraw extension](https://marketplace.visualstudio.com/items?itemName=pomdtr.excalidraw-editor) (`pomdtr.excalidraw-editor`, also on Open VSX) | Turn on auto save. If the extension isn't installed, the agent offers to install it and uses the browser editor in the meantime. |
| **Anywhere else**: terminal agents, other IDEs, no extension | **Built-in browser editor** (`blueprint.py serve`) | A local page with the real Excalidraw editor. It autosaves to the file and shows the agent's changes within a second. It opens in your default browser; you can also paste the URL into your IDE's built-in browser. |

You can also open the file on excalidraw.com in Chrome or Edge (*Open*, then *Save* back to the same file). That page doesn't pick up the agent's changes on its own, though, so you'd have to re-open the file every turn. Use the built-in browser editor instead.

## Running a session

Ask for it in your own words:

> Grill me on this design with a blueprint: a parallel saturator with a tone stage and auto gain.

> Let's whiteboard the signal flow for the new reverb in Excalidraw. Use docs/blueprints/reverb.excalidraw.

> /grill-with-blueprints the plugin UI layout

To continue an earlier blueprint, give the agent its path. It reads the drawing, catches up on anything you changed since, and carries on.

## Answering on the canvas

Everything you do on the canvas counts as input. Saved edits are picked up at the start of the agent's next turn:

| You do | The agent takes it as |
|---|---|
| Write text next to a box | A comment on that box |
| Write text next to a question card or its `Q` marker | Your answer to that question |
| Move, delete or recolour a block | A design change. It asks only if the intent is unclear. |
| Draw or reroute an arrow | A change to the flow |
| Sketch freehand | A sketch. It renders the area and looks at it before interpreting. |
| Edit a label | A rename or correction |

Once the agent has folded one of your comments into the drawing, it deletes the comment and tells you what it became. Shapes and notes you made are never moved or deleted without your say-so.

## What you end up with

A single `.excalidraw` file that reads like a technical poster:

- a title, a one-line summary of the idea, a colour legend and a reading order
- numbered frames, one idea each, named after the decision ("3 · Feedback — low-pass inside the loop, capped at 95%")
- "Why …" notes beside the decisions a future reader would question
- a Questions frame recording every question, resolved or parked, with the decision taken

Commit it next to the code. It's a good input for a build plan. The agent offers to write one when the session ends but won't start until you ask.

The agent also keeps a snapshot of the drawing in a `.blueprint/` folder next to it, so it can tell what you changed. Add `.blueprint/` to your `.gitignore`.

## The helper script

`scripts/blueprint.py` is a single Python file with no dependencies. The agent drives it; you rarely need to, but it's useful to know what it does:

| Command | What it does |
|---|---|
| `editors FILE` | Detects your environment and prints the best live editor, with the command to open it |
| `serve FILE` | Runs the built-in browser editor on `127.0.0.1` |
| `init FILE --title …` | Creates a drawing, or adopts an existing one |
| `status FILE` | A readable outline of the drawing, frame by frame |
| `diff FILE` | What you changed since the agent last wrote |
| `ack FILE` | Marks your changes as read |
| `apply FILE ops.json` | Draws or updates elements. Refuses to run until your latest changes have been read. |
| `render FILE out.png` | A preview image the agent uses to check its layout |

The ops format is documented in [references/ops.md](references/ops.md). Layout conventions are in [references/canvas.md](references/canvas.md), and the audio/DSP question bank is in [references/audio.md](references/audio.md).

## Troubleshooting

**"I left comments but the agent says nothing changed."** Your editor hasn't saved to disk. In Orca or VS Code, turn on auto save or press Cmd/Ctrl+S. In the built-in browser editor, check that the badge in the bottom-right corner says *saved* or *live*.

**The browser editor shows "server not reachable".** The `serve` process stopped. Ask the agent to start it again; the drawing on disk is unaffected.

**The browser editor stays blank.** It loads Excalidraw from a CDN, so it needs internet access. Use Orca or the VS Code extension when offline.

**The agent's changes don't appear in VS Code.** Click into the tab, or close and reopen it. If it still lags, use the built-in browser editor, which polls the file every second.

**Two editors open on the same file.** Each merges per element, but keep one open at a time to avoid confusion.

## Privacy and network

- The browser editor listens on `127.0.0.1` only and accepts saves only from its own page.
- The page loads Excalidraw and React from public CDNs (unpkg.com, esm.sh). Your drawing is never uploaded; it moves only between your browser and the local server.
- Nothing else leaves your machine except what your agent itself sends to its model provider.
