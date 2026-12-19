#!/bin/bash
# $1 = W, $2 = H, $3 = outdir
mkdir -p $3
for i in $(seq 1 20); do
  google-chrome --headless=new --no-sandbox --disable-gpu --hide-scrollbars --window-size=$1,$2 --virtual-time-budget=4000 --screenshot=$3/s$(printf %02d $i).png "file:///tmp/work/deck.html?static#$i" >/dev/null 2>&1 &
  if (( i % 5 == 0 )); then wait; fi
done
wait
