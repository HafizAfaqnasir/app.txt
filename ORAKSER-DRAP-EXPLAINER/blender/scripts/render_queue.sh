#!/bin/bash
# Renders scenes listed in queue.txt (name frames), two Blender processes per scene, resumable.
cd "$(dirname "$0")/.."
SAMPLES=${SAMPLES:-10}; PCT=${PCT:-100}; STEP=${STEP:-1}; ROOT=${ROOT:-../renders/scenes}; Q=${Q:-queue.txt}
while true; do
  line=$(grep -v '^#' $Q | grep -v '^$' | head -1)
  [ -z "$line" ] && { sleep 30; exit 0; continue; }
  name=${line% *}; n=${line#* }; half=$((n/2)); [ $((half%2)) -eq 1 ] && half=$((half+1))
  out=$ROOT/$name; mkdir -p $out
  echo "$(date +%T) start $name ($n f)" >> logs/queue.log
  blender -b scenes/$name.blend -P scripts/render.py -- $out 1 $half $PCT $SAMPLES $STEP > logs/${name}_a.log 2>&1 &
  blender -b scenes/$name.blend -P scripts/render.py -- $out $((half+1)) $n $PCT $SAMPLES $STEP > logs/${name}_b.log 2>&1 &
  wait
  echo "$(date +%T) done $name: $(ls $out | wc -l) frames" >> logs/queue.log
  sed -i "0,/^$name /s//#done $name /" $Q
done
