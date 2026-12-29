# Culdcept DS – Translation Addendum v1.3

An addendum to theli's Culdcept DS Open Translation v1.0 (romhacking.net #2579). It translates the Japanese the original patch left behind and tidies text and alignment. All credit for the original translation goes to theli.

## Download

**[CuldceptDS_Addendum_v1.3.zip](release/CuldceptDS_Addendum_v1.3.zip)** (latest). It contains:
- `CuldceptDS_Addendum_v1.3.xdelta`: apply to a ROM patched with theli's English patch (not to the Japanese ROM).
- `CuldceptDS_Addendum_v1.1_to_v1.3.xdelta`: apply to your v1.1 ROM.
- `CuldceptDS_Addendum_v1.0_to_v1.3.xdelta`: apply to your v1.0 ROM.
- `README.txt`: instructions and ROM hashes.

Patch with xdelta UI, Delta Patcher or xdelta3. Saves carry over. See [CHANGELOG.md](CHANGELOG.md) for what changed.

![Gameplay](release/gameplay.gif)

## v1.3

Fixes the crash when looking at a card on the Prize screen after a match (red "Data Abort" screen on 3DS / TWiLight Menu++, a garbled sprite in emulators). The English Book editor buttons made the first blob of container entry 85 larger, which moved the blobs after it off their 4-byte alignment; the card viewer reads one of them in place for the "Illus." plate. `tools/nest_repack.py` now keeps every blob's offset modulo 4, and `tools/check_align.py` checks all repacked containers (entries 142 and 263 had the same fault). Details in `docs/v1.3_notes.md`.

Also translated: the match banners (GOAL REACHED, OUT OF MAGIC, SUDDEN DEATH, FINISH, rounds-left countdown), the post-match Analysis tables, the Cepter statistics tables and the second Cepter info panel.

## v1.1

Fixed the crash after the first story battle. v1.0's English map area names left most map records in entry 164 misaligned. Details in `docs/v1.1_plan.md`.

## What it adds

- **Story Mode:** the opening narration, the ten chapter title cards, and the map title banners (Fort City / Roka and the rest, plus the Arena) are in English.
- **Battle screen:** the Command bar buttons (Land / Info / Setup / Help / End / Suspend / Map / Back), map area names (Central, North, Outer, ...), the Wi-Fi idle warning, and the match banners (GOAL REACHED, SUDDEN DEATH, ...).
- **Ending:** English subtitles on the other screen, timed to the movie. Skipping still works.
- **Manual:** the whole second half (Curse Effects, Symbols, Book, and a 17-page Glossary).
- **Menus:** name-entry keyboard (English letters only), Book editor buttons, Rules badge and panel, Cepter panel labels, Analysis and statistics tables, Gallery buttons, crests, Setup options, map info, save screen line, defeat screen.
- **Text:** about 120 program strings, plus the starting Book names and descriptions, Game Rules, Wi-Fi strings and gallery captions.

## Files

- `release/CuldceptDS_Addendum_v1.3.zip`: the patches and player README. Hashes are in `release/README.txt`.
- `release/screenshots/`: 16 in-game screenshots at native size (256x384).
- `release/gameplay.gif`: 12 seconds of gameplay at native size.
- `translation/`: English text used for the new graphics and strings.
- `tools/`: the Python tools that unpack, edit and rebuild the game data. `tools/rebuild.sh` documents the build order.
- `docs/plan.md`: research notes and the project log. `docs/v1.1_plan.md` and `docs/v1.3_notes.md`: the crash analyses and fixes.

No ROM data is stored here. Rebuilding needs your own Japanese ROM and the original English patch.

## Credits

- theli: Culdcept DS Open Translation v1.0, the English patch this addendum builds on.
- Culdcept DS (c) 1997-2008 Omiya Soft / SEGA.

---

Unofficial fan project. Ownership, reuse and warranty: [legal notice](LEGAL.md)
