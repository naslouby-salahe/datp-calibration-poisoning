#!/usr/bin/env bash
# usage: render.sh deck.pptx outdir [dpi]   -> outdir/slide-NN.png
set -e
deck="$1"; out="$2"; dpi="${3:-110}"
mkdir -p "$out"; rm -f "$out"/*.png "$out"/*.pdf
soffice --headless --convert-to pdf --outdir "$out" "$deck" >/dev/null 2>&1
pdftoppm -r "$dpi" -png "$out"/$(basename "${deck%.pptx}").pdf "$out/slide"
