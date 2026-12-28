#!/bin/bash
# Modelle klein packen (Meshopt) und Texturen + Lichtkarte ins Spiel legen. Aufruf: packen.sh <glb-ordner> <textur-ordner> <kerker-ordner> <site/kerker>
# Kampan und Bordun (Texturen im Modell) vorher: gltf-transform dedup, dann webp --quality 86, dann meshopt --level medium
set -e
G=$1;T=$2;K=$3;Z=$4;mkdir -p $Z/m $Z/t
pk(){ gltf-transform meshopt "$1" "$Z/m/$(basename $1)" --level medium >/dev/null; }
export -f pk;export Z
ls $G/*.glb | grep -v "kerker.glb\|teile.glb" | cat - <(ls $K/kerker.glb $K/teile.glb) | xargs -P4 -I{} bash -c 'pk {}'
cp $T/*.webp $Z/t/;cp $K/kerker.json $Z/m/
