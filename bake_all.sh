#!/bin/sh
# bake every line "MODULE LV" of $1, five at a time
cd "$(dirname "$0")" && xargs -P 5 -L 1 sh -c 'blender -b -P blender/bake.py -- $0 $1 > out/log/$0_$1.log 2>&1; grep -E "^BAKED|FAILED|Error" out/log/$0_$1.log | head -4 | sed "s/^/$0 $1: /"' < "$1"
