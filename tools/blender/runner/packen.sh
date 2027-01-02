#!/bin/bash
# Alle Modelle des Schatzrenners neu bauen und klein gepackt ins Spiel legen (etwa 1,5 Minuten). Braucht bpy, scikit-image, scipy, pillow und gltf-transform.
set -e
H=$(cd "$(dirname "$0")";pwd);export KR_OUT=${KR_OUT:-/tmp/kr/roh};Z=$H/../../../site/runner/m;mkdir -p "$Z" "$KR_OUT";cd "$H"
if [ -z "$NUR_PACKEN" ];then
  printf '%s\n' "kobolde.py fips" "kobolde.py nika" "kobolde.py bolko" "kobolde.py funkel" "dinge.py alle" "welten.py hoehle 0" "welten.py hoehle 1" "welten.py wald 0" "welten.py wald 1" "welten.py burg 0" "welten.py burg 1" | xargs -P4 -I{} sh -c 'python3 {} >/dev/null 2>&1 || echo "FEHLER: {}"'
fi
cd "$KR_OUT"
gltf-transform merge kessel.glb stamm.glb querstamm.glb stachel.glb balken.glb ast.glb gitter.glb gold.glb edelstein.glb magnet.glb goldregen.glb schild.glb rakete.glb tor.glb dinge_.glb --merge-scenes >/dev/null
mv dinge_.glb dinge.glb
printf '%s\n' fips nika bolko funkel waechter_moos waechter_wald waechter_glut dinge hoehle0 hoehle1 wald0 wald1 burg0 burg1 | Z="$Z" xargs -P4 -I{} sh -c 'gltf-transform meshopt {}.glb "$Z/{}.glb" --level medium >/dev/null'
python3 -c "
import json;print(json.dumps({n:json.load(open(n+'.json')) for n in ('hoehle0','hoehle1','wald0','wald1','burg0','burg1')},separators=(',',':')))" > "$Z/gluehen.json"
ls -la "$Z"
