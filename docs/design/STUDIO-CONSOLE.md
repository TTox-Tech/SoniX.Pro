# SoniX.Pro | Studio design

**Design v2.0 · 21 November 2026** · supersedes v1.0 of the same date · TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

This is the final design for the SoniX.Pro desktop window. It places every planned feature on two scenes, **Sound** and **Routing**. Sound is for shaping what you hear. Routing is for choosing where audio goes and how the app behaves. The design covers the committed rows (S05–S12) and R15–R24 (approved 21 November 2026). Each control appears when the row that implements it lands, and until then it stays hidden. Where the R25–R44 controls go is listed in the [architecture guide](../ARCHITECTURE.md#7-implementation-guide-for-each-approved-requirement): the Advanced disclosure in Character, knob modes, the parametric view of the Equalizer, the Output module and the Routing scene.

The engine contract is unchanged. The window reads and writes the existing preset keys (`Master`, `Clarity`, `Ambience`, `Width`, `Dynamics`, `Bass`, `EQ0`–`EQ9`) inside `LIMITS`, and it reads peaks through `sonix_read_peak`. Every other readout waits for the engine row that provides it, and those rows are listed per control below.

| Sound scene | Routing scene |
|---|---|
| ![Sound scene](studio-sound.png) | ![Routing scene](studio-routing.png) |

Both images are rendered from [studio.html](studio.html) (`#sound` and `#routing`). The EQ curve uses the engine's own peaking filter (RBJ, Q 1.35), so the drawn curve is the applied curve. Each image shows one tooltip in its hover state.

## Principles

1. **Icons first, words where they matter.** Every action control is an icon with a tooltip. Text stays only where a beginner would otherwise guess: section names, knob names, device and app names, and toggle descriptions.
2. **One accent for "live".** Ice blue (`#62D6EE`) marks only what is active or processing. Amber means caution (gain reduction, call-quality warning) and red means clip.
3. **Machined, not decorated.** A graphite chassis with soft 14 px corners, recessed modules, knurled knobs and slim fader caps. There are no screws, wood, glass, glow halos or gradients beyond a light bevel.
4. **Precise numbers.** All values use tabular monospaced figures with one decimal and a signed dB value.
5. **Calm by default.** Meters animate only while audio plays and the window is visible. Tooltips appear after 600 ms and never cover the control they describe.

## Window frame (both scenes)

| Element | Control | Tooltip text | Rows |
|---|---|---|---|
| Wordmark | SONIXPRO, light/bold weight split | — | — |
| Scene switch | Segmented: sliders icon + "Sound", routing icon + "Routing". Ctrl+1 and Ctrl+2 switch scenes, with a 150 ms cross-fade (none under reduced motion). | "Shape the sound" / "Choose outputs, apps and behaviour" | S05.15 |
| Preset | ‹ › step through presets. The display shows the name, an ice dot when edited, and a layers chip for an active device layer (for example "HD 600"). ▾ opens the list with Save as, Rename, Import, Export. | "Previous preset" / "Next preset" / "Correction layer for this device" | S06, R19 |
| A / B | Two compare slots for the current settings | "Compare two versions of your settings" | S07.04 |
| Bypass | Waveform-with-slash icon | "Hear the original sound" + **B** | S05.08 |
| Fair compare | Balance icon, lit when on | "Processed and bypassed sound play at the same loudness, so louder never fools your ears." + **M** | S07.04 |
| Save | Disk icon | "Save preset" + **Ctrl+S** | S06 |
| Power | Round key, ice ring when active | "Turn SoniX.Pro on or off" + **Ctrl+E** | S05.03 |
| Menu | ⋮ | Preferences, Shortcuts (?), About, Quit | S05.09 |
| Status line | Dot + ACTIVE / WAITING / BYPASSED / OFFLINE, output name, codec for Bluetooth, rate · format · added latency, and the output policy | — | S05.02, R10, R21 |

## Sound scene

**Equalizer.** This is the module heading with a waveform icon. On the right sit a channel switch (linked L R, or L or R alone, R14), Flat and Undo. The display shows a log 20 Hz–22 kHz by ±12 dB response curve with numbered nodes. The ten faders (31 Hz–16 kHz) sit directly under their nodes, because the bands are an octave apart and so fall evenly on the log axis. Each fader has a signed readout above it and its frequency below. Dragging a node vertically moves its fader. A faint live spectrum can be turned on in Preferences, and it is off by default.

**Character.** Five knurled knobs are labelled by name only: Clarity, Ambience, Width, Dynamics and Bass, each with a 0–10 readout. Each knob has a beginner tooltip, such as "Adds punch and lifts quiet detail. Double-click to reset."

**Output.**

| Control | Behaviour | Rows |
|---|---|---|
| Master knob | −20 to +12 dB with a lit arc from 0 dB | S05.06 |
| Headroom bar | Remaining headroom before the gain cap | R17 |
| L / R meters | −60 to 0 dBFS, 1.5 s peak hold, 20 dB/s release, amber above −6 dBFS, red clip latch | S05.07 |
| GR meter | Grows downward in amber | S07.05 |
| Readouts | Peak L/R, GR, true peak, LUFS M/S/I, with a reset icon | S05.07, R17, R18 |
| Ceiling | dBFS or dBTP switch and value | S04, R17 |

## Routing scene

| Module | Contents | Rows |
|---|---|---|
| Output device | One row per output: radio button, device-type icon (headphones, monitor, speaker, USB), name, and format or codec. Follow and Pin icon buttons sit in the header. A pin marks the pinned row. An amber notice explains when a call drops Bluetooth to a headset profile. A footer explains what happens on disconnect, with a retry icon. | S05.04, S05.10, S03, R21 |
| Apps | One row per playing app: icon from the desktop file, name, what it is doing, a mini level meter, and a rule menu (Global preset, a named preset, or Bypass). A + icon adds a rule for an app that is not playing. Calls are marked "capture untouched". | S11, R13 |
| Headphone correction | Left and right response preview, a profile menu, the headroom needed, and a note when channels differ. The footer has Import, Preview (eye), Cancel (×) and Apply. Apply is the only text button, because it is the commitment. | S12, R14, R19, R20 |
| App behaviour | Four toggles, each with an icon, a title and a one-line explanation: Keep running when closed (R15), Restore on login (R16), Show in system tray (R22), Global shortcuts (R23). Next to them sit the evidence exports: Support report (S08.05) and Sound card image (R24). | R15, R16, R22, R23, S08.05, R24 |

## Icon set

There are 36 line icons on a 24 px grid, with a 1.6 px stroke and round caps and joins, drawn at 13–16 px. Each icon is a single path with no fill, so it takes `currentColor` from the theme. They ship as symbolic SVGs under `data/icons/` and load through a `Gtk.IconTheme` search path, so they recolour with the theme and high-contrast mode.

`power` `bypass` `match` `save` `undo` `flat` `chevron-left` `chevron-right` `menu` `layers` `link` `headphones` `monitor` `speaker` `usb` `follow` `pin` `refresh` `plus` `import` `eye` `close` `check` `window` `restore` `tray` `keyboard` `report` `card` `sliders` `route` `apps` `wave` `dial` `warning` `info`

Rules:
- An icon never appears without a tooltip or a visible label.
- A toggle's lit state is shown by an underline bar as well as colour.
- No emoji, sparkle or AI motifs, and no mixed icon styles.

## Tooltips

- They appear after 600 ms of hover or keyboard focus, and Escape hides them.
- Light surface (`#E9ECEF`) with dark text, 7 px radius and an arrow pointing at the control.
- A bold title of two or three words, one plain sentence, and the shortcut in a key cap when one exists.
- Written for a first-time listener, with no jargon. "True peak" and "LUFS" tooltips explain the term in one sentence.
- Pressing **?** opens a shortcut sheet listing every key.

## Layout and scaling

- Default size is 1280 × 760, and the minimum is 960 × 600.
- Below 1100 px width, Sound moves the Output module under Character and Routing stacks its modules in one column. Each scene then scrolls as a whole.
- At 200% scaling on a 1366 × 768 screen nothing is clipped (S08.03).
- A light theme follows the desktop preference. It keeps the structure and darkens the accent to `#1C8DA6` for contrast.

## Accessibility

| Area | Requirement |
|---|---|
| Names | Every icon button has an accessible name equal to its tooltip title, for example "Fair compare, on". |
| Ranges | Faders and knobs are `GtkAccessibleRange` sliders. Their value text uses spoken units, for example "plus 4.0 decibels" or "Dynamics 7.9 of 10". |
| Keyboard | Tab order follows the reading order of each scene. Faders and knobs use arrows (0.5, or 0.1 with Shift), Page Up and Page Down, and Home to reset. Ctrl+1 and Ctrl+2 switch scenes. Ctrl+L speaks the meters. |
| Focus | A 2 px ice focus ring with an offset, visible on every control. |
| Colour | Every state carries a shape or word as well as colour: underline bar, pin glyph, CLIP label, warning icon. |
| Contrast | Text and icons meet 4.5:1, raised to 7:1 under high contrast (S08.08). |
| Motion | Reduced motion removes the scene cross-fade and drops meters to 4 Hz numeric updates (S08.04). |

## Implementation notes

- GTK 4 in `sonix/studio.py`. A `Gtk.Stack` holds the two scenes, and a `Gtk.StackSwitcher` is styled as the segmented control.
- Faders, knobs, meters and the curve are custom widgets drawn with `Gtk.Snapshot`. The curve is checked against the S04 fixture within ±0.25 dB.
- One window-scoped CSS provider holds all colours as named variables, with separate dark, light and high-contrast blocks.
- Tooltips use `Gtk.Widget.set_tooltip_markup`, styled by the same provider.
- Each control lands with its own sprint row. A control whose engine row or requirement is not yet delivered stays hidden, never greyed out.

## Build notes (S05)

- The 36 icons ship as `data/icons/NAME.svg`, one stroked path each with `currentColor`. GTK's symbolic-icon loader recolours fills only, so the window draws each path with `GskPath` in the widget's theme colour instead of loading it through `Gtk.IconTheme`. The result recolours with dark, light and high-contrast exactly as specified.
- GTK 4 has no per-application tooltip delay, so tooltips follow the desktop's own delay rather than a fixed 600 ms.
- The theme follows the desktop's appearance setting through the settings portal (`color-scheme`, `contrast`) and falls back to dark. `SONIX_THEME=dark|light|contrast` forces a block for reviews.
- `tests/console-session.sh` drives the whole console against a scripted audio system on a private display, so every S05 row except the real-desktop gate is checked without PipeWire.
