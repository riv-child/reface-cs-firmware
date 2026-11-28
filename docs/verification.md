# Reface CS 1.1.0 verification

## Release identity and history

Stable **1.1.0** uses the exact ROM and DAT accepted under the development label `1.1.0-dev.1`. The historical updater retains those development labels. The public patcher targets stable 1.1.0.

| Version | Changes |
| --- | --- |
| 1.1.0 | Added C♯ as a second Function key alongside the lowest C. Initial public patcher target. |
| 1.0.1 | Set Delay Sync's first enable to an eighth note. The selected division survives toggling Sync until reboot. |
| 1.0.0 | Lowest-C Fn, velocity and filter controls, five arp selector states, arp octave and gate controls, and six Delay Sync divisions. |

## Original Yamaha input

The build starts with Yamaha's **reface CS/DX V1.30-3 for Mac** archive, `reface_updater_CSDX_v130-3_mac.zip` (6,890,980 bytes). Its embedded DAT was independently matched to the stock DAT used by the Reface CS engineering builds. The public tool uses the standard-library portion of those builds' Yamaha format helpers and the accepted release hashes. It has no assembler, emulator, previous custom firmware, or engineering checkout dependency. [Yamaha's download page](https://usa.yamaha.com/support/updates/reface-csdx-updater-for-mac.html)

The patcher checks the complete ZIP before parsing it, then verifies the embedded CS DAT and the reconstructed stock ROM.

## Exact SHA-256 hashes

| Artifact | SHA-256 |
| --- | --- |
| Yamaha V1.30-3 Mac ZIP | `291e5836af25d39e536ec2fd3d8cf82905edfce6d0d86692023656d9697889c2` |
| Stock CS DAT | `645309bef54e9444ebdeeacaa42f727b0fd0bdcfc06992ca1adde30a16112abb` |
| Stock CS ROM | `993f2b1308ccfa24e2db4cec4da796e571fe3c75f7aac8b4905d9d76170d25cd` |
| Stable 1.1.0 ROM | `0c10bb3455a4f34982a1654e2012ac8e4d7ead5ebc59e5e9097e11c8ad8ccc0d` |
| Stable 1.1.0 DAT | `a4693e8c683f9979efc577f27ecce3f0c68aa11954e13555307d90991dec07ae` |
| Historical 1.1.0 Mac ZIP | `703ba463e6f862b612c8fb99ae0252fd8b35aeb0843b0f728122529b58c32194` |

## Firmware reproducibility

From the project directory, with the original ZIP in Downloads:

```sh
python3 -B verify.py ~/Downloads/reface_updater_CSDX_v130-3_mac.zip
```

The verifier runs the patcher twice in temporary directories, checks the repeated payloads, validates the updater app on macOS and exercises tampered input, an unsupported DAT and an existing destination. Use `--firmware-only` for payload checks without the app.

On Apple silicon macOS 14.7.1 with Python 3.13.0, the verifier passed. Direct comparison with the accepted engineering artifacts confirmed all 1,966,080 ROM bytes and 2,250,052 DAT bytes. The historical ZIP passed CRC checks and its embedded DAT matched the generated DAT. The original input ZIP remained unchanged.

The recipe applies 176 ordered runs totaling 7,045 changed non-checksum bytes. Every replacement differs from the original byte. [Release manifest and full recipe](../release.json)

## Yamaha checksums and DAT reconstruction

The patcher recalculates the Yamaha ROM trailer. It repacks the affected SysEx packets in Yamaha's 7-bit format and updates their checksums. Thirteen of the 139 SysEx events change. Event 0 and the surrounding MIDI framing are preserved. The patcher verifies the full DAT hash and event positions, then reconstructs the ROM from the finished DAT and compares it to the exact accepted image.

The ROM load address is `0x02020000`.

| Location | ROM offset | Purpose |
| --- | --- | --- |
| `0x0215F800` | `0x13F800` | Function key logic. Lowest physical C and C♯ can hold Fn concurrently. |
| `0x0215FE00` | `0x13FE00` | Fn + Tempo gate control. |
| `0x02160000`, `0x02160180` | `0x140000`, `0x140180` | Delay FX Rate handler and selector wrapper. |
| `0x02161000–0x02161659` | `0x141000–0x141659` | Six generated BPM-to-CC19 lookup tables. |
| `0x021FFFF8–0x021FFFFF` | `0x1DFFF8–0x1DFFFF` | Yamaha checksum trailer, calculated during patching. |

## Mac updater packaging and signatures

The patcher copies resources from the user's Yamaha ZIP, embeds the patched DAT, updates the bundle metadata, and applies a local ad-hoc signature.

The patcher emits a local `.app` with a 1.1.0 display name and identifier. The historical 1.1.0 ZIP remains the reference archive and carries its original development labels and readme. Comparing regular files in the historical app with the new app found byte equality for all common files except the bundle plist and the signed launcher. In the historical ZIP, the launcher is byte-identical to the original Yamaha Intel executable. The historical app failed strict signature validation. The new app passed `codesign --verify --strict`, and its embedded DAT passed full SHA-256 and byte comparison.

The app is ad-hoc-signed with no Developer ID or Apple notarization. An explicit `spctl --assess --type execute -vv` returned `rejected` on the test machine. An Intel system binary ran through Rosetta on that machine. Launch Services also started the locally generated updater using `open -gj -n`, and a process check confirmed the Intel updater executable remained running. The smoke test exercised process launch.

## Verified control behavior

The control guide was checked against the accepted ROM identified above. The scanner and control paths in the ROM support the following observations. Acoustic behavior and physical calibration have narrower coverage than these software checks.

| Control | Evidence in the accepted ROM and engineering checks |
| --- | --- |
| Fn and pickup | The key wrapper at `0x0215F800` tracks the two lowest physical key slots independently. The shifted controls route through the analog handler at `0x0215EE00`, the Tempo handler at `0x0215FE00`, the Octave handler at `0x0215FA00` and the Rate handler at `0x02160000`. Earlier regression checks and the 1.1.0 dual-key suite compare state and stock calls across these gestures. |
| Velocity and filter | The gain and keytracking setters cap their control code at 32. The envelope setter stores the scanner byte directly. Initialization sets gain and envelope velocity depth to zero and keytracking to the stock target. The inherited filter translator adds one quarter of positive FEG excess over cutoff. Engineering tests cover coefficient calculation, with hardware measurements still needed for the acoustic slopes and physical pickup. |
| Arp | The five-mode decoder at `0x0215E434` maps the five LOOPER positions to Off, Up, Ordered, Up/Down and Random. The Octave wrapper selects a signed setting for each of the five detents. Direct execution of the shipped ROM confirmed the octave table in the controls guide and that Up/Down repeats its turnaround notes. The gate startup code writes 64, the shifted Tempo setter uses the scanner byte divided by two, and the timing code converts the gate into whole clock ticks. The internal period is 12 ticks. The external Tempo table selects 48, 24, 16, 12, 8, 6, 4, and 3 incoming clock ticks per step from the bottom to the top of the slider. |
| Delay | The Rate wrapper at `0x02160180` selects six divisions from lowest to highest input. The boot initializer sets the eighth-note row while leaving Sync Off. The retained free-running Rate and subdivision behavior were tested in the Delay regression and the owner acceptance of 1.0.1. |

The pure-Python synth and arp regression helpers passed on the pinned 1.1.0 ROM for filter arithmetic, velocity paths, initialization, mode selection, Octave pickup, and internal and external arp timing. The earlier pure-Python octave model passed its 6,000-step randomized check for the intended signed-span design. It modeled the negative settings as downward-only extensions. In the shipped ROM, the Up mode trace showed that `--` adds one octave below and two above, and `-` adds one below and one above. Center and the two positive positions agree with the model. The dual-key suite uses emulation. These checks supplement the offline payload checks and the owner’s physical hardware reports.

## Hardware testing

| Test | Owner-reported result |
| --- | --- |
| Firmware features | The historical 1.1.0 build passed dual C/C♯ Function behavior, overlapping holds, arpeggiator behavior, Delay Sync, and normal resets. |
| Internal keyboard velocity | The owner confirmed that the built-in keys are velocity-sensitive with this custom firmware. |
| Public updater installation | The updater generated by the public patcher successfully transferred 1.1.0 to a physical reface CS. The instrument restarted and operated successfully. |

The installation report corroborates the generated updater workflow. Prior feature checks and the owner's velocity confirmation provide the evidence for the control behavior.

## Known limitations and remaining tests

- Publication clearance for the byte-level patch recipe and local modification workflow remains unresolved. [Yamaha's updater terms](https://usa.yamaha.com/support/updates/reface-csdx-updater-for-mac.html)
- Restoration to Yamaha firmware after installing with the public updater has yet to be tested on hardware. The installation guide describes the stock procedure and recovery conditions.
- The compatibility evidence covers a successful owner installation and the local Mac checks above. Other macOS configurations, including broader Rosetta and Gatekeeper coverage, remain to be checked. Windows and Linux workflows are unimplemented and unverified.
- FX Type changes can briefly interrupt synth audio even at zero Depth. Delay repeat spacing is approximate. External clock edge cases, the exact physical gain and tracking endpoints, and the acoustic response across envelope settings have limited hardware coverage.

[Controls reference](controls.md) · [Installation and recovery](installation.md)
