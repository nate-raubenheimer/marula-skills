# Audio, DSP and plugin blueprints

Use this for signal flow, effect and instrument plugins, DSP algorithms and plugin UI. It lists what to draw and which branches of the design tree to grill. Don't ask all of these. Ask the ones the design actually depends on, in the order the frontier allows.

## Drawing signal flow

- Audio flows **left to right**: `IN` (ellipse) on the left, `OUT` (ellipse) on the right. Sums and splits are diamonds (`Σ`, `split`).
- Draw the **dry path** whenever anything runs in parallel, and label it with how it is aligned ("latency-compensated").
- **Control and sidechain** signals are dashed and coloured, and they enter the block they modulate from below.
- **Stereo and M/S**: draw the encode and decode stages explicitly, with the per-channel chain between them.
- Inside a block, use DSP notation when it helps: `x[n] → … → y[n]`, `1 + g·BP(s)`, `Δg(t)`. Put the plain-language meaning in a note beside it.
- Pin fixed-position stages with a label ("HP pinned first") so their order reads as a decision.

## Branches to grill: signal and DSP

- **Topology and order**: serial or parallel, fixed or user-switchable order, and which stages are pinned. Order only matters around nonlinear and time-varying stages, since linear filters commute. Say so when it cuts the question down.
- **Gain staging**: where input trim sits, what "drive" is calibrated to, auto-gain or level matching, headroom for boosts, and the output safety clip.
- **Latency and alignment**: oversampling filters, look-ahead and linear-phase modes all add delay. Every parallel branch and the dry path must arrive sample-aligned, or the blend combs. Ask whether latency is reported to the host, and what happens when it changes.
- **Phase**: minimum or linear phase, and pre-ringing. Matched or de-cramped filters near Nyquist.
- **Nonlinearity**: which waveshaper, oversampling factor versus ADAA, aliasing targets, and where the anti-alias filters sit.
- **Dynamics**: detector type (peak or RMS, in what domain), sidechain source and filtering, ballistics, knee, range, linked or per-band, and look-ahead.
- **Modulation and smoothing**: which parameters may change at audio rate, how coefficients are smoothed or recomputed (and every how many samples), and which filter structure stays stable under modulation (TPT/SVF rather than swapping biquad coefficients).
- **Sample rate and block size**: behaviour at 44.1 to 192 kHz, variable block sizes, and offline rendering.
- **Stereo**: mono, stereo or M/S. Mono-compatibility checks. What happens to a mono input.
- **CPU budget**: per instance, worst case, and in which mode.
- **Edge cases**: silence and denormals, DC, a full-scale square wave, bypass and tail behaviour, and automation jumps.

## Branches to grill: product and UX

- **Controls**: what is always visible versus one click deeper, macros that move many parameters, and parameter ranges, units and tapers.
- **Bands and nodes**: how many, how they are added and removed, multi-select and group editing.
- **Visual feedback**: analyser (pre, post, sidechain), the drawn curve versus the live response, gain-reduction display, and meters. Users need to *see* dynamics act.
- **A/B, undo, presets, delta/solo listening, bypass** and its click-free behaviour.
- **Window**: size and resizing, regions, where panels float.
- **Host integration**: formats (CLAP, VST3, AU), sidechain bus, latency reporting, automation names and ranges, and state versioning.

## UI wireframes on the canvas

- Draw the plugin window as a large rectangle at real proportions. Mark regions with dashed boxes: top bar, main graph, side bar, floating panel.
- Use plain grey boxes for controls with short labels (`Freq`, `Gain`, `Q`). Mark knobs as ellipses and toggles as small rectangles. Use the legend colours only where the region's meaning matters (for example, drive versus filtering).
- Annotate interactions in notes beside the wireframe: "drag up to add a boost band", "shift-click to multi-select".
- Questions about UI belong next to the region, with a `near` marker.

## Useful frames for a plugin blueprint

1. Top-level signal flow, with the fixed order stated
2. Zoom-in on each section (one band's chain, the detector, the drive stage)
3. Why the topology works (the maths, in two or three lines)
4. Behaviour across level or time (quiet / threshold / loud)
5. UI wireframe
6. Push-back: the risks and how each was settled
7. A DSP cheat-sheet and the prototype build order
