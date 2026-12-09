# Culdcept DS: Addendum Patch Plan (updated with findings)

**Goal:** a follow-up patch, applied on top of the existing English patch, that translates what it left in Japanese. Everything the existing patch already did stays as it is.

**Deliverables**
1. `culdcept_addendum.xdelta`: English ROM v1 → English ROM v2
2. `culdcept_full.xdelta`: clean Japanese ROM → English ROM v2
3. README with hashes, install steps and credits (the original translation team first)
4. The tools in `/home/user/tools/` and the text spreadsheet

---

## Baseline (done)
| ROM | Size | CRC32 | SHA-1 |
|---|---|---|---|
| Japanese (YKRJ) | 67,108,864 | `A4F03D74` | `c1d476009db48cffe52346605b0097c19172a3d7` |
| English v1 (old patch applied) | 66,865,724 | `2B23C97F` | `2a948595b44e535a2eb12c5750e43c528708cd3c` |

- All 8 of the old patch's checksums match this Japanese ROM. The filename's `[b]` tag doesn't matter.
- The English v1 hashes above are what the addendum will require.

## How the game is built (done)
- **Filesystem:** the ROM has only 4 real files:
  - `CULDCEPT.DAT`: all the game data
  - `culd.sdat`: sound
  - `end0.mc`: the ending movie (Mobiclip)
  - `dwc/utility.bin`: Nintendo Wi-Fi setup
- **Executable (ARM9):** BLZ-compressed in the Japanese ROM. The old patch stored it decompressed and edited it.
  - Text is Shift-JIS mixed with control codes (`0x0B`, `0x0C`, `0x18 n+/` and others).
  - Strings are reached through direct pointers.
- **Overlays:** 5 code modules, none containing text. Untouched by the old patch.
- **`CULDCEPT.DAT`:**
  - A table of 1,046 (offset, size) pairs.
  - Each entry starts with a type byte and a big-endian variable-length unpacked size. The game decodes it through the routine at `0x02089800`.
  - Codec by type byte:

| Type | Codec | Routine |
|---|---|---|
| 0 | stored | `0x02093DAC` |
| 3 | LZSS | `0x02093DD0` |
| 4 | LZ | `0x02093E3C` |
| 7 | RLE/dictionary | `0x02093F0C` |
| 8 | LHA, 13-bit dictionary | `0x01FF84E4` |
| 9 | LHA, 13-bit + 16-bit delta | `0x01FF84B0` |
| 12 | LHA, 16-bit dictionary | `0x01FF84DC` |

  - Unpacking currently runs the game's own code under the unicorn CPU emulator, so it's exact.
  - For repacking, **type 0 (stored) needs no compressor**. Type 3 LZSS is easy to write if the ROM needs to stay small.
- **Image formats:** 0x20-byte header (w, h, bpp, palette count), then a BGR555 palette, then pixels.
  - 8bpp linear: 256×192, 49,696 bytes
  - 4bpp tiled: 25,872 bytes
  - raw 16-bit: 98,304 bytes
  - `MODL` entries are 3D models.

## What's still Japanese (done; see `culdcept_leftover_text.csv`)
| Where | What | Count | Notes |
|---|---|---|---|
| ARM9 `0x11BE54–0x11C27F` | Battle effect pop-ups ("Poisoned", "%dG stolen", "Item destroyed"…) | 41 | All referenced by pointers, so they show up in-game |
| ARM9 `0x12D584–0x12D62F` | Player rank titles (Adept, Brave, Magister… Ultimate) | 11 | Referenced, shown in-game |
| DAT #758 | Art gallery captions (title + 1–3 sentences of lore) | 48 | Fully untranslated, the biggest prose job |
| DAT #318 | Deck restriction rule names | 12 | Short |
| DAT #319 | Wi-Fi error message + online floor rules | 9 | The Wi-Fi service is gone, so low priority |
| DAT #316 | Reserved-name filter (story names, SEGA, JAMS) | 24 | Never displayed. Optionally add English spellings. |
| DAT #831, #835–#885 (odd) | Manual pages, top screen: Curse Effects 1/3/4/5, Symbols 1–3, Book 1–3, Glossary 1–17 | 28 images | The second half of the manual, never done |
| DAT #832, #836–#886 (even) | Manual pages, bottom screen | 27 images | Paired with the above |
| DAT #254 | Defeat screen 敗北 under "YOU LOST" | 1 image | Cosmetic |
| `end0.mc` | Ending movie | ? | Can't decode Mobiclip here. Check in-game. |

**Already translated:** the intro captions are overlaid text, and English v1 shows them in English. The earlier report of untranslated intro captions is out of date.

## Remaining work

### Phase 1: Text (smallest risk, do first)
1. **ARM9 strings (52):**
   - Translate them to fit the old patch's variable-width font.
   - Write each English string over the original if it fits in place. Otherwise put it in free space at the end of ARM9 and update its pointer. Each string has exactly one pointer, and the tools already find them.
2. **DAT #318, #319, #758:**
   - Work out each file's offset table. Entries 316 and 164 begin with u32 offset lists, and the others are probably the same.
   - Translate, rebuild the table, and store the entry as type 0.
   - The gallery captions (#758) need a lore glossary consistent with the old patch's names (Babrashka, Ryuedo, Culdcept, Cepter…).

### Phase 2: Manual images (largest job)
- Export the 55 pages as editable PNGs. The 4bpp tiled pages use several 16-colour palettes, so the exporter still needs the tilemap/palette fix.
- Use the 32 pages the old patch already translated (#800–#834) as the style reference for font, layout and header bar.
- Typeset in English, then re-import with the same palette constraints. That needs an image importer (quantise to the palette, then tile).
- The glossary pages (17) are text-dense. Expect editing for length.

### Phase 3: Small cosmetics
- #254 defeat screen: remove 敗北 or leave "YOU LOST" on its own.
- `end0.mc`: watch the ending in an emulator. If it has burned-in Japanese, decide whether to overlay subtitles (hard) or list it as a known issue.

### Phase 4: Build and test
- A build script that goes from the Japanese ROM, through the old patch, to: write the new ARM9 and the rebuilt DAT entries, then rebuild the ROM.
- ROM space: English v1 uses 63.77 MB of 64 MB, leaving about 240 KB.
  - Storing about 60 images uncompressed (~3 MB) won't fit.
  - Either write the type-3 LZSS compressor, or bump the cartridge size to 128 MB. Compression is the cleaner choice.
- Testing:
  - Headless DeSmuME (py-desmume works here) for automatic boot tests and screenshots of every manual page
  - then melonDS and real hardware
  - v1 saves must load in v2
- Release: both xdeltas plus a README.

## Tools built so far (`/home/user/tools/`)
| Tool | What it does |
|---|---|
| `vcdiff_apply.py` | Applies xdelta3 (VCDIFF) patches and verifies checksums |
| `ndsfs.py` | Lists and extracts the NDS filesystem |
| `blz.py` | Decompresses ARM9 and overlays |
| `culddat.py` | Reads the archive table |
| `culdcomp.py` | Runs the game's decompressors under unicorn |
| `unpack_dat.py` | Unpacks the whole archive |
| `sjis_scan.py` | Finds Japanese strings |
| `culdimg.py` | Renders 8bpp bitmaps |

**Still to write:**
- archive repacker
- type-3 compressor
- text table reader/writer
- tiled image exporter/importer
- ARM9 string inserter
- build script

## Status (v2 built)
- Done:
  - 114 ARM9 strings
  - DAT text entries 316 (Book names), 318, 319 and 758
  - 54 manual images, 831–886 (`tools/manual_pages.py` + `tools/manualtype.py`)
  - #254 defeat screen (敗北 inpainted out)
- DAT entries are now written as type-3 LZSS (`tools/lzss3.py`).
  - All 59 replaced entries were verified with the game's own decoder under unicorn.
  - ROM: 66,818,620 bytes, inside 64 MiB with 290 KB free.
- Patches are in `/home/user/release/`: JP→v2 and v1→v2. Made with real xdelta3 (`-9 -S none`) and round-trip verified.
  - `tools/vcdiff_encode.py` is a pure-Python fallback encoder, also verified with xdelta3.
- Open:
  - 終了 key graphic on the name-entry keyboard.
  - end0.mc not checked.
  - In-game look at the manual: needs melonDS or hardware, because DeSmuME hangs at the save.

## Status (v2 final pass)
- Added: Story prologue narration (DAT 915, 28 A3I5 text textures; text in translation/prologue_lines.txt),
  chapter title cards (DAT 185; translation/chapter_titles.txt), Book editor side buttons (DAT 85 blob 0),
  Rules badge (DAT 84 blob 5), gallery buttons (DAT 263 blobs 41-49), Rules panel (DAT 108), End key (DAT 91).
- Build: build_rom.py now also takes build/nest/NNNN_KK.bin (container sub-blobs) and build/raw/NNNN.bin.
- Verified: 148 checks via the game's decompressor; prologue, chapter card, book screens, rules, keyboard seen in DeSmuME.
- Release ships only the v1 -> v2 addendum patch.
- Open: end0.mc ending movie unchecked; Book names in old saves stay Japanese.

## Status (v1.0 release)
- Added since v2: map title banners (map_banners.py), ending subtitles on the lower screen (ending_subs.py),
  map area names in DAT 164 (area_names.py; nested 18-record map table, part 2 recompressed),
  Wi-Fi idle warning image in DAT 118 (wifi_warning.py),
  battle Command bar buttons in DAT 317 (battle_buttons.py; 232x116 4bpp sheet at 0x415c, the last item in the entry;
  the game builds the 3D button textures from it row by row).
- Deep scan: every DAT entry walked recursively (u32 tables, nests, compressed parts). No displayed Japanese left;
  what remains is the hidden reserved-name list, the Omiya Soft boot logo and binary data that decodes as kanji.
- Menu check in DeSmuME on the final ROM: every main-menu item and submenu, Free Play setup, in-battle
  Command bar, Info, Setup, Help, End and Suspend.
- Result ROM: 66,896,444 bytes, CRC32 18E3B799.
