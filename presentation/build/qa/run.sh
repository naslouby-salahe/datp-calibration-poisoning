#!/usr/bin/env bash
# build selected slides (or all) and render the notes-free deck to qa/render
cd "$(dirname "$0")/.."
PY=${PY:-python3}
$PY build_deck.py "$@" && ./qa/render.sh ../I2COMSAPP2026_Paper48_Naslouby.pptx /tmp/datp_render 110
