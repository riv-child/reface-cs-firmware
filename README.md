# Reface CS Firmware

Unofficial custom firmware for the Yamaha reface CS synthesizer. The current stable release is 1.1.0. It adds velocity sensitivity, an arpeggiator, and tempo-synchronized delay using the controls already on your CS.

## Features

- **Velocity sensitivity.** Notes played on the built-in keyboard or received over MIDI respond to velocity, with separate controls for loudness and filter-envelope depth.
- **Two Function keys.** Hold either the lowest C or C♯ to reach the extra controls. Both keys still play normally, so you can choose whichever fits the music you're playing.
- **Five arpeggiator modes.** Choose Off, Up, key-press order, Up/Down, or Random from the LOOPER control. Extend the pattern above or below the notes you play and set how long each note is held. The arpeggiator **replaces** the looper.
- **Tempo-synchronized delay.** Choose from six rhythmic divisions, from sixteenth notes to half notes, including dotted eighths and quarters. You can use Delay Sync with the arpeggiator off.
- **Filter controls.** Adjust how much cutoff follows the notes you play. The recalibrated filter envelope gives you more depth at settings where the stock response would limit it.

## Installation

Generate the updater on your Mac from Yamaha's official download. The patcher runs locally, and installation with the generated updater has succeeded on a physical reface CS. Follow the [installation and recovery guide](docs/installation.md).

## Documentation

- [Controls reference](docs/controls.md) — Function shortcuts, arpeggiator and delay settings, and how slider pickup works.
- [Technical verification and release history](docs/verification.md) — How the release was reproduced, checked, and tested on hardware.

## Credits and license

Thanks to the developers of [reface-dx-firmware](https://github.com/thade/reface-dx-firmware) and [Toy Piano Patcher](https://github.com/rchrd2/toy_piano_patcher) for their approaches to local patching and public distribution.

This independent project is unaffiliated with Yamaha. The [MIT license](LICENSE) covers original project code and documentation. Yamaha firmware, updater software, and trademarks belong to their respective rights holders.
