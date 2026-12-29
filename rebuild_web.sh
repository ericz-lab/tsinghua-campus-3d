#!/bin/zsh
# after a change of data/trees.json, blender/patch_*.py or lay_*.py: ground, props, routes, then the web build.  Usage: PY=<python with shapely, numpy, pillow> ./rebuild_web.sh
cd "$(dirname "$0")"; PY=${PY:-python3}; S() { echo "== $1 $(date +%T)"; }
S ground; $PY blender/lay_ground.py > out/log/r_ground.log 2>&1 || { tail -5 out/log/r_ground.log; exit 1; }
S 'bake + props'; for l in 2 1 0 -1; do blender -b -P blender/bake.py -- z_ground $l > out/log/r_b$l.log 2>&1 & done; $PY blender/lay_props.py > out/log/r_props.log 2>&1 || tail -5 out/log/r_props.log; wait
grep -hE "^BAKED|FAILED|Error" out/log/r_b*.log
S 'routes + export'; ($PY blender/routes.py > out/log/r_routes.log 2>&1 || tail -5 out/log/r_routes.log) & ./export_web.sh; wait
S textures; $PY blender/webtex.py | tail -2; $PY blender/make_place.py | tail -2; S done
