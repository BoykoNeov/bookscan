#!/bin/sh
O=W:/temp/claude/furniture_floor/off
X=W:/temp/claude/furniture_floor/probe_off.py
r=en_coins_01
for spec in "T4 0 4 0 0" "B4 0 0 0 4" "T41 0 41 0 0" "B41 0 0 0 41" "all25 0 25 0 25" "all41 0 41 0 41"; do
  set -- $spec
  echo "=== $1 $(date +%H:%M:%S)" >&2
  python "$X" $r "$2" "$3" "$4" "$5" "$O/lo_${r}__$1.json" > "$O/log_$1.txt" 2>&1 || echo "FAILED $1" >&2
done
echo DONE >&2
