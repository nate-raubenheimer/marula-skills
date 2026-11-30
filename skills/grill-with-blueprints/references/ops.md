# blueprint.py ops

`apply FILE ops.json` takes a JSON list of ops (or `-` to read stdin). Ops run in order, so an arrow can point at a box created earlier in the same list.

## Common fields

| field | meaning |
|---|---|
| `key` | Stable identity. The same key updates the element in place. Use dotted names scoped by frame: `f2.detector`, `f3.why-parallel`. |
| `in` | Frame key. `x`/`y` are then relative to the frame's top-left corner, and the element belongs to the frame (it moves with it). |
| `x`, `y`, `w`, `h` | Position and size in canvas pixels. Height is usually computed from the text. |
| `color` | `teal`, `amber`, `violet`, `green`, `red`, `blue`, `pink`, `grey`, `ink`, or a `#hex` stroke. |

## Ops

```jsonc
// Title block above the drawing. read_order is a one-line reading guide once there are several frames.
{"op":"title","title":"Stereo delay — signal flow, DSP & UX","subtitle":"Repeats that darken as they fade","read_order":"Read: 1 flow → 2 delay line → 3 feedback → …"}

// Legend: a colour chip, or a line sample when the colour is "audio", "<color>-arrow" or "<color>-dashed".
{"op":"legend","items":[["teal","Delay / filter"],["amber","Drive / tone"],["audio","audio signal"],["violet-dashed","control / sidechain"]]}

// Frame: a titled region. Moving a frame (new x/y) moves everything in it.
{"op":"frame","key":"f2","name":"2 · Feedback loop — low-pass inside","x":0,"y":1040,"w":1900,"h":960}

// Box: rectangle (default), ellipse or diamond, with a centred label. light:true uses the pale fill.
{"op":"box","key":"f2.det","in":"f2","x":400,"y":200,"w":200,"text":"Detector\npeak / RMS","color":"violet"}
{"op":"box","key":"f1.in","in":"f1","x":40,"y":220,"w":110,"text":"IN","color":"green","shape":"ellipse"}
// optional: "shape":"diamond", "dashed":true, "size":18, "font":"hand|sans|mono", "roughness":0

// Arrow bound to two elements (keys, or raw ids for user-made elements). It re-routes when either end moves.
{"op":"arrow","key":"f2.a3","from":"f2.det","to":"f2.gc"}
{"op":"arrow","key":"f1.dry","from":"f1.trim","to":"f1.mix","via":[[310,120],[1130,120]],"label":"dry path, latency-compensated"}
{"op":"arrow","key":"f2.sc","from":"f2.sc-src","to":"f2.det","dashed":true,"color":"violet","label":"sidechain"}
// via points are relative to the start element's frame. "both":true puts heads on both ends; "plain":true removes them.

// Free line or unbound arrow, frame-relative points. Use for dividers, axes and brackets.
{"op":"line","key":"f6.axis","in":"f6","points":[[40,600],[1800,600]],"color":"grey","dashed":true}

// Plain text, wrapped when w is given.
{"op":"text","key":"f6.cap","in":"f6","x":40,"y":620,"text":"20   50   100   200   500   1k","size":14,"font":"mono","color":"grey"}

// Note: tinted card with a title and body, grouped. Use it for rationale ("Why …"), caveats and decisions.
{"op":"note","key":"f2.why","in":"f2","x":1300,"y":80,"w":560,"title":"Why the filter sits in the loop","body":"Each repeat passes through it once more …","color":"grey"}

// Question card in the auto-laid-out Questions frame, plus a red "Q3" marker on the element it's about.
{"op":"question","n":3,"title":"Where does tone sit?","body":"Before drive shapes what saturates …","rec":"After drive.","near":"f1.tone"}
// Resolve or park it later. The marker disappears and the card turns green or grey and drops down the list.
{"op":"question","n":3,"status":"resolved","title":"Where does tone sit?","decision":"Before drive (Pultec-into-tape feel)."}

// Update fields of any element: x/y (frame-relative), w, h, text, color, light, dashed, size, font,
// name (frames only), label (arrows only; "" removes it). Any other field is refused, not ignored:
// to change something else (an arrow's ends or via points), re-send the element's own op with the same key.
{"op":"update","key":"f1.tone","x":480}
{"op":"update","key":"f1.dry","label":"dry path, latency-compensated"}
{"op":"update","id":"<user element id>","color":"green"}

// Delete by key or raw id. Absorbed user comments are deleted by id (diff prints it).
{"op":"delete","id":"userComment1"}
{"op":"delete","key":"f9","with_children":true}
```

## Notes

- Text sizes are estimates. Excalidraw re-measures bound labels when it opens the file, so leave some slack in box widths.
- Arrows route straight when the two shapes overlap horizontally or vertically. Otherwise they run on a diagonal from edge to edge. Use `via` for a clean orthogonal path around other boxes.
- `render` is a quick SVG→PNG preview (shapes, text, arrows; no hand-drawn wobble). For an exact picture inside Orca, `orca plugin shot stablyai.orca-excalidraw --editor FILE --out shot.png` renders the real editor.
