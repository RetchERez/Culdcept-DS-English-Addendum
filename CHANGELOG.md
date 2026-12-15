# Changelog

## v1.2 (2026-12-15)

- **Fixed:** the crash when looking at a card on the Prize screen after a match (red "Data Abort" screen on 3DS / TWiLight Menu++, a garbled sprite in emulators). Repacking container entry 85 with the larger English Book editor buttons moved the blobs after it off their 4-byte alignment, and the card viewer reads one of them in place. Reported by semeion.
- **Fixed:** the same misalignment in entries 142 (a map banner container) and 263 (Gallery buttons).
- `tools/nest_repack.py` keeps every blob's offset modulo 4; `tools/check_align.py` now checks every repacked container.
- **Translated:** match banners (GOAL REACHED, OUT OF MAGIC, SUDDEN DEATH, FINISH, LAST n ROUNDS / FINAL ROUNDS), the three post-match Analysis tables, the Cepter statistics tables, and the second Cepter info panel.
- Added v1.0 → v1.2 and v1.1 → v1.2 upgrade patches. Saves keep working.

## v1.1 (2026-12-15)

- **Fixed:** the crash after the first story battle. After beating Zeneth the game could freeze or show garbled graphics, and the screens went black when the next match loaded (a red error on 3DS, a black screen on R4). v1.0's English map area names left the map data misaligned, so the game misread it on 7 of the 18 maps, the second story map included. Reported by semeion, Ein and lagiacruss-art (#1).
- Added a v1.0 → v1.1 upgrade patch.
- Added a build check (`tools/check_align.py`) so this kind of misalignment can't ship again.
- Nothing else changed. Saves from v1.0 and from the original English patch keep working.

## v1.0

- First release: English opening narration, chapter cards, map banners, battle Command bar, area names, Wi-Fi warning, ending subtitles, the second half of the manual, menus and about 120 program strings. See `release/README.txt` for the full list.
