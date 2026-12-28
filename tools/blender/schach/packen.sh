#!/bin/bash
# Kämpfer komplett neu bauen und ins Spiel legen. Aufruf: ./packen.sh <arbeitsordner>   (braucht bpy, MPFB, node)
set -e; H=$(cd $(dirname $0);pwd);B=${1:-$(mktemp -d)};Z=$H/../../../site/schach/modelle;mkdir -p $Z
GT=${GLTF_TRANSFORM:-npx -y @gltf-transform/cli}
[ -f $B/k_p.npz ] || python3 $H/koerper.py $B
if [ -z "$NUR_PACKEN" ];then for t in p n b r q k i;do python3 $H/bauen.py $B $t;done;fi
pack(){ $GT resample $1 $1.a.glb --tolerance 0.0004 >/dev/null; $GT weld $1.a.glb $1.b.glb >/dev/null; $GT meshopt $1.b.glb $2 --level medium >/dev/null; }
for t in p n b r q k;do pack $B/${t}_roh.glb $Z/kaempfer-$t.glb & done
pack $B/ich_roh.glb $Z/ich.glb & wait; ls -la $Z
