#!/bin/sh
# web build of the campus from out/cache: near tiles in 4 parts, far, trees, props, boards, place.json
cd "$(dirname "$0")"; rm -f web/public/c/n_*.glb web/public/c/near_*.json
B="blender -b -P"; for i in 0 1 2 3; do $B blender/export_campus.py -- near:$i/4 > out/log/x_near$i.log 2>&1 & done; wait
$B blender/export_campus.py -- far > out/log/x_far.log 2>&1 & $B blender/export_campus.py -- trees > out/log/x_trees.log 2>&1 & $B blender/export_campus.py -- props > out/log/x_props.log 2>&1 & $B blender/boards_all.py > out/log/x_boards.log 2>&1 & wait
grep -hE "^(NEAR|FAR|ASSETS|BOARDS)|no colour|NO CACHE|Error" out/log/x_*.log | sort | uniq -c; [ -f data/props.json ] && python3 blender/make_place.py
for s in sp au wi; do $B blender/boards_all.py -- $s > out/log/x_b_$s.log 2>&1 & done; wait   # distant trees of the other seasons (leaf atlases: blender/seasons.py)
python3 blender/credits.py
