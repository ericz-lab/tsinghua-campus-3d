#!/bin/zsh
# lays ground, trees and small things again, then bakes every module whose source (or anything it imports) is newer than its cache.  PY=<python with shapely, numpy, pillow> ./bake_stale.sh [levels, e.g. "1 0 -1"] [nolay]
cd "$(dirname "$0")"; PY=${PY:-python3}; LV=${1:-"1 0 -1 2"}
if [ "$2" != nolay ]; then
  mkdir out/lock_ground || { echo "somebody else is laying the ground"; exit 1; }
  for s in ground trees props; do $PY blender/lay_$s.py > out/log/lay_$s.log 2>&1 || { echo "FAILED lay_$s"; tail -5 out/log/lay_$s.log; rmdir out/lock_ground; exit 1; }; echo "laid $s $(date +%T)"; done
  rmdir out/lock_ground
fi
$PY - $=LV <<'P' > out/log/stale.txt
import glob,os,re,sys
B='blender/'
def cl(m,S):
    if m in S or not os.path.exists(B+m+'.py'):return S
    S.add(m)
    for a in re.findall(r'^\s*(?:from|import)\s+([\w, ]+)',open(B+m+'.py').read(),re.M):
        for x in re.split(r'[ ,]+',a):
            if x in('import','as'):break
            cl(x,S)
    return S
mods=[os.path.basename(f)[:-3] for f in sorted(glob.glob(B+'[az]_*.py')) if 'test' not in f]+[m for m in('auditorium','gate','library','science','teach','xuetang')]
for l in sys.argv[1:]:
    for m in mods:
        if m.startswith('a_') and l=='-1':continue
        c=f'out/cache/{m}_{l}.blend';t=os.path.getmtime(c) if os.path.exists(c) else 0;n=max(os.path.getmtime(B+x+'.py') for x in cl(m,set()))
        if m in('z_ground','z_ground2'):n=max(n,os.path.getmtime('data/ground2.json'))
        if n>t:print(m,l)
P
wc -l < out/log/stale.txt
xargs -P 6 -L 1 sh -c 'blender -b -P blender/bake.py -- $0 $1 > out/log/bk_$0_$1.log 2>&1; grep -hE "^BAKED|FAILED|Error" out/log/bk_$0_$1.log | cut -c1-200 || echo "NOTHING $0 $1"' < out/log/stale.txt
