---
name: grill-with-blueprints
description: A relentless interview that sharpens a plan or design on a shared Excalidraw canvas. The agent draws the blueprint (signal flow, architecture, UI wireframe), puts each round of questions on the canvas, and reads the user's answers, comments and sketches back from the file. Use when the user wants to grill, whiteboard or stress-test a design visually, mentions Excalidraw or a blueprint, or is designing signal flow, DSP or plugin UI.
---

# Grill with blueprints

Interview the user relentlessly about a plan or design until you share an understanding of it. Do it on a **shared Excalidraw drawing**, the **blueprint**, which both of you edit. You draw the design as it firms up and pin each question to the part it is about. The user answers in chat or right on the canvas: a note beside a box, a moved block, a new arrow, a crossed-out idea. When the session ends, the blueprint is the deliverable. It shows the whole design and every decision, readable without the chat.

This adapts Matt Pocock's `grill-with-docs` (the grilling loop plus living docs). The canvas replaces the ADR and glossary files, because some designs are easier to argue about as a picture: signal flow, routing, gain staging, UI layout.

## The tool

`scripts/blueprint.py` (Python 3.9+, stdlib only) does all reading and writing. Don't hand-edit the JSON and don't dump it into context. Drawings get large, and a hand edit that breaks element ids or versions breaks the live merge in the editor.

```
B=<this skill's dir>/scripts/blueprint.py
python3 $B init   FILE --title "…" [--subtitle "…"]   # create, or adopt an existing drawing
python3 $B status FILE [--frame KEY]                  # outline by frame: every element, its key, its text
python3 $B diff   FILE                                # what the user changed since you last wrote/acked
python3 $B ack    FILE                                # mark the user's changes as seen
python3 $B apply  FILE ops.json|- [--ack]             # draw: upsert elements by stable key
python3 $B render FILE OUT.png [--frame KEY]          # preview PNG; Read it to see your work
```

Every element you make has a stable **key** (`f2.detector`, `q4`). Re-sending an op with the same key updates that element in place, so its id survives and the user's editor merges it cleanly. Elements without a key were made by the user. The op reference is in [references/ops.md](references/ops.md).

`apply` refuses to write while the file holds user changes you haven't seen. That is deliberate: run `diff`, take the changes into account, then `apply --ack`.

## Setup

1. **Find or create the file.** Use the drawing the user names. Otherwise propose `docs/blueprints/<topic>.excalidraw` (or the repo's existing research/design folder) and `init` it. An existing drawing is adopted as-is. Run `status` to read it, then `ack`.
2. **Get it open in a live editor.** Tell the user how, once:
   - **Orca** (best): open the file; it opens in the Excalidraw editor. Turn on *Settings → Editor → Auto Save Files*. Without it, the user's edits stay in the tab and never reach the disk. Your writes show up on their canvas live and merge with unsaved edits element by element.
   - **VS Code / Cursor**: the Excalidraw extension (`pomdtr.excalidraw-editor`) edits the file in place and reloads on change.
   - **Browser**: excalidraw.com in Chrome or Edge → *Open* the file → *Save* (Cmd+S) writes back to the same file. The page does not reload your changes on its own, so the user re-opens the file after each of your turns. It works, but it's the clunky option.
3. **Lay out the scaffold** in one `apply`: a `title` (with a read-order line once there are several frames), a `legend` of what each colour and line style means, and frame 1 holding your first sketch of the design as you currently understand it. A first draft drawn from the user's brief, even a wrong one, gets better answers than a blank canvas. Layout conventions are in [references/canvas.md](references/canvas.md).
4. For audio, DSP or plugin work, read [references/audio.md](references/audio.md) too. It lists what to draw and the questions that matter.

## The loop

Treat the design as a **design tree**: every decision branches into the decisions that hang off it. The **frontier** is every open decision whose prerequisites are already settled, the questions you can ask now without guessing at answers you haven't heard yet. Work in **rounds**.

**Each round:**

1. **Sync first.** Run `diff` before anything else, every turn. Treat what comes back as the user's answers:
   - New text near an element is a comment on that element. Near a question card or its marker, it is the answer to that question.
   - A moved, deleted, recoloured or re-wired element is a design change. Treat it as a decision, and ask only if it is ambiguous.
   - Freehand strokes and loose shapes are sketches. Render the area and look at it before you interpret it.
   - If the user says they left comments but `diff` shows nothing, the editor hasn't saved. Say so and point them at Auto Save or Cmd+S. Don't guess.
2. **Fold decisions into the drawing.** Redraw what was decided so the drawing shows the design as it now stands. Mark the question `resolved` (or `parked`) with a one-line `decision`. Once a user comment has been absorbed into the drawing, `delete` it by id so the canvas doesn't fill up with stale notes. Tell the user which comments you removed and what each became. When a decision has a reason a future reader would ask about, add a "Why …" note beside it.
3. **Recompute the frontier and ask it.** Put every frontier question on the canvas as a `question` op with `near` pointing at the element it is about. Then ask the same round in chat:

   ```
   ❓ **Q3** - **<title>** (on canvas: near <element>): <question, options, trade-offs>

   ➡️ <your recommended answer>
   ```

   Number questions across the whole session; never reuse a number. Word each one so "yes" accepts your recommendation. A question that depends on another question still open this round belongs to a later round.
4. **Look before you hand over.** `render` the frames you touched and Read the PNG. Fix any overlaps, clipped text, arrows crossing boxes, or cards hiding the drawing. Then hand the turn to the user and wait.

**Facts are your job, decisions are the user's.** When a question hinges on a fact you can look up (the codebase, a datasheet, how a host handles latency, what a library supports), find it yourself, using a subagent if it's a long search, and don't block the rest of the round on it. Put each decision to the user and wait. Never settle one silently on the canvas.

**Push back.** Grilling isn't stenography. When an idea has a flaw (phase cancellation, a latency mismatch, a control nobody will understand, a CPU budget it can't meet), raise it as a question card with the scenario that breaks it. Then draw the fix the user picks.

## Ending

The session is done when the frontier is empty: every branch visited, nothing silently assumed, and no `open` question cards left. Then:

1. Do a final pass. Remove absorbed comments and update the read-order line. Make sure every frame says what was decided and every parked item is labelled as parked. `render` the whole drawing and check it.
2. Summarise the design and its decisions in chat, and ask the user to confirm you've reached a shared understanding. Don't act on the design until they do.
3. Offer the next step without starting it, for example a build plan or tickets drawn from the blueprint.

## Rules

- `diff` at the start of every turn, before anything else. Never write over changes you haven't read.
- Edit through `apply` only, and keep keys stable. To change an element, re-send its key; don't delete and recreate it.
- Never delete or move a user's element unless they asked, or you've absorbed it and you say so.
- Keep the canvas legible over clever. One idea per frame, consistent colours, audio left to right.
- The `.blueprint/` folder next to the drawing holds your last-seen snapshot. Suggest adding `.blueprint/` to `.gitignore`.
