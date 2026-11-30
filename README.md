# Marula Skills

Agent skills from [Marula Music](https://github.com/nate-raubenheimer), built while designing audio plugins with Claude Code. They work in any agent that reads `SKILL.md` skills.

| Skill | What it does |
|---|---|
| [grill-with-blueprints](skills/grill-with-blueprints/SKILL.md) | A relentless design interview held on a shared Excalidraw canvas. The agent draws the blueprint, pins each round of questions to the part it's about, and reads your answers, comments and sketches back from the drawing. |

More skills will follow.

## grill-with-blueprints

Some designs are easier to argue about as a picture: signal flow, routing, gain staging, plugin UI. This skill takes the idea behind Matt Pocock's [`grill-with-docs`](https://github.com/mattpocock/skills) (the agent grills you on a plan, one round of questions at a time, and writes the docs as decisions land) and moves it onto a canvas you both edit.

![Demo blueprint](skills/grill-with-blueprints/examples/saturator-demo.png)

A session goes like this:

1. The agent drafts the design as it understands it, in an `.excalidraw` file you have open in a live editor.
2. Each round, it puts the open questions on the canvas as numbered cards, each with a recommended answer. A red marker sits on the block each question is about. The same round appears in chat.
3. You answer in chat, or on the canvas: write a note beside a box, move a block, add an arrow, cross something out.
4. Next turn, the agent diffs the file, treats your edits as answers, redraws the design, turns settled cards green, and asks the next round.
5. When no questions are left, the blueprint is the deliverable. It shows the whole design and every decision, and it reads without the chat.

The helper script `scripts/blueprint.py` (Python 3.9+, stdlib only) handles the file. It gives the agent a readable outline of large drawings, diffs your edits since its last turn, and refuses to write until it has read them. It patches elements by stable key, so a live editor merges the changes cleanly, and it renders a PNG preview so the agent can check its own layout.

### Editors

- **Orca**: the [Excalidraw plugin](https://github.com/stablyai/orca-plugins/tree/main/plugins/excalidraw) opens `.excalidraw` files and merges the agent's writes live. Turn on *Settings → Editor → Auto Save Files* so your edits reach the disk.
- **VS Code / Cursor**: the [Excalidraw extension](https://marketplace.visualstudio.com/items?itemName=pomdtr.excalidraw-editor).
- **Browser**: excalidraw.com in Chrome or Edge. *Open* the file and *Save* back to it. Re-open the file after each of the agent's turns.

## Install

**Claude Code plugin**

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install marula-skills@marula-skills
```

**Manual**: copy `skills/grill-with-blueprints` into `~/.claude/skills/` (or your agent's skills folder).

Then ask for it: "grill me on this design with a blueprint", or `/grill-with-blueprints`.

## Credits

The grilling loop (design tree, frontier, rounds of questions with recommended answers) comes from Matt Pocock's [skills](https://github.com/mattpocock/skills), MIT licensed.

## License

[MIT](LICENSE)
