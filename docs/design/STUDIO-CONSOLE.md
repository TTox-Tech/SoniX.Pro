# SoniX.Pro | Studio console design

**Design draft v1.0 · 21 November 2026** · TTox.Tech · contact@ttox.tech · [www.ttox.tech](https://www.ttox.tech)

This document specifies the desktop window that replaces the current tabbed layout. It is a GUI-layer design. The engine contract stays unchanged: the window reads and writes the same preset keys (`Master`, `Clarity`, `Ambience`, `Width`, `Dynamics`, `Bass`, `EQ0`–`EQ9`) inside the same `LIMITS`, reads output peaks through `sonix_read_peak`, and shows limiter gain reduction only once S07.05 exposes it. The sprint rows that deliver it are in the [development plan](../DEVELOPMENT-PLAN.md) under S05, S07.05 and S08.

![Studio console mock-up](studio-console.png)

The mock-up is rendered from [studio-console.html](studio-console.html). Its response curve uses the same peaking filter as `native/processor.cpp` (RBJ peaking, Q 1.35), so the drawn curve is the curve the engine applies. Values shown are the owner's current preset.

## Why the current window is replaced

| Problem in the current window | Design answer |
|---|---|
| Effects and Equalizer sit on separate tabs, so the listener cannot see the whole sound at once and the EQ hides the effects | One console view. Every control and the meters are visible together, with no tabs. |
| Horizontal sliders for EQ bands do not read as frequencies left to right with gain up and down | Vertical faders ordered low to high frequency, with a live response curve above them. |
| Effects use the same long slider as gain, so 0–10 amounts look like dB values | Amounts become rotary knobs with a 0–10 scale. Only dB controls are faders. |
| Peak meters are a small strip below the fold | A full-height stereo output meter beside the master fader, with peak hold, clip latch and gain reduction. |
| The header is a stack of generic form rows (Output, buttons, Preset, "Edited preset") | One transport bar: power, Processed/Dry, preset with a modified dot, Save, output, menu. Quit moves into the menu. |

## Layout

The window reads left to right in signal order, the way a channel strip does.

| Zone | Contents | Notes |
|---|---|---|
| Transport bar (top, 52 px) | Wordmark · **ON** power toggle with lit LED · **PROCESSED / DRY** segmented switch · Preset selector with modified dot · Save · Output selector · menu (Save as, Rename, Delete, Follow/Pin output, Retry connection, Preferences, Quit) | Power maps to S05.03, Processed/Dry to S05.08, Output to S05.04, Quit to S05.09. |
| Equalizer (left, about 55%) | Response curve (log 20 Hz–20 kHz, ±12 dB) · ten vertical faders 31 Hz–16 kHz, ±12 dB · Flat and Undo | Each fader has a numeric readout above and its frequency below. |
| Character (centre) | Five rotary knobs: Clarity, Ambience, Width, Dynamics, Bass, 0–10 | Labels use the engine names. "Surround sound", "Dynamic boost" and "Bass boost" are retired as on-screen labels. |
| Output (right) | Master fader (−20 to +12 dB) · stereo peak meter (−60 to 0 dBFS) · gain-reduction meter · numeric L, R and GR readouts · ceiling badge (−0.2 dBFS, the 0.98 sample-peak ceiling) | GR meter appears when S07.05 lands. Until then the slot shows "—". |
| Status line (bottom, 28 px) | Route state with a coloured dot and a word (Active, Waiting, Bypassed, Disconnected) · backend · format · added latency · output policy | Text matches engine state (S05.02). |

Minimum window size is 960 × 600 logical pixels. Below 1100 px width the Character block moves under the Equalizer and the knobs sit in one row. At 200% scaling on a 1366 × 768 screen the console scrolls vertically as a whole, and no control is clipped or hidden (S08.03).

## Controls

**Faders (EQ bands and Master).** A slot with a rectangular cap and a centre line, scale ticks at +12, +6, 0, −6, −12 dB, and a longer tick at 0. The readout above the fader shows signed values with one decimal, using tabular figures. Neutral values are shown dimmed.

**Knobs (Character).** A 270° travel with eleven ticks and a lit arc from zero to the current value. Vertical drag adjusts the knob, matching common audio tools. Circular dragging is not used.

**Shared interaction rules for every fader and knob**

| Action | Result |
|---|---|
| Drag | Coarse adjustment. A full fader travel covers the full range. |
| Shift + drag, or Shift + scroll | Fine adjustment at one tenth of the speed. |
| Scroll | 0.5 dB per notch on faders, 0.5 per notch on knobs. |
| Double-click, or Ctrl + click | Reset to neutral (0 dB or 0). |
| Click the readout | Type an exact value. Enter applies and Escape cancels. Out-of-range input is clamped and the clamp is announced. |
| Arrow Up / Down | 0.5 step. With Shift, a 0.1 step. |
| Page Up / Page Down | 3 dB on faders, 2 on knobs. |
| Home | Reset to neutral. |
| Arrow Left / Right on an EQ fader | Move focus to the neighbouring band. |

Every change goes through the existing smoothing path (S04.04). The UI sends values at most once per frame while dragging, and the final value on release.

**Flat** sets all ten bands to 0. **Undo** reverts the last gesture, keeping up to 50 steps for the session. The modified dot on the preset name clears when the values equal the stored preset again.

## Meters

| Meter | Specification |
|---|---|
| Output peak, L and R | Range −60 to 0 dBFS. Segment colours: green below −18, amber −18 to −6, red above −6 dBFS. Release 20 dB/s. Peak-hold line for 1.5 s. The numeric readout shows the held peak with one decimal. |
| Clip latch | Lights when a channel reaches the 0.98 ceiling. It stays lit until clicked, and its label reads "CLIP" so colour is never the only signal. |
| Gain reduction (S07.05) | Grows downward from 0 dB on the same scale, in amber. The readout matches the engine telemetry. |
| Loudness (R18, proposed) | Space is reserved under the readouts for M, S and I LUFS. It is not drawn until R18 is approved. |

Redraw runs at the display frame rate when the window is visible and the output is active. It stops when the window is hidden or minimised. With the reduced-motion preference set, meters update the numeric readouts at 4 Hz and skip bar animation (S08.04). Meter reads stay outside the audio callback.

## Visual language

The goal is the look of a hardware-modelled studio tool, not a web dashboard.

| Element | Rule |
|---|---|
| Surfaces | Graphite panels (`#121315` background, `#1A1C1F` panel, `#0D0E10` wells) separated by 1 px hairlines. No cards, no drop-shadow stacks, no glass, no gradients except the small bevel on fader caps. |
| Accent | One accent, amber `#E3A23B`, used only for lit state: power LED, active knob arcs, response curve, focus ring, modified dot, GR. |
| Meter colours | Green `#5FBF6A`, yellow `#D9C24A`, red `#E0523F`, reserved for level only. |
| Type | The system UI font for labels. A monospaced or tabular font for every number, so readouts do not jitter. Section headings use small caps with wide tracking (EQUALIZER, CHARACTER, OUTPUT). |
| Corners | 2–3 px radius at most. No pill shapes. |
| Iconography | Text labels on controls. The only icon is the menu. No emoji, no decorative glyphs, no "sparkle" motifs. |
| Light theme | A light variant follows the desktop's colour-scheme preference with the same structure: warm grey panels, darker amber, and the same meter colours. |
| High contrast | When the desktop requests high contrast, hairlines become 2 px, dimmed text becomes full contrast and the accent darkens to meet 4.5:1. |

All colours come from one GTK CSS provider scoped to the window, so the desktop theme (Breeze, Adwaita) cannot restyle the console. The existing scrollbar fix stays in the same provider.

## Accessibility

| Area | Requirement |
|---|---|
| Roles | Faders and knobs are `GtkAccessibleRange` widgets with role slider. Meters use role meter. The power and Processed/Dry controls are toggle buttons. |
| Names and values | Names such as "Equalizer 31 hertz", "Master gain" and "Clarity". Value text such as "plus 4.0 decibels" or "6.5 of 10". Units are spoken, not abbreviated (S08.01). |
| Meters | Meters are not announced continuously. A keyboard shortcut (Ctrl+L) speaks the current L/R peak and GR. Clip is announced once when it latches. |
| Keyboard | Tab order follows the layout: transport bar, EQ bands left to right, knobs, Master, meters. Every function is reachable without a pointer, and no focus trap exists (S08.02). Ctrl+B toggles Processed/Dry, Ctrl+S saves, Ctrl+Z undoes. |
| Focus | A visible 2 px amber ring with a 2 px offset on every focusable control. |
| Colour | No state relies on colour alone. Every lit state also has a word or a shape. |
| Targets | Fader caps are 34 × 44 px and knobs are 92 px, both above the 24 px minimum. |

## Implementation notes

- GTK 4 in `sonix/studio.py`. Faders and knobs are custom widgets drawn with `Gtk.Snapshot` that subclass `Gtk.Widget` and implement `Gtk.AccessibleRange`. The response curve and meters are `Gtk.DrawingArea` widgets.
- The response curve is computed in the GUI from preset values using the same peaking formula and Q as the engine. It is checked against the S04 deterministic fixture at 44.1 and 48 kHz within ±0.25 dB.
- The window uses `Gtk.HeaderBar` only if the desktop uses client-side decorations. Otherwise the transport bar is a normal top row under the system title bar.
- No engine change is needed for this design. The GR meter waits for S07.05 telemetry, and the loudness slot waits for R18 approval.
- Each sprint row in the plan lands as one commit with its own verification, so the tabbed window keeps working until the console row that replaces it is merged.
