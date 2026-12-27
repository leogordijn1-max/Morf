#!/bin/bash
# Haalt de vellen van voor de audit (90f1e01) uit git naar .werk/oud. Daarna: zie blender/morfjes/vergelijking.py
cd "$(dirname "$0")/../.." && mkdir -p .werk/oud && git show 90f1e01:game/src/data/vellen.json > .werk/oud/vellen.json
for f in $(git ls-tree --name-only 90f1e01 game/public/figuren/ | grep -v _prent); do git show 90f1e01:$f > .werk/oud/$(basename $f); done; ls .werk/oud | wc -l
