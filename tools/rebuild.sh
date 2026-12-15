#!/bin/bash
# Rebuild the v1.2 addendum ROM from this workspace.
# Needs: python3 with pillow, numpy, unicorn; xdelta3.
# Edit translation text in ../translation/ then run:  bash rebuild.sh
set -e
cd "$(dirname "$0")"
T=../tools; X=../translation
export ARM9=dec/arm9_jp.bin ITCM=dec/itcm.bin
# Story prologue and chapter cards
python3 $T/prologue_text.py dat_eng/0915.bin $X/prologue_lines.txt build/dat/0915.bin
python3 $T/chapter_cards.py raw185.bin $X/chapter_titles.txt build/raw/0185.bin
# Small graphics
python3 $T/end_key.py dat_eng/0091.bin build/dat/0091.bin >/dev/null
python3 $T/rules_badge.py nest_eng/0084_05.bin build/nest/0084_05.bin
python3 $T/sidebar_buttons.py nest2/0085_00.bin build/nest/0085_00.bin
python3 $T/gallery_buttons.py nest2 build/nest
# English map title banners (story maps + Arena)
python3 $T/map_banners.py .
# Ending-movie subtitles on the lower screen
python3 $T/ending_subs.py .
# Map area names (entry 164), Wi-Fi idle warning (118), battle Command bar buttons (317)
python3 $T/area_names.py .
python3 $T/wifi_warning.py .
python3 $T/battle_buttons.py .
# Post-match Analysis tables (125, 126) and announcement banners (539, 555-559)
python3 $T/analysis_table.py .
python3 $T/result_banners.py .
# Statistics tables (109, 110), second Cepter panel (116), third Analysis page (127)
python3 $T/stats_panels.py .
# Manual pages, Cepter panel, Rules panel, ARM9 strings and text entries
# (316 crests/books, 318, 319, 758 gallery via text_build.py) are
# already in build/ (see ../culdcept_ds_addendum_plan.md for the tools that made them).
python3 $T/build_rom.py . culdcept_ds_v1.2.nds
# Fail if any replaced entry has offset tables that lost their 4-byte alignment (v1.0 and v1.1 bugs)
python3 $T/check_align.py . culdcept_ds_v1.2.nds
xdelta3 -e -9 -S none -f -s eng.nds culdcept_ds_v1.2.nds CuldceptDS_Addendum_v1.2.xdelta
echo "done: CuldceptDS_Addendum_v1.2.xdelta"
