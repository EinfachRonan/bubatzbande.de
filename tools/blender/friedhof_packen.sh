#!/bin/bash
# Baut die Friedhof-Map komplett neu: Texturen -> Modelle (Blender/bpy) -> komprimierte GLB.  Aufruf aus tools/blender
set -e; D=../../site/ernte/friedhof; B=$(mktemp -d)
python3 friedhof_tex.py $B/tex; python3 friedhof_modelle.py $B/roh.glb
# kein "dedup": das legt sonst alle Materialien zu einem zusammen
npx -y @gltf-transform/cli weld $B/roh.glb $B/b.glb; npx -y @gltf-transform/cli meshopt $B/b.glb $D/friedhof.glb --level medium
cp $B/tex/*.webp $D/; rm -f $D/*{rinde,holz,erde,gras,weg}-orm*
