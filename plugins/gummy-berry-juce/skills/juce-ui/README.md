# juce-ui

Building plugin UIs as web pages (HTML, CSS and JavaScript) hosted inside JUCE 9.

## What it covers

- **WebView first:** UIs run in `juce::WebBrowserComponent`. Native JUCE Components are the exception (heavy OpenGL visualisers, very small plugins) and need a reason.
- **Layout:** one `ui/` folder with `index.html`, `css/` and `js/`, bundled by esbuild and served from BinaryData in release builds or from disk during development (the `GB_UI_DIR` flag gives hot reload).
- **The JS library:** JUCE 9's `@juce-framework/webview` npm package, pinned to the version the JUCE backend expects and bumped together with JUCE.
- **The parameter bridge:** every control binds to a parameter id from `docs/contracts/parameters.md` through JUCE's relay classes (`WebSliderRelay` and friends). No orphan controls, no unbound parameters, and no hand-rolled `evaluateJavascript` plumbing where a relay exists.
- **Meters and analysers:** the audio thread writes to an atomic or FIFO, and a 30 to 60 Hz message-thread timer sends one batched event to the page. The audio thread never sends events itself.
- **Design:** reuse the shared component library if the project has one, and match the project's design files rather than inventing a look. Test in Standalone first, then in a real host.

## When it loads

When the agent builds or changes any plugin UI.

## Relies on

- The `ui/` scaffold in the [project template](../../template/)
- `docs/contracts/parameters.md` and the UI section of `architecture.md` from [plugin-planning](../plugin-planning/)
- The [rt-safety](../rt-safety/) skill

## Part of gummy-berry-juce

This skill ships with the [gummy-berry-juce](../../README.md) plugin and links to its shared files, so install the whole plugin rather than copying this folder on its own:

```
/plugin marketplace add nate-raubenheimer/marula-skills
/plugin install gummy-berry-juce@marula-skills
```

The agent's instructions are in [SKILL.md](SKILL.md).
