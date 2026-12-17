#!/bin/bash
# bash new.sh <workdir>   start a new episode: copies the finished pirate episode as a working example to edit
set -e; H=$(cd "$(dirname "$0")"; pwd); mkdir -p "$1"; cp -n $H/episodes/pirate/* "$1"/; cp $H/{render.mjs,seg.py,seg2.py,build.sh,cover.sh} "$1"/; [ -d $H/node_modules ] || (cd $H; npm install --no-audit --no-fund >/dev/null); ln -sfn $H/node_modules "$1"/node_modules; echo ready "$1"
