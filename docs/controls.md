# Controls in Reface CS 1.1.0

## Quick reference

| Hold Fn and move… | What it changes |
| --- | --- |
| VOLUME | How strongly playing dynamics affect loudness |
| FEG/AEG Balance | How strongly playing dynamics affect the filter envelope |
| FILTER CUTOFF | Controls filter keyboard tracking |
| OCTAVE | Which octaves the arpeggiator plays |
| TEMPO | Controls arpeggiator note gate |
| EFFECT RATE | Delay Sync On in the upper half and Off in the lower half |

## Function keys

Hold the lowest physical **C** (white key) or **C♯** (black key) and move a control. Both keys play their normal notes at any Octave setting. You can overlap the holds and release either key first. Fn stays active until both are released.

## Velocity

The built-in keys respond to playing velocity with this firmware. The synth also responds to velocity from incoming MIDI notes.

- **Fn + VOLUME** controls how much playing softly or firmly changes a note's **loudness**. It starts at **Off**. Move up from the bottom to increase the effect.
- **Fn + FEG/AEG Balance** controls how much playing softly or firmly changes a note's **filter-envelope depth**. It starts at **Off**. Raise it for more variation in the filter movement during a note. To hear the change, use an ordinary FEG/AEG setting that sends some envelope to the filter.

## Arpeggiator

Use the **LOOPER** selector to choose a pattern.

| Panel position | Pattern |
| --- | --- |
| CLEAR | **Off** |
| REC | **Up** — lowest note to highest. |
| PLAY | **Key-press order** — follows the order you played the notes. |
| PAUSE | **Up/Down** — rises through the notes and comes back down, repeating the highest and lowest notes at each turnaround. |
| STOP | **Random with replacement** — the same note can play on consecutive steps. |

### Octave span

Hold Fn and move **OCTAVE**. The notes as played are always part of the pattern. At startup the arp uses the played notes only.

| Octave position | Added octaves |
| --- | --- |
| `--` | One octave below, two octaves above |
| `-` | One octave below, one octave above |
| `0` | Played notes only |
| `+` | One octave above |
| `++` | One and two octaves above |

### Gate and tempo

Hold Fn and move **TEMPO** down for shorter notes or up for longer notes. The startup gate is roughly half a step. Gate timing follows clock ticks, so the shortest and longest gates depend on the step length. The synth's envelope Release can carry the sound past the end of the gate.

With Fn released, **TEMPO** controls the internal tempo over 30–300 BPM. The internal arp runs in eighth notes, one step per 12 MIDI clock ticks. When using external MIDI clock, TEMPO selects one of eight step lengths. From bottom to top these are 48, 24, 16, 12, 8, 6, 4, and 3 incoming clock ticks per step. External clock start, stop, and jitter behavior has limited hardware coverage. [Yamaha panel reference](https://data.yamaha.com/files/download/other_assets/6/438816/ZT92080_reface_En_OM_C0.pdf)

## Tempo-synced delay

1. Set **EFFECT TYPE** to **DELAY**. Use **DEPTH** to set how much delay you hear.
2. Hold Fn and move **RATE** into the **upper half** to enable Delay Sync. The first enable after power-on uses an **eighth note**, even if the slider is elsewhere.
3. Release Fn and move **RATE** to choose a division. The six positions below run from the bottom to the top of the slider.

   | Slider region | Division |
   | --- | --- |
   | 1 — bottom | Sixteenth (1/16) |
   | 2 | Eighth (1/8) |
   | 3 | Dotted eighth (dotted 1/8) |
   | 4 | Quarter (1/4) |
   | 5 | Dotted quarter (dotted 1/4) |
   | 6 — top | Half (1/2) |

4. To turn Sync off, hold Fn and move **RATE** into the **lower half**. In Delay mode the previous free-running Rate returns. Move RATE back through its saved setting to resume ordinary adjustment.

Sync starts **Off** at power-on. The last selected division survives toggling Sync off and on until the next power cycle. Switching away from Delay pauses synchronized Rate changes and returning to Delay resumes them if Sync is still enabled. Delay Sync works with the arp Off.

If a division would exceed about one second, the firmware halves the repeat time until it fits. Several divisions can therefore produce the same spacing at slow tempos. Repeat spacing is approximate, and alignment to the arp's downbeat is unverified. Changing EFFECT TYPE can briefly interrupt the synth even with DEPTH at zero.

## Filter

**Fn + FILTER CUTOFF** sets how much cutoff follows note pitch. The bottom of the range is **0%** keytracking and the high end is the **100%** stock tracking target. It starts at **100%**. Lower tracking gives more consistent cutoff across the keyboard. Raise it to make cutoff follow pitch more closely. The exact physical points where gain and tracking reach their upper limits still need confirmation.

The ordinary **FEG/AEG Balance** slider distributes the shared envelope between the filter and amp. With the recalibrated filter response, when the filter-envelope setting goes above the cutoff setting, a quarter of the excess contributes to the depth. That gives the envelope more room to move the filter at lower cutoff settings. How much you hear depends on the sound and settings.

## Slider pickup

After you release Fn, bring **VOLUME**, **FILTER CUTOFF**, **FEG/AEG Balance**, or **TEMPO** back to or across its previous ordinary setting. For example, if ordinary Volume was halfway up and you moved VOLUME near the top while holding Fn, release Fn and slide back through halfway. Ordinary volume resumes when the slider catches that setting. For **OCTAVE**, return to the exact previous detent before changing the keyboard's normal octave. RATE uses its own pickup when you switch Delay Sync off. Pickup with simultaneous external MIDI edits and FX Type changes still needs more hardware coverage.

See [verification and release history](verification.md) for the scope of the control checks.
