---
name: juce-ui
description: WebView-first UI development for JUCE 9 plugins — WebBrowserComponent hosting, the @juce-framework/webview parameter bridge, resource embedding, meter polling, and component-library conventions. Load when building or modifying any plugin UI.
---

# JUCE UI — WebView first

UIs are HTML/CSS/JS hosted in `juce::WebBrowserComponent`. Native Components are the exception (heavy OpenGL visualisers, minimal-footprint plugins) and need a stated reason.

## How the template wires it

```text
ui/
├── index.html          single page
├── css/main.css        styles
├── js/main.js          controls and bindings
├── build.mjs           esbuild → dist/main.{js,css}
└── package.json        @juce-framework/webview + esbuild
```

- The editor builds `WebBrowserComponent::Options` with native integration on, a resource provider and the relays. The provider serves the embedded `BinaryData` (release) or files from disk when `GB_UI_DIR` is set (dev hot reload; run `npm run watch` in `ui/`).
- CMake runs the esbuild bundle at configure time and again at build time when UI sources change. The bundle is embedded with `juce_add_binary_data`.
- JS talks to C++ through **`@juce-framework/webview`** (JUCE 9's npm package; it replaced copying `index.js` out of the JUCE tree). Its version must match the JUCE backend, so it's pinned exactly; bump it together with JUCE.

## Parameter bridge rules

- Every control binds to the parameter ID whose `control` column names it in `docs/contracts/parameters.md` through JUCE's relays: `WebSliderRelay`/`WebToggleButtonRelay`/`WebComboBoxRelay` with the matching `Web…ParameterAttachment` in C++, and `getSliderState`/`getToggleState`/`getComboBoxState` in JS.
- Before finishing, check the mapping both ways: no orphan controls, no unbound parameters (unless the contract marks them internal).
- Don't build ad-hoc `evaluateJavascript` plumbing where a relay exists. Custom traffic (preset lists, file drops) uses events (`emitEventIfBrowserIsVisible`) or native functions (`getNativeFunction`), each documented.
- In the editor, declare relays and attachments **before** the `WebBrowserComponent` member; its constructor reads them.

## Data to the UI (meters, analysers)

Audio thread → atomic or FIFO → message-thread `juce::Timer` (30–60 Hz) → one batched event to the WebView. Never per-sample events, never emitted from the audio thread.

## Conventions

- If the project names a shared UI component library (in AGENTS.md), reuse its controls and CSS first, and contribute generally useful controls back.
- The design source of truth is the UI section of `docs/contracts/architecture.md` and the wireframe it links (blueprint or mockups). Match it rather than freelancing.
- Test in Standalone first, then in a real host: WebView sizing and keyboard focus behave differently when hosted.

## Native path

When justified: Component + LookAndFeel, `SliderAttachment` and friends for parameters, and no work in `paint()` beyond drawing.
