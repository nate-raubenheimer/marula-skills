# Real-time rules

> "If you don't know how long it will take, don't do it." (Ross Bencina)

The audio callback has a hard deadline every few milliseconds. Miss it once and the user hears a glitch.

## Which thread am I on?

Decide before writing any code. Anything reachable from `processBlock` is audio-thread code, and its whole call graph inherits these rules.

| Thread | Entry points | Rules |
|---|---|---|
| **Audio** | `processBlock` and everything it calls; `APVTS::Listener::parameterChanged` may fire here | Everything below |
| **Message** | Component callbacks, timers, `get/setStateInformation`, WebView bridge handlers | May allocate and lock, never blocks audio; talks to audio only through atomics and FIFOs |
| **Background** | `juce::Thread`, `ThreadPool`, async loaders | Anything internally; hands results to audio by atomic pointer exchange |

## Never on the audio thread

1. **Allocation or deallocation**, including hidden allocation: `juce::String` construction or concatenation, container growth (`push_back`, `resize`, `insert`, map `operator[]`), `std::function` construction or assignment, `juce::ValueTree` operations, the last `std::shared_ptr` release.
2. **Locks**: `std::mutex`, `CriticalSection`, `ScopedLock`, condition variables, semaphores. A try-lock is allowed only as "try and skip" (fail → use the last known state).
3. **I/O**: files, network, MIDI device queries, `DBG`, `Logger`, `std::cout`.
4. **Unbounded system calls**: sleeping, thread creation, Objective-C messaging.
5. **Exceptions** crossing the callback; use `jassert` for invariants.
6. **Third-party code** you haven't checked against all of the above.

`scripts/rt-check.py` (pre-commit) and the plugin's edit hook scan realtime function bodies for these. A match isn't automatically a violation (comments, dead paths), but it blocks until someone states why it's safe. The scanner can't see indirect allocation, lock inversion or wrong memory ordering; that's the code-reviewer's job.

## Approved patterns

**Top of every `processBlock`:** `juce::ScopedNoDenormals`, then clear output channels beyond the input count. Never assume block size (0, 1 or huge) or channel count.

**Parameters.** One `AudioProcessorValueTreeState`, versioned IDs (`juce::ParameterID { "gain", 1 }`; AU needs the version hints once parameters are added later). Cache `getRawParameterValue` pointers in the constructor and `load()` once per block. Smooth every audible parameter with `juce::SmoothedValue` and reset the smoothers in `prepareToPlay`. `parameterChanged` may fire on any thread: set an atomic flag and do the work elsewhere. State save and load (`copyState`/`replaceState`) lock, so they run on the message thread only.

**Audio → UI (meters, analysers).** The audio thread writes a `std::atomic` (with `static_assert (std::atomic<T>::is_always_lock_free)`) or a single-producer FIFO. The UI polls on a `juce::Timer` at 30–60 Hz. Never `MessageManager::callAsync`, change messages or any other push from the audio thread.

**UI or background → audio (events, streams).** A single-producer, single-consumer FIFO (`juce::AbstractFifo`, chowdsp, `moodycamel::ReaderWriterQueue`) with fixed capacity allocated in `prepareToPlay`.

**Big objects (IRs, wavetables, samples).** Build on a background thread, publish with an atomic pointer exchange, and destroy the old object off the audio thread (release pool). Prefer farbot's `RealtimeObject` or crill over hand-rolled versions.

**`prepareToPlay`.** All allocation happens here, sized for `maximumExpectedSamplesPerBlock`. Handle sample-rate changes here. Report latency with `setLatencySamples()` whenever oversampling or lookahead adds any.

## Checking

- The edit hook and pre-commit scan run on every change.
- The code-reviewer agent walks the audio call graph of every diff that touches it.
- For extra assurance, run a RealtimeSanitizer build (`-fsanitize=realtime`, Homebrew LLVM 20+, `[[clang::nonblocking]]` on `processBlock`) and a ThreadSanitizer build locally. Neither is in the template's CI yet.
