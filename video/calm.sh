#!/bin/bash
# one renderer, low priority, watched:  calm.sh SUPERSAMPLING clip clip ...    stops itself when the card or the processor gets hot
cd "$(dirname "$0")/.."; export PATH=$HOME/.bun/bin:$PATH; W=video/work/watch.log; mkdir -p video/work; : > $W
nice -n 12 setsid ./video/par.sh $1 1 "${@:2}" & P=$!
while kill -0 $P 2>/dev/null; do
  g=$(nvidia-smi --query-gpu=temperature.gpu,power.draw,memory.used,utilization.gpu --format=csv,noheader,nounits | tr -d ' '); c=$(cat /sys/class/hwmon/hwmon*/temp*_input 2>/dev/null | sort -n | tail -1); c=$((${c:-0}/1000)); echo "$(date +%T),$g,cpu$c,load$(cut -d' ' -f1 /proc/loadavg)" >> $W; sync $W
  IFS=, read t p m u <<< "$g"; if [ "$t" -gt 82 ] || [ "$c" -gt 92 ] || [ "$m" -gt 20500 ]; then echo "STOPPED: card $t C, processor $c C, card memory $m MiB" | tee -a $W >> video/work/par.log; kill -- -$P 2>/dev/null; pkill -f "video/rig.ts serve 5311 "; break; fi; sleep 2
done
