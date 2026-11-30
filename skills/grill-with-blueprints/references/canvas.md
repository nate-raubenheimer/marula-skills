# Canvas conventions

A good blueprint reads like a technical poster. Someone who missed the session can follow it from top to bottom and understand both the design and why it is that way. These conventions come from a real session: a hybrid serial/parallel dynamic EQ blueprint with 11 frames and about 550 elements, grilled over an afternoon.

## Layout

- **Title block** across the top: the name, then a one-line subtitle stating the core idea ("One curve, three jobs: frequency · dynamics · density"). Under that, the **legend**, then a **read-order** line ("Read: 1 flow → 2 serial → 3 parallel → 4 dynamics → … ") once there are more than three frames.
- **Numbered frames**, one idea each, named `N · Topic — the decision in a few words` (for example "5 · Order — fixed at Cut → Colour for v1"). Frame 1 is always the top-level picture. Deeper frames zoom into one block of it. The name carries the conclusion, so the frame titles alone tell the story.
- **Grid**: two columns work well. Big diagrams (about 1900 wide) go in the left column, rationale, trade-offs and push-back (about 1500 wide) on the right, with a gap of about 100 px between frames. Grow downward. The Questions frame sits to the right of everything.
- **Inside a frame**: the diagram goes on top. Below it, or beside it, goes a row of 2–4 notes: *Why …*, *Behaviour*, *Caveats*, *Controls*.

## Colour has meaning

Pick colours per project, say what each means in the legend, and stick to it. A typical audio set:

| colour | use |
|---|---|
| teal | one processing family (e.g. serial / surgical) |
| amber | the other family (e.g. parallel / colour) |
| violet | dynamics, detectors, control and sidechain |
| green | utility and I/O: in, out, trim, meters, mix |
| grey | notes, rationale, dry paths |
| red | risk, push-back, open questions |

Solid black arrows carry audio. Dashed coloured arrows carry control or sidechain signals. A dashed box means optional, or parked for later.

## Showing decisions

- Before a decision, draw the competing options side by side (A / B / C) with their consequences, so the user can point at one.
- After a decision, redraw the frame showing only the choice. Rename the frame to state it, and keep a short **"Decided: …"** or **"Why fix it"** note so the trade-off isn't lost.
- Label deferred ideas **"Parked for later"**. Don't delete them: parking was a decision too.
- A **Push-back** frame works well for the design's weak spots. Number the cards, and turn each one from "N · Open: …" into "N · Resolved: …" as it is settled. Question cards do this for you automatically.

## Kinds of frame worth drawing

- Top-level signal flow or architecture
- Zoom-ins on each block: what happens inside one band, one voice, one module
- The maths or the model, when it decides the design (a transfer function, a state machine)
- Behaviour over time or level: the same thing drawn at quiet, threshold and loud
- A UI wireframe: the window, its regions, what is always visible versus one click deeper
- A cheat-sheet of the decisions plus a build order, at the end

## Hygiene

- Keep text short. A box label is a name plus at most two short lines. Prose goes in notes.
- Leave whitespace. Cramped frames are hard to comment on, and the user needs room to write.
- Render after every round and check for overlaps before handing over.
