# Culdcept DS – Translation Addendum v1.0

An addendum to theli's Culdcept DS Open Translation v1.0 (romhacking.net #2579). It translates the Japanese the original patch left behind and tidies text and alignment. All credit for the original translation goes to theli.

![Gameplay](release/gameplay.gif)

## What it adds

- **Story Mode:** the opening narration, the ten chapter title cards, and the map title banners (Fort City / Roka and the rest, plus the Arena) are in English.
- **Battle screen:** the Command bar buttons (Land / Info / Setup / Help / End / Suspend / Map / Back), map area names (Central, North, Outer, ...), and the Wi-Fi idle warning.
- **Ending:** English subtitles on the other screen, timed to the movie. Skipping still works.
- **Manual:** the whole second half (Curse Effects, Symbols, Book, and a 17-page Glossary).
- **Menus:** name-entry keyboard (English letters only), Book editor buttons, Rules badge and panel, Cepter panel labels, Gallery buttons, crests, Setup options, map info, save screen line, defeat screen.
- **Text:** about 120 program strings, plus the starting Book names and descriptions, Game Rules, Wi-Fi strings and gallery captions.

## Files

- `release/CuldceptDS_Addendum_v1.0.zip`: the patch and player README. Apply it to a ROM already patched with the original English patch. Hashes are in `release/README.txt`.
- `release/screenshots/`: 16 in-game screenshots at native size (256x384).
- `release/gameplay.gif`: 12 seconds of gameplay at native size.
- `translation/`: English text used for the new graphics and strings.
- `tools/`: the Python tools that unpack, edit and rebuild the game data. `tools/rebuild.sh` documents the build order.
- `docs/plan.md`: research notes and the project log.

No ROM data is stored here. Rebuilding needs your own Japanese ROM and the original English patch.

## Credits

- theli: Culdcept DS Open Translation v1.0, the English patch this addendum builds on.
- Culdcept DS (c) 1997-2008 Omiya Soft / SEGA.
