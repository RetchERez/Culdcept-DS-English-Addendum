# Culdcept DS – Translation Addendum v1.1

An addendum to theli's Culdcept DS Open Translation v1.0 (romhacking.net #2579). It translates the Japanese the original patch left behind and tidies text and alignment. All credit for the original translation goes to theli.

## Download

**[CuldceptDS_Addendum_v1.1.zip](release/CuldceptDS_Addendum_v1.1.zip)** (latest). It contains:
- `CuldceptDS_Addendum_v1.1.xdelta`: apply to a ROM patched with theli's English patch.
- `CuldceptDS_Addendum_v1.0_to_v1.1.xdelta`: apply to your v1.0 ROM.
- `README.txt`: instructions and ROM hashes.

Patch with xdelta UI, Delta Patcher or xdelta3. Saves carry over. See [CHANGELOG.md](CHANGELOG.md) for what changed.

![Gameplay](release/gameplay.gif)

## v1.1

Fixes the crash after the first story battle (freeze or garbled graphics after beating Zeneth, then a black screen when the next match loads; a red error on 3DS, a black screen on R4). v1.0's English map area names left most map records in entry 164 misaligned, so the game misread the data for 7 of the 18 maps, the second story map included. Details in `docs/v1.1_plan.md`. Saves carry over from v1.0.

## What it adds

- **Story Mode:** the opening narration, the ten chapter title cards, and the map title banners (Fort City / Roka and the rest, plus the Arena) are in English.
- **Battle screen:** the Command bar buttons (Land / Info / Setup / Help / End / Suspend / Map / Back), map area names (Central, North, Outer, ...), and the Wi-Fi idle warning.
- **Ending:** English subtitles on the other screen, timed to the movie. Skipping still works.
- **Manual:** the whole second half (Curse Effects, Symbols, Book, and a 17-page Glossary).
- **Menus:** name-entry keyboard (English letters only), Book editor buttons, Rules badge and panel, Cepter panel labels, Gallery buttons, crests, Setup options, map info, save screen line, defeat screen.
- **Text:** about 120 program strings, plus the starting Book names and descriptions, Game Rules, Wi-Fi strings and gallery captions.

## Files

- `release/CuldceptDS_Addendum_v1.1.zip`: the patch and player README. Apply `CuldceptDS_Addendum_v1.1.xdelta` to a ROM already patched with the original English patch, or `CuldceptDS_Addendum_v1.0_to_v1.1.xdelta` to a v1.0 ROM. Hashes are in `release/README.txt`.
- `release/screenshots/`: 16 in-game screenshots at native size (256x384).
- `release/gameplay.gif`: 12 seconds of gameplay at native size.
- `translation/`: English text used for the new graphics and strings.
- `tools/`: the Python tools that unpack, edit and rebuild the game data. `tools/rebuild.sh` documents the build order.
- `docs/plan.md`: research notes and the project log. `docs/v1.1_plan.md`: the v1.1 crash analysis and fix.

No ROM data is stored here. Rebuilding needs your own Japanese ROM and the original English patch.

## Credits

- theli: Culdcept DS Open Translation v1.0, the English patch this addendum builds on.
- Culdcept DS (c) 1997-2008 Omiya Soft / SEGA.
