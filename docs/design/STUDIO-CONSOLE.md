# SoniX.Pro | Studio design

**Design v3.0 · 21 November 2026** · supersedes v2.0 of the same date · TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

This is the design for the whole planned SoniX.Pro window: every approved requirement from R01 to R44 has a place. It keeps the two scenes from v2.0, **Sound** (shape what you hear) and **Routing** (where audio goes and how the app behaves), and adds the R25–R44 controls without adding tabs. v3.0 is a design document only. It changes no engine contract, no sprint order and no row in the plan.

The source of every image is [studio-app.html](studio-app.html), an interactive mock-up. Its review bar switches scene, state (Active, Bypassed, Off, Waiting, Error), theme (dark, light, high contrast) and what is shown: **Full plan**, **Plan tags** (each control labelled with its requirement and sprint) or **Built today** (only what main ships). Faders, knobs and parametric nodes can be dragged, every icon has a tooltip, and **?** opens the shortcut sheet. The v2.0 mock-up [studio.html](studio.html) and its two images stay for history.

| Sound | Routing |
|---|---|
| ![Sound scene](studio-v3-sound.png) | ![Routing scene](studio-v3-routing.png) |
| **Parametric view, spectrum and phase scope** | **Advanced rack and signal chain** |
| ![Parametric](studio-v3-parametric.png) | ![Advanced](studio-v3-advanced.png) |
| **Plan tags: requirement and sprint per control** | **Built today: only what main ships** |
| ![Plan tags](studio-v3-plan-tags.png) | ![Built today](studio-v3-built-today.png) |
| **Light theme, Waiting state** | **High contrast, Bypassed state** |
| ![Light, waiting](studio-v3-light-waiting.png) | ![Contrast, bypassed](studio-v3-contrast-bypassed.png) |

## Planned UI stays marked as planned

The mock-up draws the whole plan so the owner can judge the finished product. The app itself never shows a control before its row lands.

| Tag colour in the mock-up | Meaning | In the app |
|---|---|---|
| Green · Built | Rows merged on main (S05, S06) | Shown |
| Blue · Next | The next steps in the build order (S07, S14, S17, S18) | Hidden until the row merges |
| Violet · Planned | Later steps (S08–S13, S15, S16, S19–S24) | Hidden until the row merges |
| Amber · Investigation | R37 and R39, approved as investigations only | Hidden until a build decision is recorded |

Rule from v2.0, unchanged: a control whose row is not delivered is **hidden, never greyed out**. The **Built today** view of the mock-up is the reference for what the S05/S06 console looks like now.

## How 30 new features fit without clutter

The window keeps three tiers of disclosure. A beginner only ever needs tier 1.

| Tier | Where | What lives there | Reason |
|---|---|---|---|
| 1 · Always visible | Header, the three Sound modules, the Routing modules, status line | Power, preset, bypass, fair compare, A/B, the 10 faders and curve, 5 knobs, master, meters, LUFS, output list | The PRD's main journey (R01–R09) and the readings a listener checks every time |
| 2 · Mode switches inside a module | Small segmented controls in a module header or under a knob | Graphic/Parametric (R41), Low latency/Music (R25), L R/L/R (R14), Tone/Harmonic for Bass and Clarity (R29, R30), Meters/Scope (R42), dBFS/dBTP (R17) | Same place, same control, different method. No new screen to learn. |
| 3 · Advanced rack | One **Advanced** button in Character, opening a drawer over the left column (Alt+A, Esc closes) | Signal chain with per-stage delay (R44), Multiband (R27), De-esser (R31), Soft clip (R36) | Expert tools that change dynamics. Kept one click away so they never crowd the knobs. |

Everything that is about a device, an app or the app's behaviour goes to **Routing**, so Sound stays about sound. Per-output settings (crossfeed R33, ear guard R43, bound preset) are tags on that output's row. Correction (R14, R19, R20, R34) is one module with three sources.

## Principles (unchanged from v2.0)

1. **Icons first, words where they matter.** Every action is an icon with a tooltip; text stays for section, knob, device and app names and for toggle descriptions.
2. **One accent for "live".** Ice blue marks only what is active. Amber means caution, red means clip or error.
3. **Machined, not decorated.** Graphite chassis, recessed modules, knurled knobs, slim fader caps. No glow halos, glass, wood or gradients beyond a light bevel.
4. **Precise numbers.** Tabular monospaced figures, one decimal, signed dB.
5. **Calm by default.** Meters move only while audio plays and the window is visible. Tooltips never cover their control; each has a title, one plain sentence and its key.

## Window frame (both scenes)

| Element | Control | Tooltip | Rows |
|---|---|---|---|
| Wordmark | Logo mark from `docs/images/logo-mark.svg` plus SONIX**PRO** | — | — |
| Scene switch | Segmented, sliders icon + Sound, routing icon + Routing | "Shape the sound" / "Outputs, apps and behaviour" · Ctrl+1 / Ctrl+2 | S05.15 |
| Preset | ‹ › step, name, ice dot when edited, **layers chip** for an active device layer, ▾ opens the preset menu | "Presets" · "Device layer" | S06, R19 |
| Preset menu | Factory (Flat, Music, Speech, Night), Mine, Layers (device and listening), Save as, Import, Export, Browse library | — | S06, R19, R38, R40 |
| A / B | Two slots; edits go to the lit slot | "Slot A" / "Slot B" · A | S07.04 |
| Fair compare | Balance icon, underline bar when on | "Processed and bypassed sound play at the same loudness, so louder never fools your ears." · M | R07, S07.04 |
| Bypass | Waveform with slash | "Hear the original" · B | S05.08 |
| Save | Disk | Ctrl+S | S06 |
| Power | Round key, ice ring when on | Ctrl+E | S05.03 |
| Menu | ⋮ Preferences, Shortcuts, About, Quit | — | S05.09 |
| Status line | LED + state word, output name, sink format and dither (R35), latency and CPU as a button (R44), output policy | "Latency and load" · Ctrl+I | S05.02, R21, R35, R44 |

## Sound scene

Grid: left column (Equalizer 430 px, Character below), right column Output 320 px, full height.

**Equalizer.** Header: Graphic/Parametric (R41), Low latency/Music with its added delay in amber (R25), channel switch L R/L/R (R14), spectrum toggle (R42, off by default; moved here from Preferences), Flat, Undo. Display: 20 Hz–22 kHz by ±12 dB with the RBJ curve the engine applies. In **Graphic**, ten faders sit under their nodes (unchanged from S05). In **Parametric**, nodes are numbered and draggable, scroll changes Q, and a band strip lists up to 16 bands; the selected band shows type, frequency, gain, Q and a **Dynamic** switch (R26). A dynamic band is drawn with a dashed amber ring. The R39 suggestion appears as a dismissible amber-dashed chip in the display, never applied without Preview.

**Character.** Five knobs, 0–10. Under Bass and Clarity a Tone/Harmonic switch (R29, R30). Under Width a correlation bar (R32). Under the others, "neutral at 0". **Advanced** opens the rack.

**Advanced rack.** Signal chain in canonical order (ARCHITECTURE §6.2) with each stage's LED and added delay. Below it three units: Multiband with band count, crossover display, per-band gain-reduction bars and Threshold, Ratio, Attack, Make-up; De-esser with reduction readout, Frequency and Amount; Soft clip with Drive and Mix, off by default.

**Output.** Meters/Scope switch. Meters view: L, R and GR bars (−60 to 0 dBFS, amber above −6, red above −1, 1.5 s hold), master knob, Peak L/R, True peak dBTP (R17), GR (S07.05), Loudness M/S/I with reset (R18), Headroom bar (R17), Ceiling dBFS/dBTP (R17), Steady level switch with target (R28), Ear guard chip for the current output (R43, set in Routing). Scope view: goniometer and correlation meter with the mono-safety note (R42, R32).

## Routing scene

| Module | Contents | Rows |
|---|---|---|
| Output device | Radio rows: type icon, name, format; for Bluetooth the codec and profile (R21). Tags per row: Crossfeed strength for headphones (R33), ear-guard ceiling (R43), bound preset (S06). Follow and Pin in the header. Amber notice when a call drops Bluetooth to a headset profile. Footer explains what happens on disconnect, with Retry. | S05.04, S05.10, S06, R21, R33, R43 |
| Apps | Icon, name, what it is doing, mini meter, rule menu (Global, a preset, Speech, Night, Bypass). + adds a rule for an app not playing. Calls say "microphone untouched". | S11, R13, R38 |
| Correction | Source switch: Model list (OPRA, CC BY-SA 4.0, attributed), AutoEQ file, Impulse (WAV). Left and right preview curves, model, target, filter count, preamp needed (amber), added delay, channel difference and which output it applies to. Import, Preview, Cancel, **Apply** (the only text button). Device-layer chip. | S12, R14, R19, R20, R34 |
| App behaviour | Switches: Keep running when closed (R15), Restore on login (R16), System tray (R22), Global shortcuts (R23), Preset library (R40, no network until on), Calm meters (S08.04). **Evidence** row: Support report (S08.05), Sound card (R24), Measure with a loopback sweep (R24, S23), Chain and load (R44). | R15, R16, R22, R23, R40, S08.04, S08.05, R24, R44 |

Outside the window: the tray menu (R22) mirrors Active state, Turn off, Bypass, Preset, Open window, Quit. The first-run sheet (R40) has three steps: pick output, press Power then B, optionally pick the headphone model.

## States

| State | LED and word | Window | Power |
|---|---|---|---|
| Off | grey · OFF | "ready, press Power to turn on"; meters empty | ring off |
| Starting | ice, pulsing at 2 Hz (static under reduced motion) · STARTING | controls usable, meters empty | ring on |
| Active | ice · ACTIVE | normal | ring on |
| Bypassed | amber · BYPASSED | "original sound, same route"; Bypass lit; meters still read | ring on |
| Waiting | amber · WAITING | Amber banner: "Waiting for UMC22. Playback resumes when it returns. Nothing plays through other outputs." Action: Choose another output | ring on |
| Error | red · ERROR | Red banner: "The audio service stopped. Your apps play normally. SoniX.Pro released its route." Action: Reconnect | ring off |

Control-level states: hover lifts text to `text`; pressed toggles get the accent outline plus a 2 px underline bar; focus is a 2 px ring in `focus` with 2 px offset; disabled controls do not exist (hidden by rule above); edited preset shows the ice dot; clip latches a red CLIP label on the meter until clicked.

## Keyboard map

Single-letter keys work only when focus is not in a text field. On a focused fader or knob, arrows, Page and Home act on that control first.

| Action | Key | Action | Key |
|---|---|---|---|
| Sound / Routing | Ctrl+1 / Ctrl+2 | Graphic or parametric EQ | V |
| Power | Ctrl+E | Advanced rack | Alt+A |
| Hear the original | B | Phase scope | S |
| Fair compare | M | Speak meters | Ctrl+L |
| Swap A and B | A | Latency and load | Ctrl+I |
| Copy A to B | Ctrl+Shift+C | Step a fader or knob | ↑ ↓ (0.5 dB or 0.5 step) |
| Previous / next preset | Alt+← / Alt+→ | Fine step | Shift+↑ ↓ (0.1) |
| Save / Save as | Ctrl+S / Ctrl+Shift+S | ±3 dB | Page Up / Page Down |
| Undo / Redo | Ctrl+Z / Ctrl+Shift+Z | Reset control | Home or double-click |
| Flat EQ | Ctrl+0 | Preferences | Ctrl+, |
| Shortcuts | ? | Close, cancel | Esc |
| Quit | Ctrl+Q | Next control | Tab |

Global shortcuts (R23) are a separate, opt-in set bound through the portal: enable, bypass and next preset.

## Accessibility

| Area | Requirement |
|---|---|
| Names | Every icon button's accessible name equals its tooltip title plus state, for example "Fair compare, on". |
| Ranges | Faders, knobs and parametric nodes are `GtkAccessibleRange` sliders with spoken value text: "plus 4.0 decibels", "Dynamics 7.9 of 10", "Band 3, peak, 900 hertz, minus 1.5 decibels, Q 1.8". |
| Parametric without a mouse | Tab selects a band; arrows move frequency and gain, Shift for fine steps, Alt+arrows change Q, Delete removes it (R41 acceptance). |
| Order | Tab follows reading order: header, then module by module, left to right and top to bottom. The rack traps focus while open and returns it to the Advanced button. |
| Colour | Every state also has a shape or word: underline bar, pin glyph, CLIP label, dashed ring for dynamic bands, warning icon, LED plus state word. |
| Contrast | Text and icons 4.5:1 in dark and light, 7:1 under high contrast (S08.08). |
| Motion | Reduced motion removes the scene cross-fade and drops meters, spectrum and scope to 4 Hz numbers or a still frame (S08.04). Hidden analysers cost nothing (R42). |
| Scaling | Default 1280 × 776, minimum 960 × 600. Below 1100 px Output moves under Character and the scene scrolls as a whole; at 200 % on 1366 × 768 nothing clips (S08.03). |
| Screen reader | Ctrl+L speaks L, R and short-term loudness. Banners use a polite live region. |

## Design tokens

Colours are named variables in one window-scoped CSS provider (`sonix/theme.py`), with dark, light and high-contrast blocks. v3.0 adds the five tokens marked **new**; the rest already exist.

| Token | Dark | Light | Contrast | Use |
|---|---|---|---|---|
| chassis | #0d0f11 | #e4e7ea | #000000 | Window |
| module | #121518 | #f3f5f7 | #000000 | Module panels |
| well | #0a0c0e | #ffffff | #000000 | Displays, inputs |
| line | #1d2125 | #cdd2d7 | #ffffff | Borders |
| raise **new** | #1b1e22 | #e9ecef | #000000 | Buttons |
| raise2 **new** | #24282d | #ffffff | #111111 | Pressed segment, knob body |
| text | #e6e8eb | #15181b | #ffffff | Values, names |
| dim | #8d939b | #4d545c | #ffffff | Labels |
| faint | #555b63 | #7d848c | #c8c8c8 | Units, zero values |
| cap | #2a2f35 | #d5dade | #3a3a3a | Off LEDs |
| trough | #060708 | #b9c0c6 | #9a9a9a | Fader and meter tracks |
| accent | #62d6ee | #1c8da6 | #7fe6ff | Live state only |
| accent-soft **new** | accent at 14 % | accent at 12 % | accent at 20 % | Selected rows, curve fill |
| accent-line **new** | accent at 42 % | accent at 50 % | accent | Pressed outlines |
| caution | #f0a73a | #a65f00 | #ffc14d | GR, warnings, added latency |
| caution-soft **new** | caution at 14 % | caution at 12 % | caution at 18 % | Warning strips |
| clip | #ff5a4a | #c8281c | #ff7a6e | Clip, error |
| tip / tip_text | #e9ecef / #111417 | #1b1f23 / #f3f5f7 | #ffffff / #000000 | Tooltips |
| focus | #62d6ee | #1c8da6 | #ffff00 | Focus ring |

| Other tokens | Value |
|---|---|
| Type | Inter (UI), JetBrains Mono (all numbers, tabular). Sizes 10, 10.5, 11, 12, 12.5, 15 px. Labels in capitals take 0.06–0.12 em tracking. |
| Radius | window 14, module 10, control 7, small 5–6 px |
| Spacing | 4 px grid. Module padding 14, gaps 6/8/12, scene padding 12 × 16 |
| Sizes | Header 64, status 32, module header 40, icon button 36 or 28, knob 80 (character), 72 (master), 50 (rack) |
| Icons | 24 px grid, 1.6 px stroke, round caps, `currentColor`. The 36 S05 icons stay; v3.0 adds 9: `spectrum`, `rack`, `ear`, `bt`, `book`, `sweep`, `cpu`, `chevron-down`, `chevron-up`. Each lands with the row that first uses it. |

## GTK 4 implementation notes

- Scenes: `Gtk.Stack` + styled `Gtk.StackSwitcher`, as built in S05.
- Mode switches: linked `Gtk.ToggleButton` groups (`.linked`), one per switch.
- Advanced rack: a `Gtk.Overlay` child over the left column of the Sound grid, shown with a `Gtk.Revealer` (slide-up, none under reduced motion). Esc and the close button hide it.
- Preset menu, main menu and the latency panel: `Gtk.Popover` / `Gtk.PopoverMenu`.
- Banners for Waiting and Error: `Gtk.Revealer` at the top of the body; Adwaita's banner is not used so Breeze looks the same.
- Curve, faders, knobs, meters, spectrum, goniometer and the multiband display are custom widgets drawn with `Gtk.Snapshot`, like the S05 widgets. The spectrum and goniometer read the R42 ring buffer on the UI thread and stop drawing when hidden.
- Shortcut sheet: `Gtk.ShortcutsWindow`, fed from the same table as the `Gtk.ShortcutController`. Single-letter shortcuts use a controller with `Gtk.ShortcutScope.LOCAL` on the window and are skipped while a `Gtk.Text` has focus.
- The plan tags and the review bar exist only in the mock-up.

## Build notes (S05, kept from v2.0)

- The 36 icons ship as `data/icons/NAME.svg`, one stroked path each with `currentColor`. GTK's symbolic-icon loader recolours fills only, so the window draws each path with `GskPath` in the widget's theme colour instead of loading it through `Gtk.IconTheme`. The result recolours with dark, light and high-contrast exactly as specified.
- GTK 4 has no per-application tooltip delay, so tooltips follow the desktop's own delay rather than a fixed 600 ms.
- The theme follows the desktop's appearance setting through the settings portal (`color-scheme`, `contrast`) and falls back to dark. `SONIX_THEME=dark|light|contrast` forces a block for reviews.
- `tests/console-session.sh` drives the whole console against a scripted audio system on a private display, so every S05 row except the real-desktop gate is checked without PipeWire.

## Checked against ARCHITECTURE.md and the plan

Nothing in v3.0 changes the engine contract, the build order or a sprint row. Placements match §7 of the architecture guide (Advanced disclosure for R27, R31, R36; knob modes for R29, R30; parametric view for R26 and R41; Output module for R17, R18, R28; Routing for R33, R43; Correction for R34; status line and detail panel for R44). Points to note:

1. **Spectrum toggle moved.** v2.0 put the live spectrum switch in Preferences. v3.0 puts it in the Equalizer header next to the curve (R42). Same feature, easier to find.
2. **Master is a knob.** S05.06's row text says "master fader"; the S05 build and this design use a knob. The plan row text should say "master control" when it is next edited.
3. **A as a shortcut.** "A" swaps the A/B slots. It is new and lands with S07.04.
4. **PRD wording.** The PRD's *Local data and implementation direction* still says "Qt 6 and native PipeWire are proposed starting choices". The architecture decision on 2026-11-21 kept Python + GTK 4 and C++; the PRD line is stale.
5. **Browser DAW direction.** The owner's long-term idea, SoniX.Pro growing into an open-source DAW that runs in a browser, does not fit the current architecture: a native GTK 4 app that loads PipeWire's filter-chain inside its own process on Linux, with other operating systems out of scope in the PRD. A browser DAW would be a separate product with its own engine (Web Audio and WebAssembly), its own PRD and its own plan. What carries over is this design system: the tokens, the icon set, the knob, fader and meter components, the module-and-rack pattern (which maps to a DAW device chain) and the plan-tag discipline. The scope decision belongs to the DAW research work, not to this design.

**Prepared by TTox.Tech** · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)
