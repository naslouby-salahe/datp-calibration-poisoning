#!/usr/bin/env bash
# build selected slides (or all) and render the notes-free deck to qa/render
cd "$(dirname "$0")/.."
PY=${PY:-python3}
$PY build_deck.py "$@" && ./qa/render.sh ../DATP_CP_Presentation.pptx /tmp/datp_render 110
