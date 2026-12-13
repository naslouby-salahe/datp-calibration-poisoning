# DATP-CP presentation build — progress record

Single source of truth: `build/*.py` (`slides.py`, `anim.py`, `notes.py`, `lib.py`, `build_deck.py`).
Regenerate both decks: `PY=<python with requirements.txt> bash build/qa/run.sh` (LibreOffice + poppler for rendering).
The notes-free deck is derived from the saved With_Notes package (notes slides and notes master dropped), so slides are identical.

| Phase | State |
|---|---|
| Claim ledger (`verify_claims.py` -> `claims_ledger.md`, `claims.json`) | done, 49 claims re-derived from `results/analysis/*.csv`, 0 failed |
| Slides 1-14 (no backup slides) | done |
| Animations | 16 clicks / 16 effects (one 0.4 s fade per click), `qa/anim_audit.py` PASS |
| Speaker notes (`notes.py`) | done, 929 spoken words, 7:38 at 150 wpm (estimate, no rehearsal), `qa/notes_audit.py` PASS |
| Parity / white background / identical render | `qa/parity_audit.py`, `qa/visual_audit.py <dir>` PASS |
| Real PowerPoint | `qa/com_playback.ps1` (Windows host): opened both files, 16 clicks, slideshow played, every click state captured |

Known limitations: charts are native shapes, not chart objects; cluster diagrams on slides 5, 10, 11 are schematic;
poster URL from the task could not be downloaded (logo verified against the conference website header asset instead); no oral rehearsal.
