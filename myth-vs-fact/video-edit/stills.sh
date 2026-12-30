#!/bin/bash
# usage: stills.sh WORK PYTHON   three preview sheets
W=$1; python3 timeline.py $W >/dev/null; python3 - > $W/m/ts <<P
import json;D=json.load(open("$W/m/timeline.json"));Q=D["Q"]
for x in ([1.9,Q[0]["h0"]+2.2,Q[0]["V"]+.3,Q[0]["V"]+.8,Q[0]["b0"]+1.2,Q[0]["g0"]+1.3],[Q[1]["g0"]+1.5,Q[2]["h0"]+2,Q[2]["g0"]+2.4,Q[3]["h0"]+3.4,Q[3]["b0"]+.8,Q[3]["g0"]+1.5],[Q[4]["V"]+.2,Q[4]["x0"]+2.5,Q[5]["h0"]+5,Q[5]["V"]+.1,Q[5]["x0"]+3.5,D["END"]+2.5]):print(",".join(f"{y:.3f}" for y in x))
P
node overlay.js $W/m $(paste -sd, $W/m/ts); i=0; while read l; do i=$((i+1)); $2 compose.py $W $W/m/s$i.png $l & done < $W/m/ts; wait
