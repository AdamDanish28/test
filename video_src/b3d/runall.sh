#!/bin/bash
cd /tmp/claude-0/s/793973105778/scratchpad/b3d
for n in open beach_orbit hills drop0 drop1 drop2 drop3 drop4 drop5 trio carousel; do
  python3 shots.py $n 2>&1 | grep --line-buffered -E "^(BAKE|FRAME)|Traceback|Error:" 
  echo "DONE $n"
done
echo ALLDONE
