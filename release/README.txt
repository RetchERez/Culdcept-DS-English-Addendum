Culdcept DS - Translation Addendum v1.1 (for the Culdcept DS Open Translation)
=============================================================================

WHAT'S NEW IN v1.1
------------------
* Fixed the crash after the first story battle. In v1.0 the game could freeze
  or show garbled graphics after the battle with Zeneth, and the screens went
  black when the next match loaded (red error on 3DS, black screen on R4).
  Cause: v1.0's English map area names left most of the 18 map records
  misaligned, so the game read wrong data for 7 of the maps, the second story
  map included. The records are aligned again; nothing else changed.
* Saves made with v1.0 (or with the original English patch) keep working.
* Thanks to semeion, lagiacruss-art and Ein for the reports.

This is an addendum to the existing English patch, "Culdcept DS Open
Translation" v1.0 by theli (romhacking.net #2579). All credit for the original
translation goes to theli. This addendum translates the Japanese the original patch left
behind and tidies text and alignment. It uses the original patch's terms and
spellings throughout.

WHAT THE ADDENDUM ADDS
----------------------
Story Mode
* The opening narration ("Long ago...") was pre-rendered Japanese text. It is
  now in English.
* The ten chapter title cards ("Chapter One - Nemesis", ...) are in English.
* The map title banners shown at the start of each story battle (Fort City /
  Roka, Trade City / Sneff, ...) and the Arena banner are redrawn in English.

Ending
* The ending movie's Japanese subtitles are burned into the video, which
  cannot be re-encoded. The addendum shows English subtitles, timed to the
  movie, on the other screen while it plays. Skipping still works as before.

Manual
* The whole second half is now in English: 27 two-screen pages covering Curse
  Effects 1, 3, 4 and 5, Symbols 1-3, Book 1-3, and the 17-page Glossary
  (re-sorted alphabetically). The pages follow the original patch's layout and
  button bar.

Battle screen
* The Command bar buttons are redrawn in English: Land / Info / Setup / Help /
  End, and Map / Suspend / Back where they appear.
* Map area names in Land info and the map view: Central, North, South, East,
  West, Outer and Inner instead of the Japanese names.
* The Wi-Fi idle warning ("If there is no input by your next turn, the match
  will be suspended.") was a Japanese image. It is now in English.

Menus and screens
* Name-entry keyboard: opens on English letters and offers only the English,
  symbol and icon pages (no kana/kanji pages). Cepter names stay English-only.
* Book editor side buttons: Creature / Item / Spell / All Cards / Catalog / Exit.
* The "Rules" badge on the Book screens and the Rules screen panel.
* Cepter info panel labels: Points / Title / Type / Games / Last.
* Gallery unlock buttons: Opening, Story, Ending, Credits, Fire / Water /
  Earth / Wind Cards Complete, All Cards Complete.
* Crests: the Japanese subtitle under each crest name is gone.
* Setup: options read Off / On with matching help text; "Text speed",
  "Music volume", "Sound effect volume".
* Map info: "10 Cards" and "Set magic goal" instead of the run-together forms.
* Save screen line: "Cepter NAME  Book NN  NN Types".
* The "End" key on the name-entry keyboard.
* The defeat screen no longer shows the Japanese word for "defeat" under
  "YOU LOST".

Text
* About 120 strings in the main program: ability labels, Cepter rank titles
  ("8th Brave" and so on), curse messages, setup and Wi-Fi messages, etc.
* Starting Book names and descriptions, Game Rules names and descriptions,
  Wi-Fi strings and gallery captions (rewrapped, punctuation checked).

HOW TO PATCH
------------
1. Patch a clean Japanese ROM with theli's English patch (#2579).
2. Apply CuldceptDS_Addendum_v1.1.xdelta to that ROM with xdelta3,
   xdelta UI or Delta Patcher.
   Already patched with v1.0? Apply CuldceptDS_Addendum_v1.0_to_v1.1.xdelta
   to your v1.0 ROM instead (it must match the v1.0 hashes below).

ROMs:
  Japanese (clean)   67,108,864 bytes  CRC32 A4F03D74
                     MD5  18958f52bfc6977600e73a3caa21bfd2
                     SHA1 c1d476009db48cffe52346605b0097c19172a3d7
  English patch (input)
                     66,865,724 bytes  CRC32 2B23C97F
                     MD5  b25f48238c7378c5d7d24358be223c91
                     SHA1 2a948595b44e535a2eb12c5750e43c528708cd3c
  Addendum v1.1 (result)
                     66,896,444 bytes  CRC32 BBA624EA
                     MD5  0a32baf68f6098b1b857801008556dd0
                     SHA1 93efbc4fd54670bc849bf12a9ebb1933ad5bdd1f
  Addendum v1.0 (input for the upgrade patch only)
                     66,896,444 bytes  CRC32 18E3B799
                     MD5  0624eac5604c54741cf7ad59bb820796
                     SHA1 70bf633e390465ac0f3448358cac957483cfd3aa

Saves from the original English patch work with the addendum. The save layout
has not changed.

KNOWN ISSUES
------------
* A Book name that was already stored in an existing save stays in Japanese.
  Names are copied into the save when a Cepter is created, so only new Cepters
  get the English names.
* The ending movie still shows its burned-in Japanese subtitles on the top
  screen; the English ones are on the other screen.
* The symbols keyboard page shows "?" for a few symbols the English font does
  not contain.

TESTING
-------
Tested in DeSmuME from a fresh save: the Story prologue, chapter cards, story
battles and map banners, the battle Command bar (Land, Info, Setup, Help, End,
Suspend), every main menu and submenu (Maintenance: Book, Book editor, Friend
Code, Rules, Record, Album, Crests, Gallery, Setup; Free Play setup and map
info; Wireless Play; Wi-Fi; Profile and name entry; Save; End), all manual
pages, and the ending subtitles (timing and skip). The game data was also
searched end to end, including nested and compressed files, for any remaining
displayed Japanese.
v1.1 was tested in DeSmuME from a fresh boot: story battle 1 won, results and
card rewards, the world map, then story battle 2 (Kou-tetsu, mountain map) played
and won, plus Free Play matches on Port Sneff, Karin Mountains, Goza Desert and
Arena 1. A test on melonDS or hardware is still welcome.

CREDITS
-------
* theli - Culdcept DS Open Translation v1.0, the English patch this addendum
  builds on.
* Culdcept DS (c) 1997-2008 Omiya Soft / SEGA.
