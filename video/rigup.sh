#!/bin/bash
# starts the renderer and waits until it is ready: rigup.sh PORT [supersampling]
cd "$(dirname "$0")/.."; L=${TMPDIR:-/tmp}/thu-rig-$1.log; nohup bun video/rig.ts serve $1 ${2:-1} > $L 2>&1 & 
L=${TMPDIR:-/tmp}/thu-rig-$1.log; for i in {1..240}; do grep -q ^ready $L 2>/dev/null && break; sleep .25; done; cat $L
