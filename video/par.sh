#!/bin/bash
# renders clips with several renderers at once:  par.sh SUPERSAMPLING COUNT clip clip ...      -> work/clips/*.mp4, one line per clip in work/par.log
cd "$(dirname "$0")/.."; SS=$1; N=$2; shift 2; Q=$(mktemp -d); C=$PWD/video/work/clips; mkdir -p $C; L=video/work/par.log; : > $L
for c in "$@"; do touch $Q/$c; done
work(){ local p=$1; ./video/rigup.sh $p $SS >/dev/null; for c in "${@:2}"; do mv $Q/$c $Q/.$c 2>/dev/null || continue; r=$(curl -s "localhost:$p/render?shot=$c&out=$C/$c.part.mp4" | head -3); case "$r" in *'"frames"'*) if [ $(stat -c %s $C/$c.part.mp4) -gt 1000000 ]; then mv $C/$c.part.mp4 $C/$c.mp4; echo "$c $r" >> $L; else echo "$c FAILED black" >> $L; fi;; *) echo "$c FAILED $r" >> $L;; esac; done; pkill -f "video/rig.ts serve $p "; }
for i in $(seq $N); do work $((5310+i)) "$@" & sleep 1; done; wait; echo "ALL DONE" >> $L
