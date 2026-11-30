---
name: grill-with-blueprints
description: A relentless interview that sharpens a plan or design on a shared Excalidraw canvas. The agent draws the blueprint (signal flow, architecture, UI wireframe), puts each round of questions on the canvas, and reads the user's answers, comments and sketches back from the file. Use when the user wants to grill, whiteboard or stress-test a design visually, mentions Excalidraw or a blueprint, or is designing signal flow, DSP or plugin UI.
---

# Grill with blueprints

Interview the user relentlessly about a plan or design until you share an understanding of it. Do it on a **shared Excalidraw drawing**, the **blueprint**, which both of you edit. You draw the design as it firms up and pin each question to the part it is about. The user answers in chat or right on the canvas: a note beside a box, a moved block, a new arrow, a crossed-out idea. When the session ends, the blueprint is the deliverable. It shows the whole design and every decision, readable without the chat.

This adapts Matt Pocock's `grill-with-docs` (the grilling loop plus living docs). The canvas replaces the ADR and glossary files, because some designs are easier to argue about as a picture: signal flow, routing, gain staging, UI layout.

**Requirements:** you need to be able to run shell commands and read and write files in the user's project, as in any coding agent. Python 3.9+ must be installed (`python3`; on Windows, `python` or `py`). If you can open image files, you can check your own drawing. Without that, rely on `status` and ask the user to look.

## The tool

`scripts/blueprint.py` (stdlib only, next to this file) does all reading and writing. Don't hand-edit the JSON and don't load it into context. Drawings get large, and a hand edit that breaks element ids or versions breaks the live merge in the editor. Below, `B` stands for the absolute path to `scripts/blueprint.py`.

```
python3 B editors FILE                 # which live editor to use here, best first
python3 B serve   FILE                 # built-in browser editor (long-running; start it in the background)
python3 B init    FILE --title "…"     # create, or adopt an existing drawing
python3 B status  FILE [--frame KEY]   # outline by frame: every element, its key, its text
python3 B diff    FILE                 # what the user changed since you last wrote or acked
python3 B ack     FILE                 # mark the user's changes as seen
python3 B apply   FILE ops.json [--ack]   # draw: upsert elements by stable key (ops on stdin: use -)
python3 B render  FILE OUT.png [--frame KEY]   # preview image of your work
```

Every element you make has a stable **key** (`f2.detector`, `q4`). Re-sending an op with the same key updates that element in place, so its id survives and the user's editor merges it cleanly. Elements without a key were made by the user. The op reference is in [references/ops.md](references/ops.md).

`apply` refuses to write (exit code 3) while the file holds user changes you haven't seen. That is deliberate: run `diff`, take the changes into account, then `apply --ack`.

## Setup

1. **Find or create the file.** Use the drawing the user names. Otherwise propose `docs/blueprints/<topic>.excalidraw` (or the repo's existing research/design folder) and `init` it. An existing drawing is adopted as-is. Run `status` to read it, then `ack`.
2. **Get it open in a live editor.** Run `editors FILE` and follow its first suggestion. It detects where you are running:
   - **Orca**: it prints an `orca file open` command that opens the drawing in Orca's Excalidraw editor. Ask the user to turn on *Settings → Editor → Auto Save Files*, or their edits never reach the disk.
   - **VS Code, Cursor, Windsurf, Antigravity** with the Excalidraw extension (`pomdtr.excalidraw-editor`): it prints a command that opens the file. Ask the user to enable auto save. If the extension is missing, it prints the install command. Ask before installing, and use the browser editor meanwhile.
   - **Anything else** (a terminal agent, a chat app with shell access, an IDE without the extension): run `serve FILE` **in the background**. Starting it in the foreground blocks you until it exits. It prints a local URL and opens the user's browser on a live Excalidraw that autosaves to the file and shows your writes within a second. The user can also open that URL in their IDE's built-in browser. It needs internet access to load the editor. If the browser didn't open, give the user the URL.
   - Tell the user in one line where the canvas is and that they can draw or write on it at any time.
3. **Lay out the scaffold** in one `apply`: a `title` (with a read-order line once there are several frames), a `legend` of what each colour and line style means, and frame 1 holding your first sketch of the design as you currently understand it. A first draft drawn from the user's brief, even a wrong one, gets better answers than a blank canvas. Layout conventions are in [references/canvas.md](references/canvas.md).
4. For audio, DSP or plugin work, read [references/audio.md](references/audio.md) too. It lists what to draw and the questions that matter.

## The loop

Treat the design as a **design tree**: every decision branches into the decisions that hang off it. The **frontier** is every open decision whose prerequisites are already settled, the questions you can ask now without guessing at answers you haven't heard yet. Work in **rounds**.

**Each round:**

1. **Sync first.** Run `diff` before anything else, every turn. Treat what comes back as the user's answers:
   - New text near an element is a comment on that element. Near a question card or its `Q` marker, it is the answer to that question.
   - A moved, deleted, recoloured or re-wired element is a design change. Treat it as a decision, and ask only if it is ambiguous.
   - Freehand strokes and loose shapes are sketches. Render the area and look at it before you interpret it.
   - If the user says they left comments but `diff` shows nothing, the editor hasn't saved. Say so and point them at auto save or Cmd/Ctrl+S. Don't guess.
2. **Fold decisions into the drawing.** Redraw what was decided so the drawing shows the design as it now stands. Mark the question `resolved` (or `parked`) with a one-line `decision`. Once a user comment has been absorbed into the drawing, `delete` it by id so the canvas doesn't fill up with stale notes. Tell the user which comments you removed and what each became. When a decision has a reason a future reader would ask about, add a "Why …" note beside it.
3. **Recompute the frontier and ask it.** Put every frontier question on the canvas as a `question` op with `near` pointing at the element it is about. Then ask the same round in chat:

   ```
   ❓ **Q3** - **<title>** (on canvas: near <element>): <question, options, trade-offs>

   ➡️ <your recommended answer>
   ```

   Number questions across the whole session; never reuse a number. Word each one so "yes" accepts your recommendation. A question that depends on another question still open this round belongs to a later round.
4. **Look before you hand over.** `render` the frames you touched and view the PNG. Rendering launches headless Chrome. If your agent runs in a sandbox and `render` says Chrome couldn't start, re-run it with permission to leave the sandbox. Fix any overlaps, clipped text, arrows crossing boxes, or cards hiding the drawing. Then end your turn and wait for the user.

**Facts are your job, decisions are the user's.** When a question hinges on a fact you can look up (the codebase, a datasheet, how a host handles latency, what a library supports), find it yourself. If your environment can run a parallel helper or subagent, use one for long searches. Don't block the rest of the round on it. Put each decision to the user and wait. Never settle one silently on the canvas.

**Push back.** Grilling isn't stenography. When an idea has a flaw (phase cancellation, a latency mismatch, a control nobody will understand, a CPU budget it can't meet), raise it as a question card with the scenario that breaks it. Then draw the fix the user picks.

## Ending

The session is done when the frontier is empty: every branch visited, nothing silently assumed, and no `open` question cards left. Then:

1. Do a final pass. Remove absorbed comments and update the read-order line. Make sure every frame says what was decided and every parked item is labelled as parked. `render` the whole drawing and check it.
2. Summarise the design and its decisions in chat, and ask the user to confirm you've reached a shared understanding. Don't act on the design until they do.
3. Offer the next step without starting it, for example a build plan or tickets drawn from the blueprint.
4. If you started `serve`, stop it when the user is done with the canvas.

## Rules

- `diff` at the start of every turn, before anything else. Never write over changes you haven't read.
- Edit through `apply` only, and keep keys stable. To change an element, re-send its key; don't delete and recreate it.
- Never delete or move a user's element unless they asked, or you've absorbed it and you say so.
- Keep the canvas legible over clever. One idea per frame, consistent colours, audio left to right.
- The `.blueprint/` folder next to the drawing holds your last-seen snapshot. Suggest adding `.blueprint/` to `.gitignore`.
