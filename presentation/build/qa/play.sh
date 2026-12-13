#!/usr/bin/env bash
# Real PowerPoint playback test (Windows host via WSL): copies the With_Notes deck, plays the slideshow through COM,
# captures every click state and crops them to <outdir>/st_NN.png strips. Usage: qa/play.sh <outdir>
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; OUT="${1:?outdir}"
T=/mnt/c/Users/naslo/AppData/Local/Temp/datp_review
mkdir -p "$T"; rm -rf "$T/play"
cp "$HERE/../../DATP_CP_Presentation_With_Notes.pptx" "$T/review.pptx"; cp "$HERE/com_playback.ps1" "$T/"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File 'C:\Users\naslo\AppData\Local\Temp\datp_review\com_playback.ps1' 'C:\Users\naslo\AppData\Local\Temp\datp_review\review.pptx' 'C:\Users\naslo\AppData\Local\Temp\datp_review\play'
rm -rf "$OUT"; mkdir -p "$OUT"; cp "$T/play/report.txt" "$OUT/"
cd "$T/play"
for f in s*_k*.png; do convert "$f" -crop 1920x1080+3000+464 +repage -resize 960x540 "$OUT/$f"; done
cd "$OUT"; for s in $(ls s*_k0.png | cut -c2-3); do montage s${s}_k?.png -tile 3x -geometry +4+4 -background '#888' st_$s.png; done
